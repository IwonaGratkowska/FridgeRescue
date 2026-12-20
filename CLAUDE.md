# FridgeRescue

## Cel
Aplikacja „co ugotować z tego, co mam w lodówce”: zdjęcie lub ręczne wpisanie produktów → zatwierdzenie składników → wyszukiwanie przepisów (RAG + tool calling) → 3 rekomendacje. Opcjonalny tryb Zero Waste uwzględnia daty ważności.

## Stos
Python, Streamlit, LangChain, langchain-openai, InMemoryVectorStore, Pydantic, LangSmith, pytest, GitHub Actions. Bez FastAPI, LangGraph i multi-agentów.
Modele OpenAI: LLM do wyboru. Embeddingi `text-embedding-3-small` – ten sam model do budowy indeksu i do zapytań.

## Struktura
- `frontend/` – interfejs Streamlit
- `backend/` – łączenie modułów w całość
- `ai/` – Vision, RAG, ranking, tool calling
- `data/` – przepisy w JSON
- `tests/unit`, `tests/integration`, `tests/e2e` – testy pytest

## Podział pracy
- Iwona: RAG, ranking, tool calling, Zero Waste, testy rekomendacji, CI.
- Julia: Vision, Streamlit, daty ważności w UI, testy Vision/UI.
- Wspólnie: kontrakt danych, integracja, testy e2e, README.

## Kontrakt danych (propozycja do akceptacji 30.11)
```json
{
  "ingredients": [
    {"name": "mleko", "quantity": 1, "unit": "l", "expiry_date": "2026-12-02"},
    {"name": "jajko", "quantity": 6, "unit": "szt", "expiry_date": null}
  ],
  "zero_waste": false
}
```
- `name`: po polsku, małymi literami, mianownik liczby pojedynczej (`"jajko"`, nie `"jajka"`).
- `quantity`: liczba albo `null` – „pół” zapisujemy jako `0.5`, nigdy jako tekst.
- `unit`: jedna z `g`, `kg`, `ml`, `l`, `szt`, `opakowanie`, `łyżka`, `łyżeczka`, `szklanka`, `szczypta` albo `null`.
- `expiry_date`: `RRRR-MM-DD` albo `null`.
- Miary domowe (łyżka, szklanka) są pełnoprawne – przepisy zapisujemy tak, żeby dało się gotować bez wagi kuchennej.
- Na później (opcjonalnie): pole `aliases` z odmianami nazwy i wersja angielska.

## Komendy
Z katalogu głównego projektu, w aktywnym `.venv`:
- instalacja zależności: `python -m pip install -r requirements.txt`
- klucz API: skopiuj `.env.example` do `.env` i uzupełnij `OPENAI_API_KEY`
- testy: `python -m pytest` (bez wywołań API)
- uruchomienie aplikacji: do uzupełnienia po scaleniu interfejsu Streamlit
- lint: nie skonfigurowany

## Konwencje
- PEP 8, type hints, Pydantic dla danych przekazywanych między modułami.
- Praca na gałęziach i przez pull requesty; bez commitów prosto na `main`.
- Małe commity, jedna logiczna zmiana na commit: `feat:`, `fix:`, `test:`, `docs:`, `chore:`.

## Praca z agentem kodującym
- Cały kod (.py, .ipynb) piszemy same; agent działa jako korepetytor (`.claude/output-styles/tutor.md`).
- Blokady w `.claude/settings.json`: edycja .py/.ipynb, odczyt .env, git commit/push.
- Wzorce kodu pochodzą z notebooków zajęciowych w `materials/` (lokalnie, poza repo): 02b structured output i obraz, 03a RAG, 03b LangSmith, 04a tool calling, 04b create_agent.
- Kod zaadaptowany z zajęć oznaczamy komentarzem, np. `# wzorzec: TEG 03a, "Create a retriever"`.