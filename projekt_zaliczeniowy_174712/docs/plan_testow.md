# Plan testów i macierz pokrycia — EventFlow (projekt_zaliczeniowy_174712)

## 1. Opis testowanej aplikacji i zakresu testów

Przedmiotem testów jest aplikacja webowa **EventFlow** (*System logistyczny do zarządzania wydarzeniem masowym*) zrealizowana w architekturze klient–serwer (React + Vite + TailwindCSS + Leaflet oraz FastAPI + SQLAlchemy + PostgreSQL/SQLite). Aplikacja integruje:
- logowanie demonstracyjne z kontrolą dostępu opartą na rolach (`ADMIN`, `COORDINATOR`, `VOLUNTEER`),
- zarządzanie wydarzeniami oraz interaktywną mapę punktów wydarzenia (Leaflet / OpenStreetMap),
- katalog zasobów, stany magazynowe i transfery sprzętu między punktami,
- harmonogram zmian wolontariuszy z kontrolą nakładania się dyżurów,
- zgłoszenia incydentów z terenu automatycznie generujące zadania operacyjne.

Zakres testów obejmuje **5 kluczowych funkcjonalności (F1–F5)** i **18 udokumentowanych przypadków testowych (`TC-01` – `TC-18`)**, które przy uwzględnieniu parametryzacji danych realizują **29 niezależnych wykonań testowych**.

### Zastosowane techniki projektowania testów

- **Podział na klasy równoważności (EP):** filtrowanie profili wg ról, podział współrzędnych na poprawne/niepoprawne, zgodne/różne punkty w transferze magazynowym, kategorie sprzętu i statusy zadań.
- **Analiza wartości brzegowych (BVA):**
  - daty wydarzenia: `end_date == start_date` (brzeg poprawny) oraz `end_date = start_date - 1 dzień` (brzeg niepoprawny),
  - współrzędne geograficzne: `-90`, `90`, `-180`, `180` (brzegi poprawne) oraz `-90.01`, `90.01`, `-180.01`, `180.01` (brzegi niepoprawne),
  - stany w katalogu sprzętu: `available == total` (blokada przycisku `+`), `available = total + 1`, `total = 0, available = 1`,
  - transfer magazynowy: `quantity = available + 1` (przekroczenie stanu o 1),
  - przedziały półotwarte zmian: `end_time == start_time`, `end_time < start_time`, nakładanie się zmian oraz styk dokładnie na granicy `start_2 == end_1` (np. `09:00–12:00` i `12:00–15:00`).

---

## 2. Specyfikacja przypadków testowych (TC-01 – TC-18)

### F1: Logowanie demonstracyjne, filtrowanie ról i separacja widoków (RBAC)

#### TC-01 — Filtrowanie profili demonstracyjnych według roli
- **Cel:** Weryfikacja poprawnego filtrowania listy użytkowników demonstracyjnych według wybranej roli.
- **Typ / Technika:** Pozytywny / EP (klasy równoważności ról), sparametryzowany (4 zestawy).
- **Warunki wstępne:** Aplikacja EventFlow uruchomiona lokalnie; baza zawiera zasianych użytkowników demonstracyjnych (1 admin, 1 koordynator, 6 wolontariuszy).
- **Kroki:**
  1. Otwórz ekran logowania aplikacji (`/`).
  2. Kliknij kolejno przyciski filtra roli: `Koordynator`, `Wolontariusz`, `Administrator`, `Wszyscy`.
  3. Odczytaj listę widocznych kart użytkowników i ich etykiet ról.
- **Dane testowe:** `ROLE_FILTER_CASES` (`Koordynator >= 1`, `Wolontariusz >= 6`, `Administrator >= 1`, `Wszyscy >= 8`).
- **Oczekiwany rezultat:** Dla każdego filtra wyświetlane są wyłącznie profile należące do wybranej roli (lub wszystkie dla `Wszyscy`), a ich liczba spełnia minimum wynikające z danych startowych.

#### TC-02 — Logowanie i wylogowanie użytkownika z rolą Koordynator
- **Cel:** Sprawdzenie pełnego cyklu logowania na profil koordynatora i powrotu na ekran wyboru profilu.
- **Typ / Technika:** Pozytywny / Smoke.
- **Warunki wstępne:** Otwarty ekran logowania.
- **Kroki:**
  1. Wybierz filtr `Koordynator`.
  2. Kliknij kartę profilu `Marek Kowalski`.
  3. Zweryfikuj nagłówek powitalny oraz widoczność panelu koordynatora.
  4. Kliknij `Zmień użytkownika` w pasku bocznym.
- **Dane testowe:** Profil `Marek Kowalski` (rola `COORDINATOR`).
- **Oczekiwany rezultat:** Wyświetla się panel koordynatora z powitaniem `Dzień dobry, Koordynatorze`; po wylogowaniu widoczny jest ponownie ekran `Wybierz profil`.

#### TC-03 — Logowanie Wolontariusza i kontrola dostępu (RBAC)
- **Cel:** Weryfikacja, że zalogowany wolontariusz trafia do widoku mobilnego i nie ma dostępu do panelu koordynatora.
- **Typ / Technika:** Pozytywny / RBAC.
- **Warunki wstępne:** Otwarty ekran logowania.
- **Kroki:**
  1. Wybierz filtr `Wolontariusz` i kliknij profil `Aleksandra Nowak`.
  2. Sprawdź nagłówek powitalny oraz brak bocznego menu koordynatora (`nav[aria-label='Główna nawigacja']`).
  3. Kliknij przycisk wylogowania (`Zmień użytkownika`).
- **Dane testowe:** Profil `Aleksandra Nowak` (rola `VOLUNTEER`).
- **Oczekiwany rezultat:** Wyświetla się widok `Dzień dobry, Wolontariuszu`, pasek koordynatora nie istnieje w DOM, a wylogowanie zwraca użytkownika na ekran logowania.

---

### F2: Zarządzanie wydarzeniami oraz pełny CRUD punktów na mapie

#### TC-04 — Utworzenie wydarzenia jednodniowego (wartość brzegowa dat)
- **Cel:** Sprawdzenie poprawnego tworzenia wydarzenia, gdy data zakończenia jest równa dacie rozpoczęcia.
- **Typ / Technika:** Pozytywny / CRUD + BVA (`end_date == start_date`).
- **Warunki wstępne:** Zalogowany koordynator (`Marek Kowalski`).
- **Kroki:**
  1. Kliknij `Utwórz nowe wydarzenie` w nagłówku panelu.
  2. Wypełnij nazwę, ustaw identyczną datę rozpoczęcia i zakończenia, wpisz lokalizację.
  3. Zatwierdź formularz przyciskiem `Utwórz wydarzenie`.
- **Dane testowe:** Unikalna nazwa `Bieg Jednodniowy <ID>`, `start_date = end_date = dziś + 2 dni`, lokalizacja `Park Centralny, Olsztyn`.
- **Oczekiwany rezultat:** Modal zamyka się, a nowo utworzone wydarzenie zostaje automatycznie ustawione jako aktywne na liście w nagłówku.

#### TC-05 — Odrzucenie wydarzenia z niepoprawnym zakresem dat
- **Cel:** Weryfikacja walidacji blokującej zapisanie wydarzenia, którego koniec przypada przed początkiem.
- **Typ / Technika:** Negatywny / BVA (`end_date = start_date - 1 dzień`).
- **Warunki wstępne:** Zalogowany koordynator.
- **Kroki:**
  1. Zapamiętaj nazwę bieżącego aktywnego wydarzenia.
  2. Otwórz modal `Utwórz nowe wydarzenie`.
  3. Ustaw `start_date = dziś + 10 dni` oraz `end_date = dziś + 9 dni` i wyślij formularz.
  4. Sprawdź komunikat błędu, zamknij modal i porównaj aktywne wydarzenie.
- **Dane testowe:** `start_date = dziś + 10 dni`, `end_date = dziś + 9 dni`.
- **Oczekiwany rezultat:** Modal pozostaje otwarty i wyświetla komunikat o błędzie zakresu dat; aktywne wydarzenie nie ulega zmianie.

#### TC-06 — Dodanie punktu na interaktywnej mapie (Create)
- **Cel:** Weryfikacja utworzenia nowego punktu poprzez tryb dodawania na mapie Leaflet i formularz w oknie modalnym.
- **Typ / Technika:** Pozytywny / CRUD (Create).
- **Warunki wstępne:** Zalogowany koordynator w świeżym wydarzeniu testowym; otwarta zakładka `Mapa`.
- **Kroki:**
  1. Kliknij `Dodaj punkt` i zweryfikuj aktywację trybu dodawania.
  2. Kliknij obszar mapy `.leaflet-container`, aby otworzyć modal `Nowy punkt mapy`.
  3. Wypełnij nazwę, typ (`LOGISTICS`), współrzędne oraz opis i zapisz formularz.
- **Dane testowe:** Unikalna nazwa, `type=LOGISTICS`, `lat=53.781200`, `lng=20.482300`.
- **Oczekiwany rezultat:** Modal zamyka się, na mapie pojawia się 1 marker, a panel szczegółów wyświetla nazwę i opis nowego punktu.

#### TC-07 — Edycja istniejącego punktu na mapie (Update)
- **Cel:** Sprawdzenie poprawnej modyfikacji danych punktu z poziomu panelu szczegółów.
- **Typ / Technika:** Pozytywny / CRUD (Update).
- **Warunki wstępne:** Zalogowany koordynator; istnieje utworzony punkt na mapie.
- **Kroki:**
  1. W panelu szczegółów wybranego punktu kliknij `Edytuj`.
  2. Zmień nazwę oraz opis punktu i kliknij `Zapisz zmiany`.
- **Dane testowe:** Nowa unikalna nazwa `Punkt Po Edycji <ID>`, opis `Zaktualizowany opis punktu operacyjnego.`.
- **Oczekiwany rezultat:** Modal zamyka się, a panel szczegółów natychmiast wyświetla zaktualizowaną nazwę i opis.

#### TC-08 — Usunięcie punktu z obsługą natywnego okna `window.confirm` (Delete)
- **Cel:** Weryfikacja obu ścieżek potwierdzenia usunięcia punktu (anulowanie oraz akceptacja w natywnym dialogu przeglądarki).
- **Typ / Technika:** Pozytywny / CRUD (Delete) + obsługa alertów JS.
- **Warunki wstępne:** Zalogowany koordynator; istnieje punkt bez powiązań.
- **Kroki:**
  1. Kliknij `Usuń` w panelu szczegółów punktu.
  2. Odczytaj treść okna `window.confirm` i odrzuć je (`dismiss()`).
  3. Sprawdź, czy punkt nadal istnieje na mapie.
  4. Kliknij `Usuń` ponownie i zaakceptuj okno (`accept()`).
- **Dane testowe:** Punkt `Punkt Do Usuniecia <ID>` (`SECURITY`).
- **Oczekiwany rezultat:** Po anulowaniu punkt i marker pozostają bez zmian; po akceptacji punkt zostaje usunięty, liczba markerów spada do `0`, a panel pokazuje komunikat `Wybierz punkt`.

#### TC-09 — Analiza wartości brzegowych współrzędnych geograficznych
- **Cel:** Sprawdzenie akceptacji wartości na granicach przedziałów `[-90, 90]` i `[-180, 180]` oraz blokady wartości tuż poza zakresem.
- **Typ / Technika:** Pozytywny i negatywny / BVA + EP, sparametryzowany (7 przypadków).
- **Warunki wstępne:** Zalogowany koordynator na zakładce `Mapa` w nowym wydarzeniu.
- **Kroki:**
  1. Otwórz modal `Nowy punkt mapy` przez tryb dodawania.
  2. Wpisz nazwę oraz parę współrzędnych z zestawu `COORDINATE_BVA_CASES`.
  3. Kliknij `Dodaj punkt`.
- **Dane testowe:** Poprawne brzegi: `(-90, 0)`, `(90, 180)`, `(0, -180)`; niepoprawne poza zakresem: `(-90.01, 20.48)`, `(90.01, 20.48)`, `(53.78, -180.01)`, `(53.78, 180.01)`.
- **Oczekiwany rezultat:** Wartości na granicach zostają zapisane i widoczne w panelu punktu; wartości poza zakresem wywołują walidację formularza (pole oznaczone jako niepoprawne, modal pozostaje otwarty).

---

### F3: Magazyn — katalog zasobów, filtrowanie i transfery sprzętu

#### TC-10 — Dodanie zasobu, edycja i korekty dostępnego stanu przyciskami `-` / `+`
- **Cel:** Weryfikacja pełnego zarządzania pozycją katalogu sprzętu wraz z kontrolą górnej granicy stanu.
- **Typ / Technika:** Pozytywny / CRUD + BVA (`available == total`).
- **Warunki wstępne:** Zalogowany koordynator; wydarzenie posiada punkt typu `WAREHOUSE`; otwarta zakładka `Magazyn`.
- **Kroki:**
  1. Kliknij `Dodaj zasób`, utwórz zasób o stanie `10 / 10`.
  2. Sprawdź, że przycisk `+` jest zablokowany (`disabled`) przy `available == total`.
  3. Kliknij `-` (oczekiwane `9 / 10`), sprawdź aktywację `+`, a następnie kliknij `+` (powrót do `10 / 10`).
  4. Kliknij `Edytuj`, zmień nazwę i stan całkowity na `12` (dostępne `10`) i zapisz.
- **Dane testowe:** `Barierki Testowe <ID>` -> `Barierki Stalowe <ID>`, ilości `10/10` -> `9/10` -> `10/10` -> `10/12`.
- **Oczekiwany rezultat:** Wszystkie operacje aktualizują tabelę katalogu, a przycisk `+` respektuje górną granicę stanu całkowitego.

#### TC-11 — Odrzucenie zasobu z ilością dostępną większą od całkowitej
- **Cel:** Sprawdzenie walidacji niespójności ilości w formularzu zasobu.
- **Typ / Technika:** Negatywny / BVA, sparametryzowany (2 przypadki).
- **Warunki wstępne:** Zalogowany koordynator na zakładce `Magazyn`.
- **Kroki:**
  1. Otwórz modal `Nowy zasób`.
  2. Wpisz `total` oraz `available > total` z zestawu `EQUIPMENT_INVALID_STOCK_CASES`.
  3. Wyślij formularz.
- **Dane testowe:** `(total=10, available=11)` oraz `(total=0, available=1)`.
- **Oczekiwany rezultat:** Formularz nie zostaje zapisany; w modalu pojawia się komunikat `Dostępny stan musi mieścić się między 0 a stanem całkowitym.`.

#### TC-12 — Wyszukiwanie i filtrowanie katalogu sprzętu
- **Cel:** Weryfikacja działania filtrów kategorii, wyszukiwarki tekstowej oraz pustego stanu wyników.
- **Typ / Technika:** Pozytywny / EP (wyszukiwanie i filtrowanie).
- **Warunki wstępne:** W katalogu aktywnego wydarzenia dodano dwa zasoby różnych kategorii (`MEDICAL` i `WATER`).
- **Kroki:**
  1. Wybierz kategorię `Wyposażenie medyczne` (`MEDICAL`) i sprawdź widoczne wiersze.
  2. Zresetuj kategorię na `Wszystkie` i wpisz w wyszukiwarkę frazę `Woda Mineralna`.
  3. Wpisz nieistniejącą frazę `NIEISTNIEJACY_ZASOB_XYZ`.
- **Dane testowe:** Zasoby `Apteczka Medyczna <ID>`, `Woda Mineralna <ID>`, fraza negatywna `NIEISTNIEJACY_ZASOB_XYZ`.
- **Oczekiwany rezultat:** Każdy filtr ogranicza listę dokładnie do pasujących pozycji, a nieistniejąca fraza wyświetla komunikat `Brak zasobów`.

#### TC-13 — Transfer magazynowy między punktami (pozytywny oraz błędy EP/BVA)
- **Cel:** Weryfikacja walidacji punktu źródłowego/docelowego, kontroli przekroczenia stanu oraz poprawnego przeniesienia sprzętu.
- **Typ / Technika:** Pozytywny + Negatywny / EP + BVA.
- **Warunki wstępne:** Wydarzenie z punktem `WAREHOUSE`, drugim punktem `FOOD_POINT` oraz zasobem ze stanem `10 szt.` w magazynie.
- **Kroki:**
  1. W modalu `Transfer magazynowy` wybierz ten sam punkt jako źródło i cel (ilość `2`) -> wyślij.
  2. W kolejnej próbie wybierz dwa różne punkty i podaj ilość `11` (`available + 1`) -> wyślij.
  3. Wykonaj poprawny transfer `4` sztuk do punktu docelowego ze statusem `DEPLOYED`.
  4. Odczytaj końcowe stany obu punktów w tabeli magazynu.
- **Dane testowe:** Ilość początkowa `10`, błędna ilość `11`, poprawny transfer `4`.
- **Oczekiwany rezultat:** Dwie pierwsze próby kończą się komunikatami błędu w modalu; poprawny transfer wyświetla toast `Transfer sprzętu został zapisany`, zmniejsza stan magazynu do `6` i tworzy stan `4` w punkcie docelowym.

---

### F4: Harmonogram zmian i kontrola kolizji czasowych

#### TC-14 — Utworzenie zmiany obsadzonej oraz zmiany otwartej
- **Cel:** Sprawdzenie dodawania obu typów zmian w harmonogramie i wyświetlania właściwych statusów.
- **Typ / Technika:** Pozytywny / CRUD + EP.
- **Warunki wstępne:** Zalogowany koordynator; istnieje wydarzenie z punktem; otwarta zakładka `Harmonogram`.
- **Kroki:**
  1. Utwórz zmianę przypisaną do wolontariusza `Maja Zielińska` (08:00–11:00).
  2. Utwórz zmianę z opcją `Zmiana otwarta` (12:00–15:00).
  3. Zweryfikuj oba wiersze i ich etykiety statusu na liście harmonogramu.
- **Dane testowe:** Unikalny przyszły dzień; `Maja Zielińska` (08:00–11:00) oraz `Zmiana otwarta` (12:00–15:00).
- **Oczekiwany rezultat:** Po każdym zapisie wyświetla się toast `Zmiana została dodana`, a na liście widnieją wiersze z etykietami odpowiednio `Obsadzona` oraz `Otwarta`.

#### TC-15 — Odrzucenie niepoprawnego przedziału czasowego zmiany
- **Cel:** Weryfikacja odrzucenia zmiany o zerowej lub ujemnej długości trwania.
- **Typ / Technika:** Negatywny / BVA (`end == start` oraz `end < start`), sparametryzowany (2 przypadki).
- **Warunki wstępne:** Zalogowany koordynator na zakładce `Harmonogram`.
- **Kroki:**
  1. Otwórz modal `Nowa zmiana`.
  2. Wpisz dane zmiany i ustaw czasy z zestawu `INVALID_SHIFT_WINDOW_CASES`.
  3. Kliknij `Dodaj do grafiku`.
- **Dane testowe:** Przypadek 1: `00:00 – 00:00`; przypadek 2: `14:00 – 12:00`.
- **Oczekiwany rezultat:** Modal pozostaje otwarty i wyświetla komunikat o błędzie kolejności godzin.

#### TC-16 — Konflikt czasowy vs stykające się przedziały półotwarte zmian
- **Cel:** Sprawdzenie reguły domenowej przedziałów półotwartych `[start, end)`: blokada nakładania się dyżurów przy jednoczesnej akceptacji zmian stykających się dokładnie w jednej godzinie.
- **Typ / Technika:** Pozytywny + Negatywny / BVA.
- **Warunki wstępne:** Zalogowany koordynator na zakładce `Harmonogram` w unikalnym dniu testowym.
- **Kroki:**
  1. Utwórz zmianę bazową `09:00 – 12:00` dla wolontariusza `Tomasz Wójcik`.
  2. Spróbuj dodać zmianę kolidującą `11:00 – 13:00` dla tego samego wolontariusza.
  3. Po weryfikacji błędu zamknij modal i dodaj zmianę stykającą się `12:00 – 15:00` dla `Tomasza Wójcika`.
- **Dane testowe:** Wolontariusz `Tomasz Wójcik`; przedziały `09:00–12:00`, `11:00–13:00` (konflikt), `12:00–15:00` (styk).
- **Oczekiwany rezultat:** Zmiana `11:00–13:00` zostaje zablokowana komunikatem `Kolizja harmonogramu` i nie trafia na listę; zmiana `12:00–15:00` zostaje zapisana poprawnie.

---

### F5: Przepływ E2E Wolontariusz ↔ Koordynator (incydent → zadanie)

#### TC-17 — Zgłoszenie pilnego incydentu przez Wolontariusza i automatyczne utworzenie zadania
- **Cel:** Weryfikacja pełnego przepływu danych między rolą wolontariusza a panelem koordynatora oraz filtrów w widoku `Zadania`.
- **Typ / Technika:** Pozytywny / E2E.
- **Warunki wstępne:** Dostępne domyślne wydarzenie w Olsztynie z punktem `Punkt Start/Meta`.
- **Kroki:**
  1. Zaloguj się jako Wolontariusz (`Aleksandra Nowak`), otwórz zakładkę `Zgłoś`.
  2. Wybierz punkt `Punkt Start/Meta`, priorytet `Wysoki`, kategorię `EQUIPMENT_SHORTAGE`, wpisz unikalny tytuł i opis, a następnie wyślij zgłoszenie.
  3. Wyloguj się i zaloguj jako Koordynator (`Marek Kowalski`).
  4. W zakładce `Incydenty` sprawdź obecność zgłoszenia i jego etykiety (`Wysoki`, `Brak sprzętu`).
  5. W zakładce `Zadania` ustaw filtry: `Status = TODO`, `Priorytet = HIGH`, zaznacz `Tylko pilne` i zweryfikuj widoczność zadania.
- **Dane testowe:** Tytuł `Brak wody na starcie <ID>`, punkt `Punkt Start/Meta`, priorytet `Wysoki`.
- **Oczekiwany rezultat:** Zgłoszenie pojawia się na liście incydentów z właściwymi etykietami oraz automatycznie generuje pilne zadanie widoczne po zastosowaniu filtrów.

#### TC-18 — Podjęcie i ukończenie zadania przez Wolontariusza oraz weryfikacja u Koordynatora
- **Cel:** Sprawdzenie cyklu życia zadania operacyjnego (`TODO` → `IN_PROGRESS` → `DONE`) z perspektywy wolontariusza i koordynatora.
- **Typ / Technika:** Pozytywny / E2E (przejścia stanów).
- **Warunki wstępne:** Domyślne wydarzenie z punktem `Punkt Start/Meta`.
- **Kroki:**
  1. Zaloguj się jako Wolontariusz (`Piotr Wiśniewski`) i zgłoś krytyczny incydent w `Punkt Start/Meta`.
  2. Odśwież dane przyciskiem `Odśwież` (obejście defektu `BUG-01`), przejdź do zakładki `Zadania` i wybierz filtr `Do zrobienia`.
  3. Kliknij `Podejmij`, przełącz filtr na `W trakcie` i sprawdź widoczność zadania.
  4. Kliknij `Oznacz jako ukończone`, przełącz filtr na `Ukończone` i potwierdź obecność zadania.
  5. Wyloguj się, zaloguj jako Koordynator (`Marek Kowalski`), przejdź do `Zadania`, ustaw filtr `Ukończone` (`DONE`) i potwierdź status zadania.
- **Dane testowe:** Tytuł `Uszkodzona barierka <ID>`, priorytet `Krytyczny`, kategoria `SAFETY`.
- **Oczekiwany rezultat:** Zadanie przechodzi poprawnie przez kolejne statusy z komunikatami Toast i widnieje jako ukończone zarówno u wolontariusza, jak i u koordynatora.

---

## 3. Macierz pokrycia funkcjonalności testami

| Funkcjonalność | Moduł testowy | Przypadki testowe | Liczba wykonań (z parametryzacją) | Scenariusze pozytywne | Scenariusze negatywne | Techniki (EP / BVA) | Elementy dynamiczne |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **F1:** Logowanie demonstracyjne i RBAC | `tests/test_auth_and_roles.py` | `TC-01`, `TC-02`, `TC-03` | 6 | Tak (`TC-01`..`TC-03`) | Pośrednio (brak dostępu RBAC w `TC-03`) | EP (role) | Asynchroniczne ładowanie profili |
| **F2:** Wydarzenia i CRUD punktów mapy | `tests/test_events_and_map_crud.py` | `TC-04`..`TC-09` | 12 | Tak (`TC-04`, `TC-06`..`TC-09`) | Tak (`TC-05`, `TC-09`) | BVA + EP (daty, współrzędne) | Modale, mapa Leaflet, `window.confirm` |
| **F3:** Magazyn, katalog i transfery | `tests/test_warehouse_and_transfers.py` | `TC-10`..`TC-13` | 5 | Tak (`TC-10`, `TC-12`, `TC-13`) | Tak (`TC-11`, `TC-12`, `TC-13`) | BVA + EP (stany, transfery, filtry) | Modale, toasty, dynamiczne filtry |
| **F4:** Harmonogram zmian i kolizje | `tests/test_schedule_and_conflicts.py` | `TC-14`, `TC-15`, `TC-16` | 4 | Tak (`TC-14`, `TC-16`) | Tak (`TC-15`, `TC-16`) | BVA + EP (przedziały półotwarte) | Modale, toasty, `datetime-local` |
| **F5:** Przepływ E2E Incydent → Zadanie | `tests/test_incident_task_workflow.py` | `TC-17`, `TC-18` | 2 | Tak (`TC-17`, `TC-18`) | — | E2E (przejścia stanów) | Przełączanie sesji, toasty, filtry |
| **RAZEM** | **5 modułów** | **18 przypadków (`TC-01`..`TC-18`)** | **29 wykonań** | **15 przypadków** | **6 przypadków** | **EP + BVA + E2E** | **Modale, alert `confirm`, toasty, Leaflet** |
