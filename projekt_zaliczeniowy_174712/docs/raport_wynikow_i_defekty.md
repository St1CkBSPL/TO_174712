# Raport z wykonania testów, analiza wyników i wykryte defekty

## 1. Środowisko i podsumowanie uruchomienia

- **Data wykonania:** 2026-12-05
- **System operacyjny:** Windows 11 (`win32`)
- **Python / narzędzia:** Python `3.13.9`, `pytest 9.2.0`, `selenium 4.54.0`, `pytest-html 4.2.0`
- **Przeglądarka:** Google Chrome (`--headless=new`, rozdzielczość `1440x960`)
- **Testowana aplikacja:** EventFlow uruchomiona lokalnie (`http://localhost:3000`, backend FastAPI `http://localhost:8000` na izolowanej bazie SQLite zainicjalizowanej migracjami Alembic i skryptem `seed.py`)
- **Wygenerowany raport HTML:** [`reports/report.html`](../reports/report.html)
- **Wynik końcowy:** **29 passed, 0 failed, 0 skipped** (czas całkowity: `197.47 s`)

---

## 2. Zestawienie wyników przypadków testowych

| ID | Funkcjonalność | Nazwa testu w `pytest` | Liczba wykonań | Wynik | Uwagi |
| --- | --- | --- | --- | --- | --- |
| `TC-01` | F1 | `test_tc01_filter_demo_profiles_by_role` | 4 | PASSED | Wszystkie 4 klasy ról zweryfikowane |
| `TC-02` | F1 | `test_tc02_coordinator_login_and_logout` | 1 | PASSED | Pełny cykl logowania i wylogowania |
| `TC-03` | F1 | `test_tc03_volunteer_login_rbac_and_logout` | 1 | PASSED | Potwierdzona separacja widoku RBAC |
| `TC-04` | F2 | `test_tc04_create_single_day_event_boundary` | 1 | PASSED | Brzeg `end_date == start_date` |
| `TC-05` | F2 | `test_tc05_reject_event_when_end_date_before_start_date` | 1 | PASSED | Walidacja negatywna dat w modalu |
| `TC-06` | F2 | `test_tc06_create_map_zone_via_interactive_map` | 1 | PASSED | Interakcja z mapą Leaflet + modal |
| `TC-07` | F2 | `test_tc07_edit_existing_map_zone` | 1 | PASSED | Aktualizacja nazwy i opisu punktu |
| `TC-08` | F2 | `test_tc08_delete_map_zone_with_confirm_alert_dismiss_and_accept` | 1 | PASSED | Obsługa `dismiss()` i `accept()` dla `window.confirm` |
| `TC-09` | F2 | `test_tc09_map_zone_coordinates_boundary_value_analysis` | 7 | PASSED | 3 brzegi poprawne + 4 niepoprawne |
| `TC-10` | F3 | `test_tc10_equipment_create_edit_and_stock_buttons` | 1 | PASSED | CRUD zasobu + korekty `-`/`+` i blokada górnej granicy |
| `TC-11` | F3 | `test_tc11_reject_equipment_when_available_exceeds_total` | 2 | PASSED | Oba przypadki BVA `available > total` zablokowane |
| `TC-12` | F3 | `test_tc12_catalog_search_and_category_filtering` | 1 | PASSED | Filtr kategorii, wyszukiwarka i pusty wynik |
| `TC-13` | F3 | `test_tc13_warehouse_transfer_positive_and_negative_bva` | 1 | PASSED | 2 scenariusze negatywne + poprawny transfer |
| `TC-14` | F4 | `test_tc14_create_assigned_and_open_shifts` | 1 | PASSED | Zmiana obsadzona i zmiana otwarta |
| `TC-15` | F4 | `test_tc15_reject_invalid_shift_time_window_bva` | 2 | PASSED | `end == start` oraz `end < start` odrzucone |
| `TC-16` | F4 | `test_tc16_shift_overlap_conflict_and_adjacent_half_open_boundary` | 1 | PASSED | Kolizja zablokowana; styk `12:00–12:00` zaakceptowany |
| `TC-17` | F5 | `test_tc17_volunteer_incident_generates_urgent_task_for_coordinator` | 1 | PASSED | Zgłoszenie wolontariusza tworzy pilne zadanie |
| `TC-18` | F5 | `test_tc18_volunteer_claims_and_completes_task_resolving_incident` | 1 | PASSED | Z obejściem defektu `BUG-01` (ręczne odświeżenie) |

---

## 3. Zgłoszenia wykrytych defektów

### BUG-01 — Brak automatycznego odświeżenia listy zadań wolontariusza po zgłoszeniu incydentu

- **Identyfikator:** `BUG-01`
- **Priorytet:** Średni (Medium)
- **Moduł aplikacji:** Panel wolontariusza (`VolunteerDashboard` — formularz `Zgłoś incydent` i zakładka `Zadania`)
- **Środowisko:** EventFlow frontend (`http://localhost:3000`), Chrome 131+, Windows 11
- **Warunki wstępne:** Użytkownik zalogowany jako Wolontariusz (np. `Piotr Wiśniewski`).
- **Kroki do odtworzenia:**
  1. Przejdź do zakładki `Zgłoś`.
  2. Wybierz punkt `Punkt Start/Meta`, priorytet `Krytyczny`, kategorię `Bezpieczeństwo`, wpisz tytuł i opis zgłoszenia.
  3. Kliknij `Wyślij zgłoszenie` i poczekaj na komunikat potwierdzający `Zgłoszenie dotarło do koordynatora i opublikowało zadanie.`.
  4. Natychmiast przełącz zakładkę na `Zadania` i wybierz filtr `Do zrobienia`.
- **Oczekiwany rezultat:** Nowo utworzone zadanie operacyjne (utworzone po stronie backendu w tej samej transakcji co incydent) jest natychmiast widoczne na liście zadań wolontariusza.
- **Rzeczywisty rezultat:** Lista zadań nie zawiera nowo utworzonego zadania aż do ręcznego kliknięcia przycisku `Odśwież` w nagłówku lub do upływu 20-sekundowego interwału odpytywania (polling).
- **Analiza techniczna i obejście w teście:** Komponent `VolunteerIncidentForm` nie otrzymuje funkcji zwrotnej odświeżającej stan (`loadData(true)`) po poprawnym wywołaniu `api.createIncident(...)`. W teście automatycznym `TC-18` zastosowano udokumentowane obejście w postaci jawnego wywołania `volunteer_page.refresh()` przed przejściem do zakładki `Zadania`, aby umożliwić pełną weryfikację dalszego przepływu podejmowania i kończenia zadania bez modyfikowania kodu aplikacji.

---

## 4. Napotkane problemy ze stabilnością testów i zastosowane rozwiązania

1. **Wprowadzanie wartości do pól `type="date"` oraz `type="datetime-local"` w React:**
   - *Problem:* Standardowe `send_keys()` dla kontrolek daty i godziny zależy od formatu regionalnego systemu operacyjnego Windows (`DD.MM.YYYY` vs `MM/DD/YYYY`), co powoduje niestabilność testów między maszynami.
   - *Rozwiązanie:* W klasie bazowej `BasePage` dodano metodę `set_react_input_value()`, która korzysta z natywnego settera `HTMLInputElement.prototype.value` i wysyła zdarzenia `input` oraz `change`, gwarantując deterministyczną aktualizację stanu komponentów React niezależnie od locale.

2. **Niezależność i powtarzalność testów przy współdzielonej bazie danych:**
   - *Problem:* Wielokrotne uruchamianie testów przeciwko tej samej bazie danych mogłoby powodować błędy unikalności nazw punktów/sprzętu lub kolizje harmonogramu dla tych samych wolontariuszy.
   - *Rozwiązanie:* Testy mutujące dane tworzą izolowane wydarzenia testowe z unikalnym identyfikatorem (`unique_label()`), a testy harmonogramu (`TC-14`–`TC-16`) operują dodatkowo na unikalnie wyznaczonych przyszłych datach.

3. **Natywne okno `window.confirm` a automatyczne zrzuty ekranu:**
   - *Problem:* Jeśli test zakończy się błędem w momencie otwartego alertu przeglądarki, wywołanie `driver.save_screenshot()` zgłasza `UnexpectedAlertPresentException`.
   - *Rozwiązanie:* Hook `pytest_runtest_makereport` w `conftest.py` sprawdza i zamyka ewentualny otwarty alert przed wykonaniem zrzutu ekranu, a sam plik PNG osadza bezpośrednio w samoistnym raporcie HTML (`--self-contained-html`).

4. **Asynchroniczne przeładowania widoków po operacjach zapisu:**
   - *Problem:* Natychmiastowe odczytanie DOM po wysłaniu modala prowadziło do `StaleElementReferenceException` lub odczytu nieaktualnej wartości.
   - *Rozwiązanie:* W całym projekcie wyłączono oczekiwanie niejawne (`implicitly_wait(0)`) i zastosowano wyłącznie `WebDriverWait` (oczekiwanie na zamknięcie modala, zniknięcie wskaźnika ładowania, pojawienie się toasta lub oczekiwanego stanu w tabeli) z ignorowaniem `StaleElementReferenceException` w warstwie `BasePage`.
