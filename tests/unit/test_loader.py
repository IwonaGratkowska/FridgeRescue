from pathlib import Path
import pytest
from pydantic import ValidationError
import ai.loader as loader


def test_load_recipes():
    path = Path("data/recipes.json")
    result = loader.load_recipes(path)
    assert result[0].id == "owsianka-z-bananem"


def test_load_recipes_error(tmp_path: Path):
    path = tmp_path/"recipes.json"
    path.write_text('[{"id": "zupa"}]', encoding="utf-8")
    with pytest.raises(ValidationError):
        loader.load_recipes(path)


def test_empty_list(tmp_path: Path):
    path = tmp_path/"recipes.json"
    path.write_text('[]', encoding="utf-8")
    recipes = loader.load_recipes(path)
    assert recipes == []