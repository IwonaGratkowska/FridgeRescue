import base64
from io import BytesIO
from typing import get_args

import streamlit as st

from ai.recipes import Unit
from vision import prepare_image, recognize_products


st.set_page_config(page_title="FridgeRescue")
st.title("FridgeRescue")
st.write("Prześlij zdjęcie produktów, rozpoznaj składniki i popraw ich listę.")

if "ingredient_rows" not in st.session_state:
    st.session_state["ingredient_rows"] = []
    st.session_state["ingredient_version"] = 0

uploaded_photo = st.file_uploader(
    "Wybierz zdjęcie produktów",
    type=["jpg", "jpeg", "png", "heic", "heif"],
)

photo_ready = False
if uploaded_photo is not None:
    photo_bytes = uploaded_photo.getvalue()
    try:
        preview = base64.b64decode(prepare_image(BytesIO(photo_bytes)))
        st.image(preview, caption=uploaded_photo.name)
        photo_ready = True
    except (OSError, ValueError):
        st.error("Nie można odczytać zdjęcia. Wybierz inny plik.")

st.caption("Rozpoznawanie zastąpi obecną listę składników.")
if st.button("Rozpoznaj produkty", disabled=not photo_ready):
    try:
        with st.spinner("Rozpoznawanie produktów…"):
            result = recognize_products(BytesIO(photo_bytes))
    except ValueError as error:
        st.error(str(error))
    except Exception:
        st.error(
            "Nie udało się rozpoznać produktów. "
            "Sprawdź połączenie lub klucz API i spróbuj ponownie."
        )
    else:
        st.session_state["ingredient_rows"] = [
            {
                "name": product.name,
                "quantity": product.quantity,
                "unit": product.unit,
            }
            for product in result.products
        ]
        st.session_state["ingredient_version"] += 1
        if result.products:
            st.success("Produkty rozpoznane. Sprawdź i popraw listę poniżej.")
        else:
            st.info("Nie rozpoznano produktów. Możesz wpisać składniki ręcznie.")

st.subheader("Składniki")
st.write("Popraw nazwę, ilość lub jednostkę. Możesz dodawać i usuwać wiersze.")
edited_rows = st.data_editor(
    st.session_state["ingredient_rows"]
    or [{"name": "", "quantity": None, "unit": None}],
    column_config={
        "name": st.column_config.TextColumn("Produkt", required=True),
        "quantity": st.column_config.NumberColumn("Ilość", min_value=0.0),
        "unit": st.column_config.SelectboxColumn("Jednostka", options=get_args(Unit)),
    },
    num_rows="dynamic",
    key=f"ingredients_editor_{st.session_state['ingredient_version']}",
)

ingredients = []
for row in edited_rows:
    name = (row.get("name") or "").strip().lower()
    if not name:
        continue
    quantity = row.get("quantity")
    unit = row.get("unit")
    if quantity is None or quantity <= 0 or unit is None:
        quantity = None
        unit = None
    ingredients.append({"name": name, "quantity": quantity, "unit": unit})

st.session_state["ingredients"] = ingredients
if any(ingredient["quantity"] is None for ingredient in ingredients):
    st.info("Uzupełnij brakujące ilości i jednostki produktów w tabeli.")
st.caption(f"Liczba składników: {len(st.session_state['ingredients'])}")
