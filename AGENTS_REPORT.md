# Raport z użycia agentów kodujących

## Narzędzia
Claude Code 2.1.332 w PyCharm (wtyczka Claude Code [Beta]).

## Konfiguracja
- `CLAUDE.md` – opis projektu, kontrakt danych, konwencje.
- `.claude/output-styles/tutor.md` – tryb korepetytora: agent wyjaśnia, wskazuje wzorce i sprawdza kod, ale go nie pisze.
- `.claude/settings.json` – blokada edycji .py/.ipynb, odczytu .env oraz git commit/push.

Dlaczego tryb korepetytora: każdą linijkę kodu musimy umieć obronić, więc kod piszemy same.

## Zakres użycia
Do uzupełnienia w trakcie projektu.

## Dziennik
| Data | Zadanie | Co zrobił agent | Co nie zadziałało | Co poprawiłam ręcznie | Jak zweryfikowałam |
|---|---|---|---|---|---|
| 27.11.2026 | Szkielet repozytorium | Nic – szkielet i konfigurację przygotowałam ręcznie | – | – | `git status`, przegląd plików |

## Wnioski
Do uzupełnienia: co zadziałało, a co nie.