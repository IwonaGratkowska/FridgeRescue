# Raport z użycia agentów kodujących

## Narzędzia
Claude Code 2.1.332 w PyCharm (wtyczka Claude Code [Beta]).

## Konfiguracja
- `CLAUDE.md` – opis projektu, kontrakt danych, konwencje.
- `.claude/output-styles/tutor.md` – tryb korepetytora: agent wyjaśnia, wskazuje wzorce i sprawdza kod, ale go nie pisze.
- `.claude/settings.json` – blokada edycji .py/.ipynb, odczytu .env oraz git commit/push.

Dlaczego tryb korepetytora: każdą linijkę kodu musimy umieć obronić, więc kod piszemy same.

## Zakres użycia
- Agent prowadził pytaniami i wskazówkami, sprawdzał napisany przeze mnie kod, uruchamiał testy i przypadki brzegowe.
- Cały kod .py (aplikacja i testy) napisałam sama. Agent edytował tylko pliki pomocnicze: `CLAUDE.md`, `AGENTS_REPORT.md`, opisy pull requestów.
- Polecenie „pokaż rozwiązanie” (gotowy kod od agenta) nie zostało użyte.

## Dziennik
| Data | Zadanie | Co zrobił agent | Co nie zadziałało | Co poprawiłam ręcznie | Jak zweryfikowałam |
|---|---|---|---|---|---|
| 27.11.2026 | Szkielet repozytorium | Nic – szkielet i konfigurację przygotowałam ręcznie | – | – | `git status`, przegląd plików |
| 30.11.2026 | Modele danych przepisu (Pydantic) | Wskazał błędy stylu PEP 8, prowadził pytaniami pole po polu, sprawdzał walidację na danych z JSON | Naciskał na drobne poprawki stylu, które uznałam za nieistotne | Cały kod modeli; decyzje projektowe (które pola wymagane) | Walidacja pliku z przepisami i przypadków brzegowych |
| 2.12.2026 | Wczytywanie przepisów z JSON | Wskazówki krok po kroku, uruchamianie kodu, wykrycie błędu kodowania polskich znaków | Agent uruchamiał kod w innych ustawieniach kodowania znaków niż mój komputer, więc początkowo nie zauważył psujących się polskich liter; za dużo uwag naraz | Cały kod funkcji | Uruchomienie na pliku z przepisami i na nieistniejącym pliku |
| 3.12.2026 | Testy pytest, opis przepisu do wyszukiwania | Wyjaśnił podstawy pytest, podsuwał przypadki testowe | Przykłady agenta zawierały fragmenty, które łatwo było omyłkowo przenieść do własnego kodu | Kod i 4 testy | `python -m pytest` |
| 4.12.2026 | Przygotowanie przepisów do RAG (`Document`) | Wskazówki, wykrycie błędnego automatycznego importu podpowiedzianego przez IDE | – | Kod i test | `python -m pytest` (5 testów) |
| 11.12.2026 | Vector store, wyszukiwanie przepisów, 30 przepisów | Wskazał wzorce w notebooku z zajęć, zaproponował test bez API (sztuczne embeddingi), sprawdził wyszukiwanie na prawdziwym API | Wskazał niewłaściwy fragment materiałów z zajęć; przy jednym błędzie jego wskazówki były za mało konkretne i potrzebowałam kilku prób | Kod, 2 testy, przepisy | `python -m pytest` (27 testów), próbne wyszukiwanie |
| 12.12.2026 | Ranking przepisów (wybór 3 najlepszych do zawartości lodówki) i połączenie go z wyszukiwaniem | Rozbił zadanie na małe kroki, wykrył niezgodną nazwę w liście produktów „zawsze w domu” („mąka” zamiast „mąka pszenna”) | Na początku podał kilka kroków i pytań w jednej wiadomości – przestałam rozumieć, przez co się pogubiłam | Cały kod rankingu, funkcji łączącej wyszukiwanie z rankingiem i 4 testy; decyzje: lista produktów „zawsze w domu” (sól, olej…), wynik 1.0 dla przepisu bez składników z lodówki, przy remisie kolejność z wyszukiwania | `python -m pytest` (31 testów), próba rankingu na pliku z przepisami |

## Wnioski
- **Zadziałało:**
  - Agent nie pisał kodu, tylko naprowadzał i sprawdzał, dzięki czemu rozumiem i mogę obronić każdą linię.
  - Agent uruchamiał mój kod i testy, więc jego uwagi opierały się na faktycznych wynikach, a nie na domysłach.
  - Agent zaproponował test wyszukiwania przepisów bez łączenia z OpenAI (zamiast prawdziwego modelu embeddingów – prosty zamiennik do testów). Taki test nic nie kosztuje i może działać automatycznie na GitHubie.
- **Nie zadziałało:**
  - Agent uruchamiał kod w innych ustawieniach niż mój komputer (inne kodowanie znaków), więc początkowo nie zauważył, że u mnie polskie litery w przepisach się psują. Błąd wyszedł dopiero przy ponownym sprawdzeniu.
  - Zdarzały się pomyłki agenta, np. wskazanie niewłaściwego fragmentu materiałów z zajęć.
  - Na początku agent podawał po kilka uwag naraz i nie zawsze jasno, co spowalniało pracę. Po mojej prośbie wskazówki stały się krótsze i bardziej konkretne.
- **Ręcznie:** cały kod aplikacji i testów napisałam sama; agent zmieniał tylko pliki z dokumentacją.