# FridgeRescue

## Cel
Aplikacja „co ugotować z tego, co mam w lodówce”: zdjęcie lub ręczne wpisanie produktów → zatwierdzenie składników → wyszukiwanie przepisów (RAG + tool calling) → 3 rekomendacje. Opcjonalny tryb Zero Waste uwzględnia daty ważności.

## Stos
Python, Streamlit, LangChain, langchain-openai, InMemoryVectorStore, Pydantic, LangSmith, pytest, GitHub Actions. Bez FastAPI, LangGraph i multi-agentów.
Modele z zajęć: `gpt-5.4-mini` (LLM), `text-embedding-3-small` (embeddingi).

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

## Kontrakt danych (wersja robocza – język nazw do ustalenia 30.11)
```json
{
  "ingredients": [
    {"name": "jajka", "quantity": 4, "unit": "szt", "expiry_date": "2026-12-03"}
  ],
  "zero_waste": false
}
```
`quantity`: liczba lub null · `unit`: g, kg, ml, l, szt lub null · `expiry_date`: RRRR-MM-DD lub null.

## Komendy
Do uzupełnienia, gdy powstanie kod (uruchomienie, testy, lint).

## Konwencje
- PEP 8, type hints, Pydantic dla danych przekazywanych między modułami.
- Praca na gałęziach i przez pull requesty; bez commitów prosto na `main`.
- Małe commity, jedna logiczna zmiana na commit: `feat:`, `fix:`, `test:`, `docs:`, `chore:`.

## Praca z agentem kodującym
- Cały kod (.py, .ipynb) piszemy same; agent działa jako korepetytor (`.claude/output-styles/tutor.md`).
- Blokady w `.claude/settings.json`: edycja .py/.ipynb, odczyt .env, git commit/push.
- Wzorce kodu pochodzą z notebooków zajęciowych w `materials/` (lokalnie, poza repo): 02b structured output i obraz, 03a RAG, 03b LangSmith, 04a tool calling, 04b create_agent.
- Kod zaadaptowany z zajęć oznaczamy komentarzem, np. `# wzorzec: TEG 03a, "Create a retriever"`.