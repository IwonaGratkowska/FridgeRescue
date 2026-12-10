from io import BytesIO
from pathlib import Path
from unittest.mock import Mock

import pytest
from PIL import Image
from streamlit.testing.v1 import AppTest

import vision


@pytest.fixture
def app(monkeypatch):
    photo = BytesIO()
    photo.name = "products.png"
    with Image.new("RGB", (12, 8), "green") as image:
        image.save(photo, format="PNG")

    monkeypatch.setattr("streamlit.file_uploader", lambda *args, **kwargs: photo)
    recognize = Mock(return_value=vision.ImageResult(
        products=[
            vision.Product(
                name=name, quantity=quantity, unit=unit,
                confidence="wysoka", notes="",
            )
            for name, quantity, unit in [("mleko", 1, "l"), ("pomidor", 3, "szt")]
        ],
        comment="",
    ))
    monkeypatch.setattr(vision, "recognize_products", recognize)
    app_path = Path(__file__).resolve().parents[2] / "app.py"
    return AppTest.from_file(app_path, default_timeout=10), recognize


def edit_ingredients(ui, edited_rows=None, added_rows=None, deleted_rows=None):
    editor_key = f"ingredients_editor_{ui.session_state['ingredient_version']}"
    ui.session_state[editor_key] = {
        "edited_rows": edited_rows or {},
        "added_rows": added_rows or [],
        "deleted_rows": deleted_rows or [],
    }
    ui.run()


def test_recognition_runs_only_on_click_and_edits_preserve_ingredients(app):
    ui, recognize = app
    ui.run()

    assert not ui.exception
    assert not ui.button[0].disabled
    assert len(ui.image) == 1
    recognize.assert_not_called()

    ui.button[0].click().run()
    assert not ui.exception
    assert ui.session_state["ingredients"] == [
        {"name": "mleko", "quantity": 1, "unit": "l"},
        {"name": "pomidor", "quantity": 3, "unit": "szt"},
    ]
    recognize.assert_called_once()
    assert isinstance(recognize.call_args.args[0], BytesIO)

    changes = {
        0: {"quantity": 2},
        1: {"name": " Pomidor malinowy ", "quantity": 0.5, "unit": "kg"},
    }
    milk = {"name": "mleko", "quantity": 2, "unit": "l"}
    tomato = {"name": "pomidor malinowy", "quantity": 0.5, "unit": "kg"}
    egg = {"name": "jajko", "quantity": 6, "unit": "szt"}

    edit_ingredients(ui, edited_rows=changes)
    assert not ui.exception
    assert ui.session_state["ingredients"] == [milk, tomato]
    recognize.assert_called_once()

    edit_ingredients(ui, edited_rows=changes, added_rows=[egg])
    assert not ui.exception
    assert ui.session_state["ingredients"] == [milk, tomato, egg]
    recognize.assert_called_once()

    edit_ingredients(ui, edited_rows=changes, added_rows=[egg], deleted_rows=[0])
    assert not ui.exception
    assert ui.session_state["ingredients"] == [tomato, egg]
    recognize.assert_called_once()

    ui.run()
    assert ui.session_state["ingredients"] == [tomato, egg]
    recognize.assert_called_once()


def test_recognizing_again_resets_edits_even_for_identical_result(app):
    ui, recognize = app
    ui.run()
    ui.button[0].click().run()
    edit_ingredients(ui, edited_rows={0: {"name": "ser", "quantity": 4}})
    assert ui.session_state["ingredients"][0]["name"] == "ser"

    ui.button[0].click().run()

    assert not ui.exception
    assert ui.session_state["ingredient_version"] == 2
    assert ui.session_state["ingredients"] == [
        {"name": "mleko", "quantity": 1, "unit": "l"},
        {"name": "pomidor", "quantity": 3, "unit": "szt"},
    ]
    assert recognize.call_count == 2

    ui.run()
    assert ui.session_state["ingredients"][0]["name"] == "mleko"
    assert recognize.call_count == 2


def test_manual_ingredients_work_without_photo(app, monkeypatch):
    ui, recognize = app
    monkeypatch.setattr("streamlit.file_uploader", lambda *args, **kwargs: None)
    ui.run()

    assert ui.button[0].disabled
    edit_ingredients(
        ui,
        edited_rows={0: {"name": " Mleko ", "quantity": 1, "unit": "l"}},
        added_rows=[
            {"name": "JAJKO", "quantity": 6, "unit": "szt"},
            {"name": "  ", "quantity": None, "unit": None},
        ],
    )

    assert not ui.exception
    assert ui.session_state["ingredients"] == [
        {"name": "mleko", "quantity": 1, "unit": "l"},
        {"name": "jajko", "quantity": 6, "unit": "szt"},
    ]
    recognize.assert_not_called()


@pytest.mark.parametrize("error", [
    ValueError("Brak klucza OPENAI_API_KEY"),
    RuntimeError("API unavailable"),
])
def test_recognition_error_preserves_manual_ingredients(app, error):
    ui, recognize = app
    recognize.side_effect = error
    ui.run()
    edit_ingredients(
        ui, edited_rows={0: {"name": "mleko", "quantity": 2, "unit": "l"}},
    )
    ui.button[0].click().run()

    assert not ui.exception
    assert len(ui.error) == 1
    assert ui.session_state["ingredients"] == [
        {"name": "mleko", "quantity": 2, "unit": "l"},
    ]
    assert ui.session_state["ingredient_version"] == 0
    recognize.assert_called_once()


def test_empty_result_allows_manual_ingredients(app):
    ui, recognize = app
    recognize.return_value = vision.ImageResult(products=[], comment="")
    ui.run()
    ui.button[0].click().run()

    assert not ui.exception
    assert len(ui.info) == 1
    assert ui.session_state["ingredients"] == []

    edit_ingredients(ui, edited_rows={0: {"name": "marchew"}})
    assert not ui.exception
    assert ui.session_state["ingredients"] == [
        {"name": "marchew", "quantity": None, "unit": None},
    ]
    recognize.assert_called_once()


def test_unknown_quantity_is_preserved_and_can_be_completed(app):
    ui, recognize = app
    recognize.return_value = vision.ImageResult(
        products=[vision.Product(
            name="ryż", quantity=None, unit=None, confidence="wysoka", notes="",
        )],
        comment="",
    )
    ui.run()
    ui.button[0].click().run()

    assert not ui.exception
    assert ui.session_state["ingredients"] == [
        {"name": "ryż", "quantity": None, "unit": None},
    ]

    edit_ingredients(ui, edited_rows={0: {"quantity": 250, "unit": "g"}})

    assert not ui.exception
    assert ui.session_state["ingredients"] == [
        {"name": "ryż", "quantity": 250, "unit": "g"},
    ]
    recognize.assert_called_once()


def test_invalid_photo_does_not_call_vision(app, monkeypatch):
    ui, recognize = app
    photo = BytesIO(b"This is not an image.")
    photo.name = "broken.png"
    monkeypatch.setattr("streamlit.file_uploader", lambda *args, **kwargs: photo)
    ui.run()

    assert not ui.exception
    assert len(ui.error) == 1
    assert ui.button[0].disabled
    recognize.assert_not_called()
