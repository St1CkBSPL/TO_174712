# Projekt zaliczeniowy — Automatyzacja testów aplikacji webowej EventFlow (Selenium WebDriver + pytest)

Projekt zaliczeniowy z przedmiotu **Testowanie oprogramowania** realizowany w języku Python z wykorzystaniem **Selenium WebDriver**, frameworka **pytest** oraz wzorca architektonicznego **Page Object Model (POM)**.

- **Temat projektu:** Testy aplikacji webowej przygotowanej w ramach innego przedmiotu (Temat 5) z naciskiem na operacje CRUD, techniki projektowania testów (EP/BVA) oraz obsługę elementów dynamicznych (modale, toasty, mapa Leaflet, natywny `window.confirm`).
- **Testowana aplikacja:** **EventFlow** — system logistyczny do zarządzania wydarzeniem masowym (frontend: React + Vite + TailwindCSS + Leaflet; backend: FastAPI + SQLAlchemy + PostgreSQL/SQLite) uruchamiany lokalnie.

---

## 1. Zakres i kluczowe cechy projektu

- **5 przetestowanych funkcjonalności (F1–F5):**
  1. Logowanie demonstracyjne, filtrowanie profili według ról i separacja widoków RBAC (`test_auth_and_roles.py`).
  2. Zarządzanie wydarzeniami (BVA dat) oraz pełny CRUD punktów na interaktywnej mapie z obsługą natywnego okna `window.confirm` i BVA współrzędnych (`test_events_and_map_crud.py`).
  3. Magazyn, katalog zasobów, filtrowanie/wyszukiwanie, korekty stanów `-`/`+` i transfery między punktami (`test_warehouse_and_transfers.py`).
  4. Harmonogram zmian wolontariuszy, walidacja okien czasowych i reguła półotwartych przedziałów kolizji (`test_schedule_and_conflicts.py`).
  5. Przepływ E2E między Wolontariuszem a Koordynatorem: zgłoszenie incydentu → automatyczne zadanie operacyjne → podjęcie i ukończenie (`test_incident_task_workflow.py`).
- **18 udokumentowanych przypadków testowych (`TC-01` – `TC-18`)**, co przy parametryzacji danych daje **29 niezależnych wykonań**.
- **Wyłącznie jawne oczekiwania (`WebDriverWait`):** `driver.implicitly_wait(0)` oraz brak `time.sleep()` w kodzie testów i Page Objectów.
- **Świadome, odporne lokalizatory:** wykorzystanie atrybutów `id`, `aria-label`, `role="dialog"`, `role="status"` oraz relatywnych wyrażeń CSS/XPath (bez kruchych absolutnych ścieżek XPath).
- **Raportowanie i diagnostyka:** automatyczne generowanie raportu HTML (`reports/report.html`) oraz automatyczny zapis zrzutów ekranu przy błędach do `reports/screenshots/` z ich osadzeniem w raporcie HTML.
- **Zgodność ze standardami:** PEP 8, spójne adnotacje typów (`type hinting`) we wszystkich modułach, polskie docstringi i komentarze.

---

## 2. Struktura projektu

```text
projekt_zaliczeniowy_174712/
├── config/
│   ├── __init__.py
│   └── settings.py                  # Adresy URL, timeouty WebDriverWait, rozdzielczość okna
├── data/
│   ├── __init__.py
│   └── test_data.py                 # Dane testowe EP/BVA, parametryzacja, generator unikalnych nazw
├── pages/                           # Warstwa Page Object Model (POM)
│   ├── __init__.py
│   ├── base_page.py                 # Klasa bazowa (WebDriverWait, modale, toasty, alerty, walidacja HTML5)
│   ├── login_page.py                # Ekran wyboru profilu i filtrowania ról
│   ├── coordinator_nav.py           # Nawigacja koordynatora, wybór i tworzenie wydarzeń
│   ├── map_page.py                  # Mapa Leaflet oraz CRUD punktów z obsługą window.confirm
│   ├── warehouse_page.py            # Katalog zasobów, filtry, korekty -/+ i transfery
│   ├── schedule_page.py             # Harmonogram zmian i wykrywanie kolizji
│   ├── tasks_incidents_page.py      # Widoki Zadania i Incydenty koordynatora
│   └── volunteer_page.py            # Panel wolontariusza (Start, Zadania, Zgłoś incydent)
├── tests/                           # 5 niezależnych modułów testowych (TC-01..TC-18)
│   ├── __init__.py
│   ├── test_auth_and_roles.py
│   ├── test_events_and_map_crud.py
│   ├── test_warehouse_and_transfers.py
│   ├── test_schedule_and_conflicts.py
│   └── test_incident_task_workflow.py
├── docs/
│   ├── plan_testow.md               # Pełny plan testów (18 przypadków) + macierz pokrycia
│   └── raport_wynikow_i_defekty.md  # Zestawienie wyników, zgłoszenie BUG-01 i wnioski dot. stabilności
├── reports/
│   └── report.html                  # Samoistny raport HTML wygenerowany przez pytest-html
├── conftest.py                      # Fixtures WebDriver (Chrome/Firefox), healthcheck i hook screenshotów
├── pytest.ini                       # Konfiguracja pytest i raportu HTML
├── requirements.txt                 # Zależności projektu
└── README.md
```

---

## 3. Instrukcja uruchomienia

### Krok 1: Uruchomienie testowanej aplikacji EventFlow lokalnie

Aplikację można uruchomić w jeden z dwóch sposobów (z katalogu głównego aplikacji EventFlow):

- **Przez Docker Compose (zalecane):**
  ```bash
  docker compose up --build
  ```
  Aplikacja dostępna jest pod adresem `http://localhost:3000`, a API pod `http://localhost:8000/api`.

- **Lokalnie bez Dockera (SQLite + serwer statyczny / Vite):**
  ```bash
  # Terminal 1 — backend
  cd backend
  alembic upgrade head
  python seed.py
  uvicorn app.main:app --host 127.0.0.1 --port 8000

  # Terminal 2 — frontend (dev lub zbudowany dist)
  cd frontend
  npm run dev -- --port 3000
  ```

### Krok 2: Przygotowanie środowiska testowego

```bash
cd projekt_zaliczeniowy_174712
python -m venv .venv

# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

### Krok 3: Uruchomienie testów

```bash
# Pełny zestaw testów (Chrome z oknem przeglądarki + wygenerowanie reports/report.html)
pytest

# Tryb bezokienkowy (headless) — wygodny do szybkiej weryfikacji i CI
pytest --headless

# Alternatywnie przez zmienne środowiskowe (np. w konfiguracji PyCharm):
# HEADLESS=1 BASE_URL=http://localhost:3000 pytest

# Uruchomienie na przeglądarce Firefox
pytest --browser=firefox --headless

# Uruchomienie wybranej grupy testów (markery: smoke, crud, validation, e2e, negative)
pytest -m smoke
pytest -m validation --headless
```

---

## 4. Wyniki i dokumentacja

- **Plan testów i macierz pokrycia funkcjonalności:** [`docs/plan_testow.md`](docs/plan_testow.md)
- **Zestawienie wyników wykonania, zgłoszenie wykrytego defektu (`BUG-01`) oraz analiza stabilności:** [`docs/raport_wynikow_i_defekty.md`](docs/raport_wynikow_i_defekty.md)
- **Wygenerowany raport `pytest-html`:** [`reports/report.html`](reports/report.html)

Ostatnie pełne wykonanie zestawu testów przeciwko lokalnie uruchomionej aplikacji EventFlow zakończyło się wynikiem **29 passed / 0 failed** (`197.47 s`, Chrome Headless). W trakcie automatyzacji wykryto i udokumentowano defekt **`BUG-01`** dotyczący braku automatycznego odświeżania listy zadań w panelu wolontariusza po wysłaniu zgłoszenia incydentu.
