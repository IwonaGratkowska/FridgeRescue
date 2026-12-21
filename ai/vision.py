import base64
import os
from io import BytesIO
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener
from pydantic import BaseModel, Field

from ai.recipes import Unit

register_heif_opener()


class Product(BaseModel):
    name: str = Field(description="Nazwa produktu po polsku, w liczbie pojedynczej")
    quantity: float | None = Field(description="Ilość produktu lub null, jeśli nie jest znana")
    unit: Unit | None
    confidence: Literal["wysoka", "srednia", "niska"]
    notes: str = Field(description="Informacja o produkcie lub niepewności rozpoznania")


class ImageResult(BaseModel):
    products: list[Product]
    comment: str


def prepare_image(file: str | Path | BytesIO) -> str:
    with Image.open(file) as image:
        with ImageOps.exif_transpose(image) as oriented_image:
            with oriented_image.convert("RGB") as rgb_image, BytesIO() as buffer:
                rgb_image.save(buffer, format="JPEG")
                return base64.b64encode(buffer.getvalue()).decode("utf-8")


def recognize_products(file: str | Path | BytesIO) -> ImageResult:
    load_dotenv()

    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("Brak klucza OPENAI_API_KEY")

    image_base64 = prepare_image(file)

    model = ChatOpenAI(model="gpt-4o-mini", temperature=0, timeout=90)
    vision_model = model.with_structured_output(ImageResult, method="json_schema")

    instructions = """
    Rozpoznaj wyłącznie produkty spożywcze widoczne na zdjęciu.
    Podawaj nazwy produktów po polsku, małymi literami, w liczbie pojedynczej.
    Policz całe, wyraźnie widoczne sztuki.
    Podaj masę lub objętość tylko wtedy, gdy opakowanie jest pełne,
    nieotwarte i ma czytelną informację o ilości.
    Nie traktuj miski ryżu, garści orzechów ani otwartego opakowania
    jako jednej sztuki produktu.
    Jeśli ilość jest nieznana, zwróć quantity=null i unit=null.
    Nie zgaduj gramatury ani produktów niewidocznych na zdjęciu.
    Określ pewność rozpoznania każdego produktu.
    """

    messages = [
        SystemMessage(content=instructions),
        HumanMessage(content=[
            {"type": "text", "text": "Rozpoznaj produkty na zdjęciu i ich ilości."},
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{image_base64}",
                    "detail": "high"
                }
            }
        ])
    ]

    result = vision_model.invoke(messages)

    for product in result.products:
        if product.quantity is None or product.quantity <= 0 or product.unit is None:
            product.quantity = None
            product.unit = None

    return result


if __name__ == "__main__":
    image_path = input("Podaj ścieżkę do zdjęcia: ").strip().strip('"')
    result = recognize_products(image_path)

    print("\nRozpoznane produkty:")

    for product in result.products:
        if product.quantity is None:
            quantity_text = "ilość nieznana"
        else:
            quantity_text = f"{product.quantity:g} {product.unit}"

        print(f"- {product.name}: {quantity_text} | pewność: {product.confidence}")

    print("\nKomentarz:", result.comment)
