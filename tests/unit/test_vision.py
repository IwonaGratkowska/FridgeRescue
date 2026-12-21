import base64
from io import BytesIO
from unittest.mock import Mock

import pytest
from PIL import Image, UnidentifiedImageError
from pydantic import ValidationError

from ai import vision


@pytest.mark.parametrize(
    ("image_format", "mode", "color"),
    [
        ("JPEG", "RGB", (40, 100, 160)),
        ("PNG", "RGB", (40, 100, 160)),
        ("PNG", "RGBA", (40, 100, 160, 120)),
        ("HEIF", "RGB", (40, 100, 160)),
    ],
)
def test_prepare_image_returns_rgb_jpeg(tmp_path, image_format, mode, color):
    path = tmp_path / f"photo.{image_format.lower()}"
    with Image.new(mode, (12, 8), color) as source:
        source.save(path, format=image_format)

    encoded = vision.prepare_image(path)

    with Image.open(BytesIO(base64.b64decode(encoded, validate=True))) as prepared:
        prepared.load()
        assert prepared.format == "JPEG"
        assert prepared.mode == "RGB"
        assert prepared.size == (12, 8)


def test_prepare_image_applies_exif_orientation(tmp_path):
    path = tmp_path / "rotated.jpg"
    exif = Image.Exif()
    exif[274] = 6
    with Image.new("RGB", (6, 10), "red") as source:
        source.save(path, format="JPEG", exif=exif)

    encoded = vision.prepare_image(path)

    with Image.open(BytesIO(base64.b64decode(encoded, validate=True))) as prepared:
        assert prepared.size == (10, 6)
        assert prepared.getexif().get(274) in (None, 1)


def test_prepare_image_rejects_non_image(tmp_path):
    path = tmp_path / "photo.png"
    path.write_text("This is not an image.", encoding="utf-8")

    with pytest.raises(UnidentifiedImageError):
        vision.prepare_image(path)


def test_prepare_image_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        vision.prepare_image(tmp_path / "missing.jpg")


@pytest.mark.parametrize(
    "unit",
    [
        "g", "kg", "ml", "l", "szt", "opakowanie", "łyżka", "łyżeczka",
        "szklanka", "szczypta", None,
    ],
)
def test_product_accepts_contract_units(unit):
    product = vision.Product(
        name="mleko", quantity=1, unit=unit, confidence="wysoka", notes=""
    )

    assert product.unit == unit


def test_product_rejects_legacy_unknown_unit():
    with pytest.raises(ValidationError):
        vision.Product(
            name="mleko", quantity=None, unit="nieznana",
            confidence="wysoka", notes="",
        )


@pytest.mark.parametrize("in_memory", [False, True])
def test_recognize_products_normalizes_quantities_and_sends_real_jpeg(
    tmp_path, monkeypatch, in_memory
):
    path = tmp_path / "photo.png"
    with Image.new("RGB", (12, 8), "green") as source:
        source.save(path, format="PNG")

    response = vision.ImageResult(
        products=[
            vision.Product(
                name=name, quantity=quantity, unit=unit,
                confidence="wysoka", notes="",
            )
            for name, quantity, unit in [
                ("mleko", 1, "l"),
                ("jajko", 0, "szt"),
                ("mąka", -2, "kg"),
                ("ryż", None, "g"),
                ("jogurt", 2, None),
            ]
        ],
        comment="Wynik testowy.",
    )
    structured_model = Mock()
    structured_model.invoke.return_value = response
    model = Mock()
    model.with_structured_output.return_value = structured_model
    monkeypatch.setattr(vision, "ChatOpenAI", Mock(return_value=model))
    monkeypatch.setattr(vision, "load_dotenv", lambda: None)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    file = BytesIO(path.read_bytes()) if in_memory else path
    result = vision.recognize_products(file)

    assert [(item.quantity, item.unit) for item in result.products] == [
        (1, "l"), (None, None), (None, None), (None, None), (None, None),
    ]
    assert result.comment == "Wynik testowy."
    messages = structured_model.invoke.call_args.args[0]
    image_part = next(
        part
        for message in messages
        if isinstance(message.content, list)
        for part in message.content
        if isinstance(part, dict) and part.get("type") == "image_url"
    )
    prefix, encoded = image_part["image_url"]["url"].split(",", 1)
    assert prefix == "data:image/jpeg;base64"
    with Image.open(BytesIO(base64.b64decode(encoded, validate=True))) as sent:
        sent.load()
        assert sent.format == "JPEG"
