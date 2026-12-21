import os
from io import BytesIO
from pathlib import Path
from typing import get_args

import streamlit as st
from langchain_core.vectorstores import InMemoryVectorStore
from openai import APIConnectionError, APIStatusError, OpenAIError
from PIL import Image, ImageOps

from ai.documents import recipes_to_documents
from ai.loader import load_recipes
from ai.ranking import PANTRY, RankedRecipe, rank_recipes
from ai.recipes import Recipe, RecipeIngredient, Unit
from ai.vector_store import build_vector_store
from ai.vision import recognize_products
from backend.recommend import recommend

RECIPES_PATH = Path(__file__).parent / "data" / "recipes.json"


@st.cache_resource(show_spinner=False)
def recipe_index(recipes: list[Recipe]) -> InMemoryVectorStore:
    return build_vector_store(recipes_to_documents(recipes))


def find_recipes(names: list[str]) -> list[RankedRecipe]:
    recipes = load_recipes(RECIPES_PATH)
    if os.getenv("OPENAI_API_KEY"):
        try:
            return recommend(recipe_index(recipes), recipes, names)
        except OpenAIError:
            st.warning("Wyszukiwanie online jest niedostępne. Dopasowano przepisy lokalnie.")
    return rank_recipes(recipes, names)


@st.cache_data(scope="session", max_entries=1, show_spinner=False)
def photo_preview(data: bytes) -> Image.Image:
    with Image.open(BytesIO(data)) as image:
        image.thumbnail((440, 300))
        return ImageOps.exif_transpose(image)


def photo_input() -> None:
    photo = st.file_uploader(
        "Dodaj zdjęcie produktów lub wpisz składniki poniżej",
        type=["jpg", "jpeg", "png", "heic", "heif"],
    )
    if photo is not None:
        try:
            st.image(photo_preview(photo.getvalue()), alt="Podgląd zdjęcia produktów")
        except (OSError, ValueError, Image.DecompressionBombError):
            st.error("Nie można odczytać zdjęcia. Wybierz inny plik.")
            photo = None

    if not st.button("Rozpoznaj produkty", disabled=photo is None):
        return

    try:
        with st.spinner("Rozpoznaję produkty…"):
            result = recognize_products(photo)
    except APIConnectionError:
        st.error("Nie udało się połączyć. Sprawdź, czy aplikacja ma dostęp do internetu.")
        return
    except APIStatusError as error:
        st.error(f"Wystąpił błąd {error.status_code} podczas rozpoznawania zdjęcia.")
        return
    except ValueError as error:
        st.error(str(error))
        return
    except Exception:
        st.error("Nie udało się rozpoznać produktów. Spróbuj ponownie lub wpisz je ręcznie.")
        return

    if not result.products:
        st.info("Nie rozpoznano produktów. Spróbuj z innym zdjęciem lub wpisz je ręcznie.")
        return

    st.session_state.ingredient_rows = [
        product.model_dump(include={"name", "quantity", "unit"}) for product in result.products
    ]
    st.session_state.ingredient_version += 1


def edit_ingredients() -> list[dict]:
    st.subheader("Składniki")
    st.caption("Wpisz produkty w liczbie pojedynczej.")
    rows = st.data_editor(
        st.session_state.ingredient_rows,
        column_config={
            "name": st.column_config.TextColumn("Produkt", required=True),
            "quantity": st.column_config.NumberColumn("Ilość", min_value=0.0),
            "unit": st.column_config.SelectboxColumn("Jednostka", options=get_args(Unit)),
        },
        hide_index=True,
        placeholder="",
        num_rows="dynamic",
        key=f"ingredients_editor_{st.session_state.ingredient_version}",
    )
    ingredients = []
    for row in rows:
        name = (row.get("name") or "").strip().lower()
        if not name:
            continue
        quantity = row.get("quantity")
        unit = row.get("unit")
        if quantity is None or quantity <= 0 or not unit:
            quantity = unit = None
        ingredients.append({"name": name, "quantity": quantity, "unit": unit})
    return ingredients


def ingredient_label(item: RecipeIngredient) -> str:
    if item.quantity is None:
        return item.name
    amount = f"{item.quantity:g}".replace(".", ",")
    return f"{item.name} – {amount} {item.unit or ''}".rstrip()


def show_recipe(result: RankedRecipe) -> None:
    recipe = result.recipe
    st.subheader(recipe.name)
    st.caption(f"{recipe.time_minutes} min · Porcje: {recipe.servings} · Dopasowanie: {result.score:.0%}")
    st.write("Masz:", ", ".join(result.matched))
    if result.missing:
        st.write("Brakuje:", ", ".join(result.missing))
    with st.expander("Zobacz przepis"):
        st.markdown("**Składniki**")
        st.markdown("\n".join(f"- {ingredient_label(item)}" for item in recipe.ingredients))
        st.markdown("**Przygotowanie**")
        st.markdown("\n".join(f"{i}. {step}" for i, step in enumerate(recipe.steps, 1)))


def show_recommendations(results: list[RankedRecipe]) -> None:
    st.header("Przepisy")
    st.caption(
        "Porównujemy nazwy produktów."
        f"({', '.join(sorted(PANTRY))})."
    )
    matches = [result for result in results if result.matched]
    if not matches:
        st.info("Brak pasujących przepisów.")
        return

    for result in matches:
        show_recipe(result)


st.set_page_config(page_title="FridgeRescue")
st.session_state.setdefault("ingredient_rows", [{"name": "", "quantity": None, "unit": None}])
st.session_state.setdefault("ingredient_version", 0)

st.title("FridgeRescue")
photo_input()
ingredients = edit_ingredients()

if ingredients != st.session_state.get("ingredients"):
    st.session_state.ingredients = ingredients
    st.session_state.pop("recommendations", None)

if st.button("Szukaj przepisów", disabled=not ingredients):
    names = [item["name"] for item in ingredients]
    try:
        with st.spinner("Szukam przepisów…"):
            st.session_state.recommendations = find_recipes(names)
    except (OSError, ValueError):
        st.session_state.pop("recommendations", None)
        st.error("Nie udało się wczytać bazy przepisów.")

if "recommendations" in st.session_state:
    show_recommendations(st.session_state.recommendations)
