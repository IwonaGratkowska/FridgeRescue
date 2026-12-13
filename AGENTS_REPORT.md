# Raport z użycia agentów kodujących

## 1. Narzędzia
- **Iwona:** Claude Code 2.1.332 w PyCharm (wtyczka Claude Code [Beta]).
- **Julia:** _do uzupełnienia_

## 2. Do czego
Agent działał jako korepetytor: prowadził pytaniami i wskazówkami, wskazywał wzorce w notebookach z zajęć, czytał nasz kod, uruchamiał testy i sprawdzał przypadki brzegowe. Cały kod .py (aplikacja i testy) napisałyśmy same. Agent edytował tylko pliki pomocnicze: `CLAUDE.md`, `AGENTS_REPORT.md`, opisy pull requestów.

| Etap | Kto | Jak pomógł agent | Weryfikacja |
|---|---|---|---|
| Modele danych i wczytywanie przepisów z JSON | Iwona | Prowadził pole po polu, wykrył problem z kodowaniem polskich znaków | Walidacja pliku z przepisami, przypadki brzegowe |
| RAG: dokumenty, vector store, wyszukiwanie | Iwona | Wskazał wzorce z notebooka 03a, zaproponował testy bez API (sztuczne embeddingi) | `python -m pytest`, próbne wyszukiwanie na API |
| Ranking i rekomendacja | Iwona | Rozbił zadanie na małe kroki, wykrył niezgodną nazwę w liście produktów „zawsze w domu” | `python -m pytest`, ranking na pliku z przepisami |
| Test na prawdziwych embeddingach | Iwona | Wskazówki do pomijania testu bez klucza API (`skipif`), uruchomienie z kluczem i bez | 32 testy; bez klucza test pominięty |
| Vision | Julia | _do uzupełnienia_ | |
| Interfejs Streamlit | Julia | _do uzupełnienia_ | |

## 3. Konfiguracja
- `CLAUDE.md` – opis projektu, kontrakt danych, konwencje, komendy.
- `.claude/output-styles/tutor.md` – tryb korepetytora: agent wyjaśnia, wskazuje wzorce i sprawdza kod, ale go nie pisze. Gotowe rozwiązanie tylko na wyraźne polecenie „pokaż rozwiązanie” i z wpisem w raporcie (nie zostało użyte).
- `.claude/settings.json` – blokada edycji .py/.ipynb, odczytu `.env` oraz `git commit`/`push`.

Dlaczego tak: każdą linijkę kodu musimy umieć obronić, więc kod piszemy same.

## 4. Co zadziałało, a co nie
**Zadziałało:**
- Agent nie pisał kodu, tylko naprowadzał i sprawdzał – rozumiemy i możemy obronić każdą linię.
- Agent uruchamiał nasz kod i testy, więc jego uwagi opierały się na faktycznych wynikach, a nie na domysłach.
- Testy bez łączenia z OpenAI (sztuczne embeddingi) nic nie kosztują i mogą działać automatycznie na GitHubie; test na prawdziwym API pomija się bez klucza.

**Nie zadziałało:**
- Agent podawał na początku po kilka uwag i pytań w jednej wiadomości, a krótkie przykłady ginęły w dłuższym tekście. Po naszej prośbie wskazówki stały się krótsze: jeden krok na raz.
- Agent czasem naciskał na drobne poprawki stylu, które uznałyśmy za nieistotne.
- Agent nie zawsze wyjaśniał cel kroku, zanim o niego poprosił, przez co trudno było zrozumieć, czego oczekuje.
- _Julia: do uzupełnienia_

## 5. Co musiałyśmy poprawić ręcznie
- Agent uruchamiał kod z innymi ustawieniami kodowania znaków niż nasze komputery i początkowo nie zauważył, że polskie litery w przepisach się psują – błąd wyszedł dopiero przy ponownym sprawdzeniu.
- Agent wskazał niewłaściwy fragment materiałów z zajęć – właściwy wzorzec znalazłyśmy same.
- Przykłady agenta zawierały fragmenty, które łatwo było omyłkowo przenieść do własnego kodu – pilnowałyśmy, żeby pisać od zera.
- IDE podpowiedziało błędny automatyczny import – agent go wykrył, poprawiłyśmy ręcznie.
- _Julia: do uzupełnienia_
