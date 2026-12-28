# Dziennik decyzji projektowych

Praca inżynierska (AGH): „Projekt i implementacja potoku przetwarzania danych oraz systemu analitycznego do badania zachowań użytkowników w aplikacji interaktywnej”.

Format wpisu: **Decyzja**, **Uzasadnienie**, **Rozważane alternatywy**, **Źródła** (gdy decyzja opiera się na literaturze lub dokumentacji), **Status**.
Plik służy jako materiał do rozdziałów o architekturze i implementacji.
Jedyna wersja dziennika znajduje się w repozytorium systemu: `docs/decyzje.md`.

---

## D0. System dedykowany grze

- **Decyzja:** System analityczny jest projektowany konkretnie pod moją grę platformową (Godot): jej zdarzenia, poziomy, mechaniki i metryki (heatmapy śmierci, rage quit, lejek progresji).
- **Uzasadnienie:** Ogólne sformułowanie tematu („aplikacja interaktywna”) jest zabezpieczeniem na wypadek zmiany źródła danych, a nie wymaganiem ogólności systemu. Projektowanie uniwersalnego rozwiązania na zapas niepotrzebnie komplikowałoby MVP.
- **Uwaga:** Naturalny podział warstw (API → ETL → baza → dashboard) zostaje, bo to dobra praktyka i sens potoku danych, a nie zabieg pod ogólność.
- **Status:** przyjęte

## D1. Podział na repozytoria

- **Decyzja:** Gra i system analityczny są w osobnych repozytoriach.
  - Repo gry (istniejące, **publiczne**, portfolio) – integracja telemetrii na gałęzi `feature/telemetry`.
  - Repo systemu analitycznego (nowe, **prywatne** do obrony, potem publiczne) – API, ETL, baza, dashboard, Docker, testy.
- **Uzasadnienie:** Gra (klient, Godot/GDScript) i system analityczny (serwer, Python) to różne technologie, cykle życia i poziomy widoczności (gra publiczna jako portfolio, system prywatny do obrony). Rozdzielenie upraszcza repozytoria i zarządzanie dostępem.
- **Rozważane alternatywy:** prywatna kopia repo gry (odrzucona: utrzymywanie dwóch kopii dla kilku plików nie jest warte zachodu; GitHub nie pozwala na prywatną gałąź w publicznym repo); jedno monorepo (odrzucone: miesza kod gry z systemem).
- **Status:** przyjęte

## D2. Klient telemetrii w grze

- **Decyzja:** Telemetria jako jeden odizolowany moduł w Godot (autoload, np. `Telemetry.gd`) z prostym API, np. `Telemetry.track("player_died", {...})`, i flagą włącz/wyłącz.
- **Uzasadnienie:** Minimalna ingerencja w kod gry. Gra działa normalnie bez backendu (np. offline lub dla graczy spoza badania). Gałąź można scalić do `master` (gałąź główna repo gry) wcześniej, przy wyłączonej fladze.
- **Status:** przyjęte

## D3. Wersjonowanie buildu dla testerów

- **Decyzja:** Build udostępniony testerom jest otagowany (np. `v1.0-badanie`), a każde zdarzenie zawiera numer wersji gry.
- **Uzasadnienie:** Możliwość wskazania w pracy, na jakiej wersji zebrano dane, i rozróżnienia danych przy poprawkach w trakcie badania.
- **Status:** przyjęte

## D4. Bezpieczeństwo API (klient publiczny)

- **Decyzja:** Backend traktuje wszystkie dane wejściowe jako niezaufane: walidacja schematów (Pydantic/FastAPI) i ograniczanie liczby zapytań (rate limiting).
- **Uzasadnienie:** Kod gry jest publiczny, więc format i adres API są jawne. Klucz API w buildzie gry nie stanowi zabezpieczenia, bo można go wyciągnąć.
- **Status:** przyjęte (szczegóły implementacji do ustalenia)

## D5. Ochrona danych (RODO)

- **Decyzja:** Pseudonimizacja graczy przez losowy UUID generowany po stronie klienta, minimalizacja danych (bez zapisywania adresów IP i zbędnych informacji), klauzula informacyjna lub zgoda dla testerów.
- **Uzasadnienie:** UUID to pseudonimizacja, nie anonimizacja. Dane spseudonimizowane nadal mogą być danymi osobowymi w rozumieniu RODO. Do konsultacji z promotorem.
- **Status:** przyjęte (administrator danych, zgody i klauzula – D38)

## D6. Przetwarzanie wsadowe / near-real-time zamiast streamingu

- **Decyzja:** MVP bez systemów strumieniowych (Kafka itp.). Dashboard odświeżany cyklicznie (sekundy–minuty).
- **Uzasadnienie:** Zatwierdzony temat nie wymaga czasu rzeczywistego, a streaming znacząco komplikuje MVP. Do opisania jako kierunek rozwoju.
- **Status:** przyjęte (doprecyzowane przez D42: ETL uruchamiany ręcznie, wyniki aktualne na chwilę ostatniego przeliczenia)

## D7. Przechowywanie danych i tekstu pracy

- **Decyzja:** Dane od testerów są tylko w bazie, nigdy w repozytorium. Do repo trafiają wyłącznie syntetyczne dane testowe. Sekrety w `.env` (w `.gitignore`), w repo jest `.env.example`. Tekst pracy przechowywany prywatnie (lokalnie + Google Drive; ewentualnie prywatne repo lub Overleaf przy LaTeX-u), nie w repo systemu.
- **Status:** przyjęte

## D8. Korzystanie z narzędzi AI

- **Decyzja:** Promotor wyraził zgodę na korzystanie z narzędzi AI przy realizacji pracy, w tym przy tworzeniu kodu.
- **Uzasadnienie:** Zgodnie z Komunikatem 3/2026 (pkt 1–2) o zakresie korzystania z AI decyduje promotor. Bez jego zgody AI można używać wyłącznie do korekty językowej i wyszukiwania literatury.
- **Obowiązki wynikające z Komunikatu 3/2026:**
  - ujawnienie w podrozdziale „Wykorzystanie narzędzi sztucznej inteligencji” na końcu wstępu: nazwa i wersja narzędzia, okres korzystania, cel i zakres użycia, sposób sprawdzenia wyników (pkt 3),
  - do narzędzi AI nie trafiają dane osobowe, w tym prawdziwe dane od testerów (dane z UUID to nadal dane osobowe, por. D5); w pracy z AI używam wyłącznie danych syntetycznych (por. D7) (pkt 4),
  - do narzędzi AI nie trafiają materiały licencjonowane, których warunki udostępnienia na to nie pozwalają (np. e-booki z licencji biblioteki AGH); zamiast nich przekazuję własne notatki (pkt 4c),
  - kod, wyniki i wizualizacje wygenerowane lub istotnie przetworzone z pomocą AI oznaczam w podpisie lub opisie i muszę umieć objaśnić ich działanie (pkt 6, 9),
  - na egzaminie dyplomowym odpowiadam samodzielnie, bez AI; pytania mogą dotyczyć sposobu korzystania z AI (pkt 7).
- **Narzędzia:** Claude (Anthropic), m.in. model Claude Opus 5.5. Wersje modeli i okres korzystania uzupełniane na bieżąco.
- **Status:** przyjęte (zgoda ustna promotora)

## D9. Kolejność realizacji: szkielet przepływu (walking skeleton)

- **Decyzja:** Najpierw powstaje minimalny przepływ end-to-end (gra → API → baza → prosty wykres miejsc śmierci), a potem system jest rozbudowywany iteracyjnie. Model zdarzeń w szkielecie jest prowizoryczny; jego ostateczna wersja zostaje zamrożona przed buildem `v1.0-badanie` (D3). Research prowadzony na bieżąco, pod potrzeby kolejnego kroku.
- **Uzasadnienie:** Wczesna weryfikacja integracji (wysyłka HTTP z Godot, API, baza) i podjęcie decyzji technologicznych wtedy, gdy ich zmiana jest jeszcze tania. Koszt zmiany modelu zdarzeń rośnie dopiero po zebraniu danych od testerów, bo tych danych nie da się zebrać ponownie.
- **Rozważane alternatywy:** pełny projekt (model zdarzeń, schemat bazy) przed napisaniem kodu (odrzucone: problemy integracyjne wychodzą późno, a skrócony termin MVP nie zostawia na to czasu); pisanie kodu bez rozeznania w istniejących rozwiązaniach (odrzucone: ryzyko źle zaprojektowanego modelu danych).
- **Status:** przyjęte

## D10. Struktura repozytorium systemu

- **Decyzja:** Jeden pakiet Pythona `telemetry_pipeline/` (API, później ETL), obok niego `tests/` i `docs/`. Katalogi kolejnych komponentów dodawane dopiero wtedy, gdy są potrzebne.
- **Uzasadnienie:** API i ETL korzystają z tych samych modeli zdarzeń (Pydantic), więc jeden pakiet eliminuje duplikację kodu. Jeden zestaw testów i zależności. Ten sam obraz Dockera można uruchamiać w różnych rolach (API, zadanie ETL), więc struktura nie ogranicza skalowania poziomego.
- **Uwaga:** Struktura katalogów to organizacja kodu, a nie skalowalność w działaniu. Ta wynika z architektury (bezstanowe API, osobny proces ETL). Dashboard, jeśli nie powstanie w Pythonie, dostanie osobny katalog.
- **Rozważane alternatywy:** osobny katalog z własnymi zależnościami dla każdej usługi (`api/`, `etl/`, `dashboard/`) (odrzucone: wspólne modele zdarzeń trzeba by kopiować albo wydzielać do osobnego pakietu, co przy MVP i jednym autorze jest zbędną komplikacją).
- **Status:** przyjęte

## D11. Zarządzanie zależnościami Pythona

- **Decyzja:** `requirements.txt` (działanie API, trafia do obrazu Dockera) i `requirements-dev.txt` (narzędzia testowe) + środowisko wirtualne (venv). Bezpośrednie zależności przypięte do dokładnych wersji (`==`).
- **Uzasadnienie:** Najprostsze rozwiązanie, bez dodatkowych narzędzi, standard w obrazach Dockera. Dokładne wersje dają te same pakiety na obu komputerach, w Dockerze i podczas badania; pakiety w wersjach 0.x potrafią wprowadzać niezgodne zmiany nawet w wydaniach poprawkowych.
- **Rozważane alternatywy:** `pyproject.toml` (nowocześniejszy standard, zależności i konfiguracja narzędzi w jednym pliku) – odłożone; migracja jest możliwa później bez większych zmian. Zakresy wersji `>=` lub `~=` (odrzucone: instalacje w różnym czasie dają różne wersje).
- **Źródła:** informacje o wydaniach FastAPI (https://fastapi.tiangolo.com/release-notes/).
- **Status:** przyjęte (do ponownej oceny przy rozroście projektu)

## D12. Konwencja commitów

- **Decyzja:** Conventional Commits: przedrostek typu zmiany (`feat`, `fix`, `docs`, `test`, `chore`, `refactor`) i krótki opis po angielsku.
- **Uzasadnienie:** Czytelna historia zmian (wymaganie promotora: sensowne commity) i łatwe odnalezienie zmian danego typu.
- **Rozważane alternatywy:** opisy commitów bez konwencji (odrzucone: mniej czytelna i niespójna historia).
- **Status:** przyjęte

## D13. Framework API: FastAPI + uvicorn

- **Decyzja:** API zbierające zdarzenia powstaje w FastAPI i jest uruchamiane serwerem ASGI `uvicorn`.
- **Uzasadnienie:** Wbudowana walidacja danych wejściowych na podstawie modeli Pydantic (D4). Te same modele zostaną użyte w ETL (D10). Automatyczna, interaktywna dokumentacja API (Swagger UI pod `/docs`) pozwala testować endpointy, zanim powstanie klient w grze. Wydajność nie była kryterium: przy kilkunastu testerach obciążenie jest znikome dla każdej z rozważanych opcji.
- **Wady przyjętego rozwiązania:** Młodszy od Flaska (pierwsze wydanie w 2018 r.), mniejszy ekosystem. Wymaga osobnego serwera ASGI.
- **Rozważane alternatywy:** Flask (odrzucony: walidacja i dokumentacja API wymagają rozszerzeń, np. Flask-Pydantic lub APIFlask; w modelu WSGI każde żądanie zajmuje jednego workera, także przy widokach asynchronicznych); Django REST Framework (odrzucony: pełny framework z ORM i panelem administracyjnym, nadmiarowy dla kilku endpointów).
- **Źródła:** dokumentacja FastAPI (https://fastapi.tiangolo.com/features/), dokumentacja Flask (https://flask.palletsprojects.com/async-await).
- **Status:** przyjęte

## D14. Framework testów: pytest

- **Decyzja:** Testy jednostkowe pisane w pytest.
- **Uzasadnienie:** Testy jako zwykłe funkcje i zwykły `assert` z czytelnym opisem błędu. Fixtures do przygotowania kontekstu testów. Parametryzacja zamiast powielania testów dla wielu zestawów danych (przydatne przy testowaniu walidacji zdarzeń). pytest uruchamia też testy napisane w unittest.
- **Uwaga:** `TestClient` z FastAPI wymaga biblioteki `httpx2`; zwykłe `httpx` jest w Starlette 1.x przestarzałe.
- **Rozważane alternatywy:** unittest (biblioteka standardowa, bez instalacji; odrzucony: testy muszą być klasami, a asercje są rozwlekłe, np. `self.assertEqual(x, y)`).
- **Źródła:** dokumentacja pytest (https://docs.pytest.org/), dokumentacja Starlette – Test Client (https://starlette.dev/testclient/).
- **Status:** przyjęte

## D15. Instrukcja dla testerów: bez minimalnego czasu gry

- **Decyzja:** Testerzy nie dostają prośby o minimalny czas gry (np. „zagraj co najmniej 5 minut”). Instrukcja w stylu „graj, ile chcesz”.
- **Uzasadnienie:** Narzucony czas zakłóciłby analizę rezygnacji: wyjście po wymaganym czasie wyglądałoby w danych jak naturalna rezygnacja.
- **Rozważane alternatywy:** minimalny czas gry (odrzucone: zniekształca punkty rezygnacji i musiałby zostać opisany jako ograniczenie badania).
- **Status:** przyjęte

## D16. Wersja Pythona: 3.14

- **Decyzja:** Python 3.14 na obu komputerach i w obrazie Dockera.
- **Uzasadnienie:** 3.10 nie ma już wsparcia, a FastAPI wymaga co najmniej 3.11. Wersja 3.14 dostaje poprawki błędów i ma wsparcie do 2030 r. Najnowsza 3.15 (październik 2026) niesie ryzyko braku gotowych paczek dla przyszłych zależności.
- **Źródła:** status wersji Pythona (https://devguide.python.org/versions/).
- **Status:** przyjęte

## D17. Endpoint `/health` sprawdza tylko, czy API działa

- **Decyzja:** `GET /health` zwraca `{"status": "ok"}` bez sprawdzania bazy. Posłuży do `healthcheck` w docker compose.
- **Uzasadnienie:** Sprawdzenie żywotności (liveness) ma wykryć zawieszony proces. Gdyby obejmowało bazę, jej awaria restartowałaby API, co niczego nie naprawia. Sprawdzenie gotowości (readiness) z bazą do rozważenia w kroku 3.
- **Źródła:** dokumentacja Kubernetes o sondach (https://kubernetes.io/docs/concepts/workloads/pods/probes/).
- **Status:** przyjęte

## D18. Model zdarzeń: wspólna koperta i osobny model dla każdego typu

- **Decyzja:** Każde zdarzenie ma wspólną kopertę: `event_id` (UUID, do odrzucania duplikatów), `event_type`, `player_id` (UUID, D5), `session_id` (UUID), `occurred_at` (czas klienta ze strefą czasową), `game_version` (D3), `schema_version`. Czas odbioru (`received_at`) dopisuje serwer. Pola zależne od typu (np. `x`, `y` w `player_died`) opisuje osobny model Pydantic, a API wybiera model po `event_type` (unia z dyskryminatorem). Nieznane pola są odrzucane. W szkielecie jest jedno zdarzenie: `player_died`.
- **Uzasadnienie:** Pola koperty są potrzebne w prawie każdej analizie (sesje, deduplikacja, rozróżnienie buildów), więc to nie projektowanie na zapas; podobny zestaw wspólnych pól mają GameAnalytics, Segment i Snowplow. Osobny model dla każdego typu daje ścisłą walidację treści (D4) i automatyczny opis zdarzeń w `/docs`. Dyskryminator daje jeden czytelny błąd zamiast błędów ze wszystkich modeli. Czas klienta jest uzupełniany czasem serwera, bo zegar gracza może być przestawiony. Koperta wprowadzona od razu, bo szkielet ma wyłapać problemy integracyjne (D9), a te dotyczą głównie jej pól (generowanie UUID w Godot, format czasu ze strefą).
- **Uwaga:** Pozycje `x`, `y` w pikselach, lokalnie względem węzła `Game`, oś Y w dół. To te same liczby co w edytorze i w `gra.md`, niezależne od położenia węzła `Game` w scenie (współrzędne globalne odrzucone: przesunięte o (4652, −126) i zależne od tego położenia). Wiarygodność pozycji (granice poziomu) sprawdza ETL, a nie API.
- **Rozważane alternatywy:** koperta + dowolny słownik `properties` (odrzucone: treść zdarzenia nie byłaby sprawdzana, sprzeczne z D4); rejestr schematów JSON z wersjonowaniem jak w Snowplow/Iglu (odrzucone: dodatkowa usługa, a jej zalety – dodawanie typów bez wdrażania kodu i wiele wersji naraz – niewykorzystane przy jednej grze, jednym autorze i modelu zamrożonym przed badaniem, por. D0); minimalna koperta rozszerzana później (odrzucone: każde nowe pole to zmiany w API, kliencie, bazie i testach).
- **Źródła:** GameAnalytics – typy zdarzeń i wspólne pola (https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/api/event-types/); Segment Spec – wspólne pola (https://www.twilio.com/docs/segment/connections/spec/common); Snowplow – schematy i Iglu (https://docs.snowplow.io/docs/fundamentals/schemas/); dokumentacja Pydantic – unie z dyskryminatorem (https://docs.pydantic.dev/latest/concepts/unions/).
- **Status:** przyjęte (ostateczny model zdarzeń i pole `seq` – D32)

## D19. Nazwy zdarzeń: obiekt + czynność w czasie przeszłym, snake_case

- **Decyzja:** Nazwy zdarzeń w formacie `obiekt_czynność` w czasie przeszłym, np. `player_died`, `checkpoint_reached`, `coin_picked`.
- **Uzasadnienie:** Zdarzenia jednego obiektu sortują się obok siebie (np. `coin_lost`, `coin_picked`, `coin_secured`). Czas przeszły, bo zdarzenie opisuje fakt, który już zaszedł. snake_case to naturalny zapis w GDScript, Pythonie i SQL.
- **Rozważane alternatywy:** czas teraźniejszy, kolejność czynność + obiekt, rzeczowniki (`player_death`), camelCase (jak w Unity Analytics), kropki (`player.died`) – poprawne, ale bez przewagi; hierarchia z dwukropkami jak w GameAnalytics (`death:spikes:CP3`) (odrzucone: dane w nazwie zamiast w sprawdzanych polach).
- **Źródła:** Segment – dobre praktyki planu śledzenia (https://www.twilio.com/docs/segment/protocols/tracking-plan/best-practices); Avo – konwencje nazewnictwa (https://avo.app/docs/data-design/naming-conventions); GameAnalytics – zdarzenia typu design (https://docs.gameanalytics.com/event-types/design-events/).
- **Status:** przyjęte

## D20. Wysyłanie zdarzeń: jedno zdarzenie na żądanie

- **Decyzja:** Gra wysyła każde zdarzenie od razu, osobnym żądaniem `POST /events`. API odpowiada `202 Accepted` (przyjęte do przetworzenia) albo `422` z listą błędów walidacji.
- **Uzasadnienie:** Najprostsze po obu stronach i bez problemu częściowo błędnej paczki. Przy nagłym zamknięciu gry ginie najwyżej zdarzenie w drodze, a ostatnie zdarzenia przed wyjściem są kluczowe dla analizy rage quit. Obciążenie (ok. 5–10 żądań na minutę na gracza) jest znikome.
- **Uwaga:** Węzeł `HTTPRequest` w Godot obsługuje jedno żądanie naraz, więc klient i tak potrzebuje małej kolejki. Endpoint na paczki można później dodać obok obecnego bez jego zmiany.
- **Rozważane alternatywy:** wysyłanie paczkami co kilka–kilkadziesiąt sekund, jak w SDK Unity (co 60 s) i GameAnalytics (co 8 s) (odrzucone na razie: przy nagłym wyjściu ginie cała niewysłana paczka; zalety – mniej żądań, oszczędność baterii i transferu – liczą się przy milionach graczy na urządzeniach mobilnych).
- **Źródła:** Unity Analytics – zachowanie SDK (https://docs.unity.com/en-us/analytics/sdks-and-apis/sdk-behaviour); GameAnalytics – funkcje SDK (https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/game-engine-sdks/construct/sdk-features); dokumentacja Godot – HTTPRequest (https://docs.godotengine.org/en/stable/classes/class_httprequest.html).
- **Status:** przyjęte (potwierdzone przy pisaniu `Telemetry.gd`: klient wysyła zdarzenia pojedynczo z kolejki, D31)

## D21. Baza danych: PostgreSQL

- **Decyzja:** Zdarzenia i wyniki ETL są przechowywane w PostgreSQL, uruchamianym w Dockerze (lokalnie i na serwerze).
- **Uzasadnienie:** Z bazy korzysta jednocześnie kilka procesów (API, ETL, dashboard), każdy w osobnym kontenerze (D10), więc baza musi być dostępna przez sieć. Pełny SQL z funkcjami okna przyda się do sesji i lejka, typ `JSONB` do przechowywania surowych zdarzeń, a rozszerzenia (np. PostGIS do analizy przestrzennej) można dodać bez zmiany bazy. Obsługuje zapis pojedynczych zdarzeń (D20). Skala badania (rząd dziesiątek tysięcy zdarzeń) nie była kryterium.
- **Wady przyjętego rozwiązania:** Osobny serwer do uruchomienia i utrzymania, więcej konfiguracji niż przy SQLite. Baza wierszowa, więc przy bardzo dużych ilościach danych analizy są wolniejsze niż w bazach kolumnowych.
- **Rozważane alternatywy:** SQLite (odrzucone: baza w pliku, jeden zapisujący proces naraz, nieprzeznaczona do dostępu przez sieć z wielu kontenerów); MongoDB (odrzucone: elastyczny schemat niepotrzebny przy walidacji Pydantic (D18), lejek i sesje prostsze w SQL); ClickHouse (odrzucone: zalety ujawniają się przy ogromnych ilościach danych, a zalecany zapis paczkami kłóci się z D20); DuckDB (odrzucone jako baza dla API: plik i jeden proces zapisujący; możliwe użycie w analizach lub dashboardzie).
- **Źródła:** SQLite – Appropriate Uses For SQLite (https://www.sqlite.org/whentouse.html); SQLite – SQLite over a network (https://sqlite.org/useovernet.html); ClickHouse – wybór strategii zapisu (https://clickhouse.com/docs/best-practices/selecting-an-insert-strategy); Kleppmann M., Riccomini C.: Designing Data-Intensive Applications, wyd. 2 – rozdział o przechowywaniu danych, OLTP a OLAP (numer rozdziału do sprawdzenia).
- **Status:** przyjęte (wersja i sposób uruchomienia: D22)

## D22. Uruchomienie PostgreSQL: wersja 18.7, oficjalny obraz Dockera, nazwany wolumen

- **Decyzja:** PostgreSQL 18.7 z oficjalnego obrazu `postgres:18.7-trixie`, uruchamiany przez Docker Compose (`compose.yaml`). Dane w nazwanym wolumenie `pgdata`, zamontowanym w `/var/lib/postgresql`. Użytkownik, hasło i nazwa bazy w `.env` (D7); gdy którejś zmiennej brakuje, `docker compose` kończy się błędem. Healthcheck `pg_isready` zgłasza gotowość, gdy baza przyjmuje połączenia.
- **Uzasadnienie:** Wersja 18 ma ponad rok poprawek, a wszystko, czego potrzebuje system (JSONB, funkcje okna, `INSERT ... ON CONFLICT` do odrzucania duplikatów po `event_id`), jest w niej dostępne. PostgreSQL 19.0 wyszedł 19.11.2026, a pierwsze wydanie poprawkowe zaplanowano na 11.02.2027, czyli prawdopodobnie po zakończeniu badania; nowości 19 dotyczą głównie administracji dużymi bazami. Obie wersje mają 5 lat wsparcia. Zmiana wersji głównej wymaga migracji danych, a zmiana wersji poprawkowej tylko zmiany tagu obrazu, więc wersję główną wybieram raz, przed badaniem (ta sama zasada co w D16). Dokładny tag (wersja PostgreSQL i system bazowy Debian 13) daje tę samą bazę na obu komputerach i na serwerze (jak w D11) i chroni przed cichą zmianą biblioteki glibc, od której zależy kolejność sortowania tekstu w indeksach. Nazwany wolumen trzyma dane poza repozytorium (D7) i na Windowsie działa szybciej oraz bez problemów z uprawnieniami niż katalog z dysku Windows.
- **Uwaga:** Od wersji 18 obraz trzyma dane w katalogu zależnym od wersji głównej (`/var/lib/postgresql/18/docker`), dlatego wolumen jest montowany w `/var/lib/postgresql`, a nie w `/var/lib/postgresql/data` jak w starszych instrukcjach. Zmienne `POSTGRES_*` działają tylko przy pierwszym starcie z pustym wolumenem. Poprawki bezpieczeństwa wymagają ręcznej zmiany tagu – przed `v1.0-badanie` podbić do najnowszej 18.x.
- **Rozważane alternatywy:** PostgreSQL 19.0 (odrzucone: wydanie bez poprawek, nowości niepotrzebne; zaleta: rok dłuższe wsparcie); tag `postgres:18` (odrzucone: różne wersje 18.x na różnych maszynach); tag `latest` (odrzucone: po wydaniu nowej wersji głównej przechodzi na nią bez ostrzeżenia, a nowa wersja nie widzi danych poprzedniej); wariant `alpine` (odrzucone: inna biblioteka C (musl), inne zachowanie locale i sortowania tekstu; mniejszy obraz bez znaczenia); katalog projektu podmontowany jako miejsce danych (odrzucone: dane w katalogu repo, wolniejszy dostęp i problemy z uprawnieniami na Windowsie).
- **Źródła:** PostgreSQL – polityka wersji (https://www.postgresql.org/support/versioning/); PostgreSQL – harmonogram wydań (https://www.postgresql.org/developer/roadmap/); ogłoszenie PostgreSQL 19 (https://www.postgresql.org/about/news/postgresql-19-released-3449/); Docker Hub – oficjalny obraz postgres, sekcja PGDATA (https://hub.docker.com/_/postgres); Docker – interpolacja zmiennych w Compose (https://docs.docker.com/reference/compose-file/interpolation/).
- **Status:** przyjęte

## D23. Dostęp sieciowy do bazy i jej zabezpieczenia

- **Decyzja:** Port bazy publikowany wyłącznie na adresie `127.0.0.1` (`127.0.0.1:5432:5432`), więc łączyć się mogą tylko programy na tym samym komputerze (lokalnie: API i testy uruchamiane z venv). Logowanie przez sieć hasłem, metodą `scram-sha-256` (domyślna w obrazie); nigdy `POSTGRES_HOST_AUTH_METHOD=trust`. Hasło losowe (`secrets.token_urlsafe(32)`), przechowywane tylko w `.env`. Zasady na serwerze: port bazy zawsze z `127.0.0.1`; w zaporze chmury (security groups) otwarte tylko porty 22 (SSH) i 443 (HTTPS dla API), nigdy 5432; SSH wyłącznie z kluczem; Docker Engine co najmniej 28.3.3; hasło inne niż lokalne.
- **Uzasadnienie:** Baza będzie zawierać spseudonimizowane dane testerów, które nadal są danymi osobowymi (D5), a RODO (art. 32) wymaga środków bezpieczeństwa dopasowanych do ryzyka. Bazy PostgreSQL wystawione do internetu ze słabymi hasłami są masowo przejmowane przez boty (np. kampania z ponad 1500 ofiarami, w której atakujący uruchamiali na serwerach koparki kryptowalut). Na Linuksie porty publikowane przez Dockera omijają zaporę `ufw`, dlatego dostęp musi ograniczać samo przypisanie portu w `compose.yaml`, a zapora chmury jest dodatkową warstwą poza maszyną wirtualną. Wersje Dockera starsze niż 28.0.0 pozwalały hostom z tej samej sieci lokalnej łączyć się z portami opublikowanymi na `127.0.0.1`, a błąd CVE-2025-54388 (poprawiony w 28.3.3) otwierał je po przeładowaniu zapory firewalld.
- **Uwaga:** Obraz wpuszcza bez hasła połączenia z wnętrza kontenera (gniazdo i `127.0.0.1` kontenera, reguły `trust` w `pg_hba.conf`); połączenia z gospodarza i z innych kontenerów wymagają hasła. Dostęp do Dockera na danej maszynie oznacza więc pełny dostęp do bazy. Użytkownik tworzony z `POSTGRES_USER` jest superużytkownikiem, a superużytkownik może uruchamiać programy systemowe (`COPY ... FROM PROGRAM`), dlatego API przed badaniem dostanie osobną rolę z minimalnymi uprawnieniami.
- **Rozważane alternatywy:** brak publikowanego portu (najbezpieczniejsze, odrzucone lokalnie: API i testy uruchamiane z venv nie miałyby dostępu do bazy; do rozważenia na serwerze); publikacja na wszystkich interfejsach, `5432:5432` (odrzucone: baza dostępna z sieci lokalnej, a na serwerze z internetu).
- **Źródła:** Docker – publikowanie portów (https://docs.docker.com/engine/network/port-publishing/); Docker – filtrowanie pakietów i zapory (https://docs.docker.com/engine/network/packet-filtering-firewalls/); CVE-2025-54388 (https://nvd.nist.gov/vuln/detail/CVE-2025-54388); Docker Hub – oficjalny obraz postgres, `POSTGRES_HOST_AUTH_METHOD` (https://hub.docker.com/_/postgres); Wiz – kampania przeciwko publicznie dostępnym bazom PostgreSQL (https://www.wiz.io/blog/postgresql-cryptomining); Rozporządzenie (UE) 2016/679 (RODO), art. 32.
- **Status:** przyjęte (szczegóły serwera przed `v1.0-badanie`)

## D24. Dostęp do bazy z Pythona: psycopg 3 i SQL w SQLAlchemy Core, bez ORM

- **Decyzja:** API (a później ETL) łączy się z PostgreSQL sterownikiem psycopg 3 przez SQLAlchemy Core: SQLAlchemy zarządza pulą połączeń i transakcjami, a zapytania są pisane w SQL (`text()`) z parametrami (`:nazwa`). Bez ORM (bez klas tabel i `Session`). Ustawienia połączenia czyta `pydantic-settings` z tych samych zmiennych `POSTGRES_*` co docker compose, więc hasło jest w jednym miejscu (`.env`), a typ `SecretStr` ukrywa je przy wypisywaniu i w logach. Endpoint `GET /ready` sprawdza połączenie z bazą (`SELECT 1`) i zwraca 503, gdy baza jest niedostępna (D17).
- **Uzasadnienie:** API tylko dopisuje zdarzenia, a ETL i dashboard to zapytania analityczne (agregacje, funkcje okna, D21), naturalnie pisane w SQL. Zalety ORM (relacje między obiektami, śledzenie zmian obiektów) nie są tu potrzebne, a klasy tabel byłyby drugim opisem danych obok modeli Pydantic (D18). SQL widoczny w kodzie łatwo pokazać i ocenić w pracy. Parametry zapytań przekazywane osobno od treści SQL chronią przed SQL injection (D4). SQLAlchemy zamiast samego sterownika, bo daje gotową pulę połączeń, jest wymagany przez Alembic (D25), a pandas oficjalnie obsługuje połączenia SQLAlchemy (przy innych sterownikach zgłasza ostrzeżenie). psycopg 3 to standardowy sterownik PostgreSQL dla Pythona; obsługuje Pythona 3.14 oraz tryb synchroniczny i asynchroniczny.
- **Uwaga:** Domyślny host to `127.0.0.1`, a nie `localhost`: na Windowsie `localhost` jest najpierw próbowany jako IPv6 (`::1`), gdzie baza nie nasłuchuje (D23), co wydłużało każde nowe połączenie o ok. 2 s. Nawiązanie połączenia ma limit 5 s (`connect_timeout`), więc przy niedostępnej bazie żądania nie wiszą. SQLAlchemy z dojrzałej linii 2.0 (linia 2.1 wydana we wrześniu 2026; zasada jak w D16). Pula połączeń powstaje przy pierwszym użyciu, więc testy niekorzystające z bazy nie wymagają jej konfiguracji.
- **Rozważane alternatywy:** ORM – SQLAlchemy ORM lub SQLModel z tutoriala FastAPI (odrzucone: jw.); SQL bezpośrednio przez psycopg (odrzucone: pulę połączeń, migracje i współpracę z pandas trzeba by rozwiązywać osobno); asyncpg (odrzucone: tylko tryb asynchroniczny, a wydajność nie jest kryterium, D13); psycopg2 (odrzucone: poprzednia generacja sterownika).
- **Źródła:** psycopg – wydanie 3.3 (https://www.psycopg.org/articles/2025/12/01/psycopg-33-released); FastAPI – SQL (Relational) Databases (https://fastapi.tiangolo.com/tutorial/sql-databases/); pandas – read_sql (https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html); SQLAlchemy – Working with Engines and Connections (https://docs.sqlalchemy.org/en/20/core/connections.html); dokumentacja pydantic-settings (https://docs.pydantic.dev/latest/concepts/pydantic_settings/); OWASP – SQL Injection Prevention Cheat Sheet (https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html); psycopg – wiązanie parametrów po stronie serwera (https://www.psycopg.org/psycopg3/docs/basic/from_pg2.html).
- **Status:** przyjęte

## D25. Migracje schematu bazy: Alembic, migracje pisane w SQL

- **Decyzja:** Każda zmiana schematu bazy to plik migracji Alembic w `migrations/versions/` z funkcjami `upgrade()` i `downgrade()` zawierającymi SQL (`op.execute`). Bez automatycznego generowania migracji (brak modeli ORM, D24). Adres bazy w `migrations/env.py` pochodzi z tych samych ustawień co API (`.env`), więc `alembic.ini` (w repo) nie zawiera hasła. Nazwy plików migracji zaczynają się od daty.
- **Uzasadnienie:** Schemat będzie się zmieniał (ostateczny model zdarzeń przed `v1.0-badanie`, D9; tabele ETL), a na serwerze będą wtedy dane testerów, których nie można stracić ani zebrać ponownie. Alembic zapisuje w każdej bazie (tabela `alembic_version`), do której migracji doszła, i wykonuje tylko brakujące, więc laptop, baza testowa i serwer dochodzą do tego samego schematu. W PostgreSQL migracje wykonują się w transakcji, więc nieudana migracja nie zostawia bazy w połowie zmienionej. Historia zmian schematu jest w repozytorium, a testy mogą budować bazę z tych samych migracji co serwer.
- **Rozważane alternatywy:** własne pliki `.sql` i skrypt do ich uruchamiania (odrzucone: własny kod do utrzymania i testowania, odtwarzający gotowe narzędzie); `CREATE TABLE IF NOT EXISTS` przy starcie API (odrzucone: nie obsługuje zmian istniejących tabel z danymi); automatyczne generowanie migracji z modeli (odrzucone razem z ORM, D24).
- **Źródła:** dokumentacja Alembic – tutorial (https://alembic.sqlalchemy.org/en/latest/tutorial.html).
- **Status:** przyjęte

## D26. Endpointy korzystające z bazy jako zwykłe funkcje (`def`)

- **Decyzja:** Endpointy, które korzystają z bazy, są deklarowane jako `def`, a nie `async def`, a sterownik działa w trybie synchronicznym. Tak działają `GET /ready` i `POST /events` (zmieniony z `async def` na `def` w kroku 3e, razem z zapisem do bazy, D28). Endpointy, które na nic nie czekają (`/health`), mogą zostać `async def`.
- **Uzasadnienie:** FastAPI uruchamia funkcje `def` w puli wątków (domyślnie 40), więc oczekiwanie na bazę nie blokuje innych żądań. Przy ok. 5–10 żądaniach na minutę na gracza (D20) nawet kilkudziesięciu jednoczesnych graczy to kilka żądań na sekundę, czyli znikome obciążenie. Kod i testy są prostsze. Wywołanie synchronicznego sterownika wewnątrz `async def` zablokowałoby cały serwer; przy `def` tego błędu nie da się popełnić przypadkiem.
- **Rozważane alternatywy:** endpointy `async def` z asynchronicznym sterownikiem (odrzucone: zalety ujawniają się przy tysiącach jednoczesnych połączeń, a kosztem jest bardziej złożony kod i testy; przejście jest możliwe później bez zmiany bibliotek, bo psycopg 3 i SQLAlchemy obsługują tryb asynchroniczny).
- **Źródła:** FastAPI – Concurrency and async / await (https://fastapi.tiangolo.com/async/); Starlette – Thread Pool (https://www.starlette.dev/threadpool).
- **Status:** przyjęte

## D27. Tabela surowych zdarzeń `raw_events`: koperta w kolumnach, pola zależne od typu w `JSONB`

- **Decyzja:** Każde zdarzenie przyjęte przez API to jeden wiersz tabeli `raw_events` (schemat `public`), tworzonej pierwszą migracją (D25). Pola koperty (D18) są kolumnami: `event_id` (`uuid`, klucz główny), `event_type` (`text`), `schema_version` (`integer`), `player_id` i `session_id` (`uuid`), `occurred_at` (`timestamptz`, czas gracza), `received_at` (`timestamptz`, ustawiany przez bazę: `DEFAULT now()`), `game_version` (`text`). Pola zależne od typu zdarzenia (np. `x`, `y` w `player_died`) są w kolumnie `payload` (`jsonb`); zdarzenie bez własnych pól ma `payload` równe `{}`. Wszystkie kolumny są `NOT NULL`. Gra nadal wysyła płaski JSON, a na kopertę i `payload` dzieli zdarzenie API przy zapisie. Tabela jest warstwą surową: API tylko dopisuje, ETL tylko czyta, zapisane wiersze się nie zmieniają (wyjątek: usunięcie danych gracza na jego żądanie). W bazie są tylko reguły niezależne od modelu zdarzeń (typy kolumn, `NOT NULL`, unikalność `event_id`); reguły treści (lista typów, wersje, długości, pola `payload`) sprawdza wyłącznie Pydantic. Jedynym indeksem jest klucz główny.
- **Uzasadnienie:** Danych od testerów nie da się zebrać ponownie (D9), więc są przechowywane w niezmienionej postaci, a czyszczenie (np. granice poziomu, D18) i przeliczenia robi ETL do osobnych tabel; błąd w ETL naprawia się poprawką kodu i ponownym przeliczeniem. Pola koperty są kolumnami, bo po nich filtruje się i łączy dane (gracz, sesja, czas, typ, wersja); kolumna `player_id` pozwala też usunąć dane jednego testera jednym poleceniem `DELETE` (RODO, art. 17, D5). Pola zależne od typu są w `JSONB`, bo model zdarzeń zmieni się przed `v1.0-badanie` (D9): nowy typ zdarzenia to zmiana w `events.py` bez migracji, a wszystkie zdarzenia sesji są w jednej tabeli, więc analiza sesji i rage quit to jedno zapytanie. Treść `payload` sprawdza Pydantic przed zapisem (D4, D18), więc każdy typ ma stały kształt dokumentu; dokumentacja PostgreSQL dopuszcza łączenie modelu relacyjnego z JSON i zaleca właśnie przewidywalną strukturę dokumentów. Reguły treści są tylko w Pydantic, bo powtórzone w bazie wymagałyby migracji przy każdej zmianie modelu, a rozjazd w trakcie badania oznaczałby odrzucanie poprawnych zdarzeń i utratę danych testerów. Unikalność `event_id` sprawdza baza, bo Pydantic widzi jedno zdarzenie naraz. Do tabeli pisze tylko API (przed badaniem z osobną rolą o minimalnych uprawnieniach, D23). Typy: `uuid` (16 bajtów, format sprawdzany przez bazę), `timestamptz` (moment w czasie; zwykły `timestamp` do wartości UTC jest odradzany), `text` zamiast `varchar(n)` (ta sama wydajność, limit długości jest w Pydantic), `jsonb` zamiast `json` (zalecany, szybszy w przetwarzaniu). `received_at` ustawia baza, więc kod zapisu nie może go pominąć, a klient nie może go podać. Dodatkowe indeksy nie są potrzebne: przy kilkudziesięciu tysiącach wierszy przejrzenie całej tabeli trwa milisekundy, każdy indeks obciąża zapis, a zapytania ETL i dashboardu jeszcze nie istnieją. Indeks jest wyliczany z danych, więc można go dodać migracją później, po pomiarze (`EXPLAIN ANALYZE`).
- **Wady przyjętego rozwiązania:** Baza nie sprawdza zawartości `payload` ani reguł treści, więc poprawność danych zależy od API. Odczyt pól z `payload` wymaga rzutowania, np. `(payload->>'x')::double precision`.
- **Uwaga:** `timestamptz` przechowuje moment w czasie bez oryginalnej strefy czasowej; gra i tak wysyła czas w UTC, a nieprzechowywanie strefy gracza (zdradza przybliżone położenie) jest zgodne z minimalizacją danych (D5). `event_id` pochodzi od niezaufanego klienta (D4): podanie cudzego identyfikatora niczego nie nadpisze, a odgadnięcie cudzego UUID v4 jest niewykonalne. Ryzykiem jest błąd generatora UUID w grze (różne zdarzenia z tym samym identyfikatorem byłyby po cichu odrzucane), dlatego duplikaty będą logowane (krok 3e), a gra użyje kryptograficznego źródła losowości. `downgrade()` migracji usuwa tabelę razem z danymi – na serwerze z danymi testerów nie wolno go uruchamiać bez kopii zapasowej. Migracja nie używa `IF NOT EXISTS` (por. D25). Zwykłe `CREATE INDEX` blokuje zapisy na czas budowy indeksu, co przy tej skali trwa ułamek sekundy. Kandydaci na indeksy po pomiarze: `(session_id, occurred_at)`, `player_id`.
- **Rozważane alternatywy:** całe zdarzenie w jednej kolumnie `jsonb` (odrzucone: baza nie gwarantuje nawet pól koperty, każde zapytanie wyciąga je z JSON); osobna tabela dla każdego typu zdarzenia (odrzucone: każdy nowy typ to migracja i nowy kod zapisu, analiza sesji wymaga `UNION ALL` po wszystkich tabelach, a unikalność `event_id` między tabelami nie jest pilnowana; taki kształt pasuje raczej do tabel po ETL); jedna szeroka tabela z kolumnami wszystkich typów (odrzucone: dużo `NULL`, znaczenie kolumny zależy od typu, każde nowe pole to `ALTER TABLE`); reguły treści także w bazie – ograniczenia `CHECK`, typ `ENUM` lub tabela słownikowa z kluczem obcym dla `event_type` (odrzucone: dwa miejsca do zmiany przy każdej zmianie modelu i ryzyko utraty danych przy rozjeździe; `ENUM` dodatkowo nie pozwala usuwać wartości); sztuczny klucz `bigint GENERATED ALWAYS AS IDENTITY` z `UNIQUE (event_id)` (odrzucone: dodatkowa kolumna i indeks bez obecnego zastosowania); indeksy od razu na kolumnach sesji, gracza, typu i czasu odbioru (odrzucone: wybór przed napisaniem zapytań to zgadywanie); osobny schemat PostgreSQL na warstwę, np. `raw.events` (odrzucone na razie: przy kilku tabelach wystarczą uprawnienia do tabel, a przeniesienie to krótka migracja).
- **Źródła:** PostgreSQL 18 – typy JSON (https://www.postgresql.org/docs/18/datatype-json.html); PostgreSQL wiki – Don't Do This (https://wiki.postgresql.org/wiki/Don't_Do_This); PostgreSQL 18 – ograniczenia (https://www.postgresql.org/docs/18/ddl-constraints.html); PostgreSQL 18 – wprowadzenie do indeksów (https://www.postgresql.org/docs/18/indexes-intro.html); PostgreSQL 18 – CREATE INDEX (https://www.postgresql.org/docs/18/sql-createindex.html); Kleppmann M., Riccomini C.: Designing Data-Intensive Applications, wyd. 2 – rozdział o przetwarzaniu wsadowym, niezmienne dane wejściowe i ponowne przeliczanie (numer rozdziału do sprawdzenia); Mahlmann T. i in.: Predicting player behavior in Tomb Raider: Underworld, IEEE CIG 2010 – szum w danych od zdalnych klientów (do sprawdzenia w oryginale).
- **Status:** przyjęte (kolumna `seq` dodana w D32)

## D28. Zapis zdarzeń w `POST /events`: odpowiedzi i obsługa błędów bazy

- **Decyzja:** `POST /events` zapisuje zdarzenie w `raw_events` w jednej transakcji poleceniem `INSERT ... ON CONFLICT (event_id) DO NOTHING` (D27). Odpowiedzi: `202 {"status": "accepted"}` – zdarzenie zapisane; `202 {"status": "duplicate"}` – zdarzenie o tym `event_id` już jest w bazie (np. gra wysłała je ponownie po utraconej odpowiedzi) i nic się nie zmienia; `422` – zdarzenie błędne (walidacja przed użyciem bazy, D4); `503` – brak połączenia z bazą (`OperationalError`); pozostałe błędy bazy nie są przechwytywane, więc kończą się odpowiedzią `500`. Klient decyduje wyłącznie po kodzie odpowiedzi (2xx: usuń zdarzenie z kolejki; 422: usuń i zapisz błąd; 503 lub brak odpowiedzi: wyślij później), a body służy ludziom i logom. Każdy duplikat jest logowany (tylko `event_id` i `event_type`). Silnik bazy ma `hide_parameters=True`, więc wartości parametrów zapytań nie trafiają do komunikatów błędów ani logów. Kod zapisu jest w module `storage.py` (`event_to_row` dzieli zdarzenie na kolumny koperty i `payload`, `insert_event` wykonuje `INSERT`); lista kolumn koperty jest wpisana ręcznie i pilnowana testem.
- **Uzasadnienie:** Ponowne wysłanie zdarzenia po utraconej odpowiedzi to normalna sytuacja, a nie błąd, więc endpoint jest idempotentny: wysłanie tego samego zdarzenia kilka razy daje jeden wiersz w bazie i za każdym razem odpowiedź „sukces”. `event_id` pełni rolę klucza idempotencji, a szkic IETF o takich kluczach zaleca przy ponowieniu po zakończonym żądaniu odpowiedź zgodną z tym, że żądanie zostało wykonane. Wartość `duplicate` w body ułatwia debugowanie klienta w Godot i testy; reguła „tylko kod odpowiedzi” usuwa ryzyko, że klient uzna duplikat za błąd i będzie go wysyłał bez końca. 503 dotyczy tylko chwilowej niedostępności bazy, kiedy ponowienie ma sens; błąd w kodzie lub wdrożeniu (np. brak tabeli) daje 500, bo ponawianie nic nie da, a błąd nie powinien wyglądać jak chwilowa awaria. `ON CONFLICT` to jedno polecenie wykonywane przez bazę w całości, więc dwa jednoczesne identyczne żądania nie powodują błędu, w przeciwieństwie do sprawdzania istnienia przed wstawieniem. Log duplikatów pozwala wykryć błąd generatora UUID w grze (D27). `hide_parameters` realizuje minimalizację danych (D5): logi nie gromadzą identyfikatorów graczy ani pozycji. Lista kolumn wpisana ręcznie sprawia, że po dodaniu pola do koperty bez zmiany `INSERT` wartość trafia do `payload` zamiast zniknąć, a test od razu zgłasza rozbieżność (danych nie da się zebrać ponownie, D9).
- **Uwaga:** `ON CONFLICT` wymaga od roli bazy prawa `SELECT` do kolumny `event_id` (oprócz `INSERT` na tabeli) – dotyczy osobnej roli API (D23). Serwer, który nie porównuje treści żądań, nie wykryje użycia tego samego `event_id` z inną treścią i potraktuje takie zdarzenie jako duplikat (D27; ten sam przypadek opisuje szkic IETF). Logi mają poziom `WARNING`, bo bez konfiguracji logowania Python pokazuje komunikaty od tego poziomu; konfiguracja logów razem z serwerem.
- **Rozważane alternatywy:** dla duplikatu 202 z tym samym body co dla nowego zdarzenia (poprawne, ale duplikat widoczny tylko w logach serwera); 409 Conflict (odrzucone: klient musiałby traktować błąd 4xx jako sukces, a w szkicu IETF 409 dotyczy ponowienia w trakcie przetwarzania pierwszego żądania); 200 dla duplikatu (odrzucone: bez korzyści, komplikuje regułę klienta); 503 dla każdego błędu bazy (odrzucone: błędy w kodzie wyglądałyby jak chwilowa awaria, a klient ponawiałby bez końca); brak obsługi błędów, czyli zawsze 500 (odrzucone: klient nie odróżni awarii od błędu); sprawdzenie istnienia zdarzenia przed wstawieniem (odrzucone: dwa zapytania i błąd przy jednoczesnych żądaniach); `ON CONFLICT DO UPDATE` (odrzucone: wiersze warstwy surowej się nie zmieniają, D27); rozpoznawanie duplikatu przez `RETURNING` (odrzucone: liczba wstawionych wierszy wystarcza); kod zapisu w `api.py` (odrzucone: HTTP i SQL w jednym miejscu, podziału zdarzenia nie da się testować bez żądań); klasa repozytorium (odrzucone: projektowanie na zapas przy jednej funkcji, D0); lista kolumn koperty brana automatycznie z `EventBase` (odrzucone: po zapomnianej zmianie `INSERT` wartość nowego pola ginęłaby bez śladu).
- **Źródła:** PostgreSQL 18 – INSERT, `ON CONFLICT` i wymagane uprawnienia (https://www.postgresql.org/docs/18/sql-insert.html); IETF – The Idempotency-Key HTTP Header Field, draft-ietf-httpapi-idempotency-key-header, wersja 09 z 21.11.2026 (dokument roboczy, nie RFC; https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/); SQLAlchemy – konfiguracja silnika, parametr `hide_parameters` (https://docs.sqlalchemy.org/en/20/core/engines.html).
- **Status:** przyjęte

## D29. Strategia testów: dokładnie to, co chroni dane; kod korzystający z bazy na osobnej bazie testowej

- **Decyzja:** Dokładnie testowana jest logika, której błąd zepsułby dane lub wyniki: zapis zdarzeń, a później ETL (sesje, reguła rage quit, lejek). Kod korzystający z bazy jest testowany na prawdziwym PostgreSQL – w osobnej bazie `<POSTGRES_DB>_test` w tym samym kontenerze, zakładanej raz ręcznie (`createdb`). Tabele bazy testowej buduje fixture pytest poleceniem `alembic upgrade head` (raz na uruchomienie testów), a tabela `raw_events` jest czyszczona (`TRUNCATE`) przed każdym testem. Atrapy są używane tylko tam, gdzie prawdziwej sytuacji nie da się łatwo wywołać (baza niedostępna). Prosty kod łączący komponenty i wygląd dashboardu mają jeden prosty test albo żadnego. Jeden test sprawdza jedno zachowanie; parametryzacja tylko wtedy, gdy usuwa powtórzenia.
- **Uzasadnienie:** Czas na realizację jest ograniczony (harmonogram, D9), a największym ryzykiem są błędne lub utracone dane z badania, których nie da się zebrać ponownie. Testy na prawdziwej bazie sprawdzają rzeczywiste zachowanie (SQL, typy zwracane przez bazę, `ON CONFLICT`, zatwierdzanie transakcji) i są prostsze w czytaniu niż atrapy: działanie, a potem sprawdzenie zawartości tabeli. Budowanie bazy testowej tymi samymi migracjami co pozostałe bazy sprawdza przy okazji same migracje (D25). Osobna baza chroni dane deweloperskie. Czyszczenie tabeli przed testem, a nie po nim, zostawia dane ostatniego testu do wglądu przy szukaniu błędu.
- **Wady przyjętego rozwiązania:** Testy korzystające z bazy wymagają uruchomionego Dockera z bazą; bazę testową trzeba raz założyć ręcznie.
- **Rozważane alternatywy:** baza robocza i wycofywanie transakcji po każdym teście (odrzucone: endpoint sam zatwierdza transakcję, więc potrzebne byłoby zagnieżdżanie transakcji w SQLAlchemy – trudniejsze do zrozumienia – a błąd w testach mógłby zostawić dane w bazie roboczej); jednorazowy kontener z bazą na każde uruchomienie testów, np. biblioteka testcontainers (odrzucone: dodatkowa biblioteka i wolniejszy start testów; zaleta: brak ręcznego zakładania bazy); testy wyłącznie na atrapach (odrzucone: nie sprawdzają SQL ani typów, a atrapy są trudniejsze do zrozumienia niż sprawdzany kod); SQLite w pamięci zamiast PostgreSQL (odrzucone: inny dialekt SQL, brak typów `uuid` i `jsonb`).
- **Źródła:** dokumentacja pytest – fixtures, zakres i `autouse` (https://docs.pytest.org/en/stable/how-to/fixtures.html); dokumentacja Alembic – tutorial (https://alembic.sqlalchemy.org/en/latest/tutorial.html).
- **Status:** przyjęte (zakres testów do potwierdzenia z promotorem)

## D30. Klient telemetrii w grze: identyfikatory, czas zdarzeń i konfiguracja

- **Decyzja:** Klient telemetrii to autoload `Telemetry` (`Scripts/Telemetry.gd`, D2) w repo gry. `player_id` to UUID v4 tworzony przy pierwszym uruchomieniu gry z włączoną telemetrią i zapisywany w osobnym pliku `user://telemetry.cfg` (`ConfigFile`), niezależnym od zapisu gry; odczytany identyfikator jest sprawdzany wyrażeniem regularnym, a niepoprawna wartość jest zastępowana nową. `session_id` to nowy UUID v4 przy każdym uruchomieniu programu, przechowywany tylko w pamięci. UUID v4 powstaje z 16 bajtów z kryptograficznego źródła (`Crypto.generate_random_bytes`), z ustawionymi bitami wersji i wariantu (RFC 9562). `occurred_at` to czas UTC w formacie ISO 8601 z milisekundami i oznaczeniem `Z`, ustalany raz, w chwili wywołania `Telemetry.track()`, razem z całą kopertą (D18); pola zdarzenia są dołączane bez możliwości nadpisania pól koperty. Konfiguracja jest w ustawieniach projektu (`project.godot`): `application/config/version` (wbudowane pole Godota, źródło `game_version`, D3), `telemetry/enabled` (flaga z D2) i `telemetry/api_url`. Ustawienia są odczytywane przez `ProjectSettings.get_setting_with_override()` (funkcja pomocnicza `_setting()`), bo `get_setting()` pomija nadpisania feature tagami; w repo gry `telemetry/enabled` = `false` z nadpisaniem `telemetry/enabled.debug` = `true`, więc telemetria działa tylko w buildach debug (w tym w edytorze), a build dla testerów dostanie własny feature tag. Przy wyłączonej fladze `track()` nic nie robi, a plik z identyfikatorem nie powstaje; brak wersji lub adresu wyłącza telemetrię z komunikatem błędu. Zdarzenia z poziomu są podłączane w `Scripts/game.gd` (skrypt węzła `Game`), więc gracz z interaktywnego menu głównego nie wysyła zdarzeń; pozycja to `to_local(player.global_position)` względem `Game` (D18).
- **Uzasadnienie:** Retencja i łączenie sesji jednej osoby wymagają identyfikatora stałego między uruchomieniami; GameAnalytics wymaga identyfikatora użytkownika niezmiennego między uruchomieniami gry i licznika sesji przechowywanego na urządzeniu. Osobny plik, bo „Start” (nowa gra) usuwa zapis gry, więc identyfikator w zapisie robiłby z jednej osoby kilku graczy. Plik tekstowy pozwala testerowi odczytać swój identyfikator przy żądaniu usunięcia danych (D5) i zostawia miejsce na kolejne ustawienia. Sprawdzenie formatu chroni przed cichą utratą danych: niepoprawny UUID oznaczałby odrzucenie każdego zdarzenia kodem 422. Sesja to jedno uruchomienie programu, zgodnie z opisem pola w `events.py`; GameAnalytics również generuje identyfikator sesji jako losowy UUID po stronie klienta. Kryptograficzne źródło losowości wyklucza powtórzenia identyfikatorów między graczami (D27). Milisekundy rozróżniają kolejność zdarzeń w obrębie sekundy (np. śmierć i wyjście z gry, ważne dla rage quit); UTC nie zależy od strefy ani zmiany czasu, a nieprzechowywanie strefy gracza to minimalizacja danych (D27). Ustalenie koperty raz, w `track()`, sprawia, że ponowienie wysyła ten sam `event_id` i czas zdarzenia (D31). Konfigurację w ustawieniach projektu zmienia się bez zmiany kodu, jest widoczna w `git diff` i pozwala nadpisać wartości dla wybranego eksportu (feature tags), co ogranicza ryzyko wydania testerom buildu z wyłączoną telemetrią lub adresem lokalnym, czyli utraty danych nie do odtworzenia (D9).
- **Wady przyjętego rozwiązania:** `player_id` identyfikuje instalację na komputerze, a nie osobę (dwie osoby na jednym komputerze mają jeden identyfikator, a jedna osoba na dwóch komputerach ma dwa); usunięcie folderu danych gry albo zmiana nazwy projektu (od niej zależy folder `user://`) tworzy nowego gracza. Milisekundy nie rozróżniają zdarzeń z tej samej klatki (np. śmierć i utrata monet) – pewną kolejność dałby numer zdarzenia w sesji, czyli nowe pole koperty, wprowadzone w D32. `occurred_at` pochodzi z zegara gracza: odstępy między zdarzeniami jednej sesji są poprawne, ale czas bezwzględny może być przesunięty; do tego służy `received_at` (D18). Konfigurację da się nadpisać po stronie gracza (np. plikiem `override.cfg`), co jest zgodne z założeniem niezaufanego klienta (D4).
- **Rozważane alternatywy:** `player_id` w zapisie gry (odrzucone: „Start” kasuje zapis, więc jedna osoba byłaby liczona jako kilku graczy); nowy `player_id` przy każdym uruchomieniu (odrzucone: brak retencji i łączenia sesji); zwykły plik tekstowy z samym identyfikatorem (równoważny, ale bez miejsca na kolejne klucze); czas z dokładnością do sekundy (odrzucone: niejednoznaczna kolejność zdarzeń); stałe w kodzie skryptu (odrzucone: build dla testerów różniłby się kodem od lokalnego, łatwo o pomyłkę przy eksporcie); plik konfiguracyjny obok gry lub argumenty uruchomienia (odrzucone: więcej kodu, tester musiałby coś skopiować lub ustawić).
- **Źródła:** GameAnalytics – typy zdarzeń i wspólne pola `user_id`, `session_id`, `session_num` (https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/api/event-types/); RFC 9562 – UUID, wersja 4 (https://www.rfc-editor.org/rfc/rfc9562); dokumentacja Godot 4.4: ścieżki danych `user://` (https://docs.godotengine.org/en/4.4/tutorials/io/data_paths.html), `ConfigFile` (https://docs.godotengine.org/en/4.4/classes/class_configfile.html), `Crypto` (https://docs.godotengine.org/en/4.4/classes/class_crypto.html), feature tags (https://docs.godotengine.org/en/4.4/tutorials/export/feature_tags.html).
- **Status:** przyjęte

## D31. Wysyłanie zdarzeń z gry: kolejka, ponawianie i dostarczenie co najmniej raz

- **Decyzja:** Klient wysyła zdarzenia jednym węzłem `HTTPRequest` (dziecko autoloadu), po jednym żądaniu naraz, z kolejki w pamięci, w kolejności powstania (D20). Zdarzenie opuszcza kolejkę dopiero po ostatecznej odpowiedzi: 2xx (`accepted` lub `duplicate`) oznacza wysłanie; 422 i pozostałe kody (np. 500) oznaczają odrzucenie z komunikatem błędu, bo ponowienie nic nie zmieni (D28). Przy braku odpowiedzi (brak połączenia, zerwane połączenie, przekroczony limit 10 s) albo kodzie 503 zdarzenie zostaje na początku kolejki i jest wysyłane ponownie po 5 s (jednorazowy `Timer`); zdarzenia powstałe w tym czasie czekają za nim. Błąd uniemożliwiający rozpoczęcie żądania (np. błędny adres) odrzuca zdarzenie. Autoload ma `process_mode = PROCESS_MODE_ALWAYS`, dziedziczony przez `HTTPRequest` i `Timer`, więc wysyłanie i odliczanie działają także w pauzie (`get_tree().paused`). Ponowienie wysyła to samo zdarzenie (ten sam `event_id`, D30), a serwer odrzuca duplikaty (D27, D28): każde zdarzenie jest dostarczane co najmniej raz i zapisywane dokładnie raz.
- **Uzasadnienie:** Wysyłanie asynchroniczne nie zatrzymuje gry: `request()` tylko rozpoczyna żądanie, które `HTTPRequest` obsługuje po kawałku w kolejnych klatkach i kończy sygnałem `request_completed`. Jedna kolejka i jedno żądanie naraz zachowują kolejność zdarzeń, potrzebną do analizy sekwencji przed wyjściem z gry. Usuwanie zdarzenia dopiero po odpowiedzi umożliwia ponowienie bez kopiowania danych. Ponawiane są tylko problemy przejściowe; ponawianie 422 lub 500 zablokowałoby kolejkę jednym błędnym zdarzeniem. Limit czasu chroni przed zawieszonym połączeniem, bo domyślnie `HTTPRequest` czeka bez końca. Tryb `ALWAYS`, bo pauza zatrzymuje przetwarzanie węzłów, a zdarzenia tuż przed pauzą i wyjściem z gry są ważne dla analizy rezygnacji. Dostarczenie co najmniej raz razem z odporną na powtórzenia stroną serwera jest prostsze od gwarantowania dokładnie jednego dostarczenia, a wynik w bazie jest ten sam.
- **Znane ograniczenia (do kroku 4b i etapu serwera):** Kolejka jest tylko w pamięci, więc niewysłane zdarzenia giną przy zamknięciu gry (GameAnalytics zaleca lokalny zapis zdarzeń z kolejki). Ponawianie trwa bez końca co stałe 5 s, bez rosnącego opóźnienia, z ostrzeżeniem w logu przy każdej próbie. Brak limitu długości kolejki. Kody 429 (limit żądań, D4) oraz 502 i 504 (serwer pośredniczący przy niedziałającym API) są dziś traktowane jak błędy ostateczne i muszą trafić do kodów ponawianych. Build nie ma daty końca badania: po wyłączeniu API stare buildy ponawiałyby bez końca, a po zmianie właściciela adresu wysyłałyby dane do obcej osoby (D5).
- **Rozważane alternatywy:** wysyłanie bez kolejki lub kilkoma węzłami `HTTPRequest` naraz (odrzucone: brak gwarancji kolejności, D20); usuwanie zdarzenia z kolejki w chwili wysłania (odrzucone: nie da się ponowić); ponawianie każdego błędu (odrzucone: blokada kolejki przy 422 i 500); limit prób na zdarzenie (odłożone: przy dłuższej awarii gubiłby dane; do rozważenia w kroku 4b); brak ponawiania (wersja pośrednia 4a-3a; odrzucone: krótka awaria serwera oznaczałaby utratę danych, D9).
- **Źródła:** dokumentacja Godot 4.4: `HTTPRequest` (https://docs.godotengine.org/en/4.4/classes/class_httprequest.html), `Timer` (https://docs.godotengine.org/en/4.4/classes/class_timer.html), pauza i tryby przetwarzania (https://docs.godotengine.org/en/4.4/tutorials/scripting/pausing_games.html); GameAnalytics – zalecenia dla SDK, m.in. lokalne przechowywanie kolejki zdarzeń (https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/api/event-types/); idempotentność po stronie serwera – źródła w D28.
- **Status:** przyjęte (ponawianie 408, 429, 502 i 504 oraz rosnące opóźnienie – D34; kolejka tylko w pamięci i brak limitu jej długości pozostają jako świadome ograniczenia – D34; data końca badania – D37)

## D32. Ostateczny model zdarzeń: typy zdarzeń, pola i numer zdarzenia w sesji

- **Decyzja:** Ostateczny model zdarzeń obejmuje 12 typów (tabela) i zostaje zamrożony przed `v1.0-badanie` (D3, D9). Każdy typ służy co najmniej jednej zaplanowanej analizie. Ustalenia wspólne:
  - `segment` to numer ostatniego aktywowanego checkpointu (1–7, 0 przed pierwszym), czyli `SaverLoader.last_checkpoint`. Numery checkpointów i monet pochodzą z nazw węzłów (`CheckpointN`, `CoinN`); moneta N leży w odcinku N.
  - Koperta (D18) dostaje pole `seq`: numer kolejny zdarzenia w sesji, od 1, nadawany w `Telemetry.track()` razem z resztą koperty (D30), więc ponowienie wysyła ten sam numer (D31). W bazie to osobna kolumna `raw_events` (D27), dodana migracją: istniejące wiersze (wyłącznie lokalne dane deweloperskie) dostały `seq` = 0, czyli „bez numeru”, a wartość domyślna jest usuwana w tej samej migracji, więc każde nowe zdarzenie musi mieć własny numer.
  - `schema_version` = 2, bo zmiana jest niekompatybilna; API przyjmuje tylko wersję 2.
  - `heartbeat` jest wysyłany co 15 s przez `Timer` w poziomie (tworzony w `game.gd`), od wejścia do poziomu do jego ukończenia. Pauza go zatrzymuje, w menu nie działa.
  - Po ukończeniu poziomu gra nie wysyła `game_paused`, `game_resumed` ani `level_exited`, choć pauza na ekranie końcowym działa. Ostatnim zdarzeniem ukończonego przejścia jest `level_completed`.
  - Gra nie wysyła zdarzenia końca sesji. Koniec sesji to czas jej ostatniego zdarzenia (wyznacza ETL).
  - `coin_secured` i `coin_lost` powstają tylko z niepustą listą monet.
  - Koniec poziomu ma w `coin_secured` numer 8 (stała `LEVEL_END` w `events.py`, jeden po ostatnim checkpoincie); ósmego checkpointu w scenie nie ma.

| Zdarzenie | Kiedy | Pola własne | Do czego |
|---|---|---|---|
| `session_started` | uruchomienie gry | – | sesje, retencja |
| `level_started` | wejście do poziomu | `mode` (`new_game` – Start, `continue` – Continue), `segment` | lejek, nowe przejścia a kontynuacje |
| `checkpoint_reached` | pierwsza aktywacja checkpointu | `checkpoint` (1–7) | lejek progresji |
| `player_died` | śmierć | `x`, `y` (D18), `segment`, `cause` (`tile_spikes` – kolce w mapie kafelków, `moving_block` – ruchomy blok, `conveyor_spikes` – kolce na taśmie), `obstacle` (nazwa węzła) | mapa śmierci, trudność odcinków, rage quit |
| `level_completed` | strefa końca poziomu | `game_time` (s), `deaths`, `coins` – z liczników gry | koniec lejka, kontrola kompletności danych |
| `game_paused` | pauza | `reason` (`esc` / `window_close`) | rage quit |
| `game_resumed` | Resume w pauzie | – | koniec pauzy |
| `level_exited` | Main Menu w pauzie | `segment`, `x`, `y` | punkty rezygnacji, rage quit |
| `heartbeat` | co 15 s gry | `segment`, `x`, `y` | koniec sesji, punkty rezygnacji |
| `coin_picked` | zebranie monety | `coin` (1–7), `segment` | zebrane monety, powroty po monetę |
| `coin_secured` | zabezpieczenie monet | `coins` (lista), `checkpoint` (1–7 albo 8 = koniec poziomu) | odsetek zabezpieczonych |
| `coin_lost` | śmierć z niezabezpieczonymi monetami | `coins` (lista) | ryzyko zdobycia monety |

- **Uzasadnienie:**
  - Model jest planem śledzenia (Segment): każde zdarzenie ma cel, a danych bez zaplanowanego użycia się nie zbiera (minimalizacja danych, D5).
  - Postęp opisują `checkpoint_reached` i `player_died` z numerem odcinka. To te same informacje co we wzorcu zdarzeń postępu GameAnalytics (próba: start, porażka, ukończenie), przy mniejszej liczbie zdarzeń. Liczbę prób na odcinek wylicza ETL.
  - `segment` jest polem zdarzenia, a nie wartością odtwarzaną w ETL. Utrata jednego `checkpoint_reached` przypisałaby dalsze zdarzenia do złego odcinka, a sesja po Continue zaczyna się w środku poziomu.
  - Zdarzenie zamknięcia gry może nie dotrzeć (Unity Analytics). W tej grze nie dotarłoby prawie nigdy: Exit w menu kończy program, zanim zdarzenie zostanie wysłane (wysyłanie trwa kolejne klatki, D31), a zamknięcie okna w menu nie wywołuje kodu gry. Dlatego koniec sesji wyznacza ETL, a `heartbeat` daje go z dokładnością do 15 s, także po awarii. Sesje i ich długość są podstawą analizy rezygnacji (Hadiji i in.). Opuszczenie poziomu zapisuje `level_exited`.
  - Odstęp 15 s to kompromis między dokładnością a liczbą żądań (4 na minutę na gracza, por. D20).
  - W pauzie `heartbeat` dawałby tylko wiersze z czasu, gdy nikt nie gra. Granice pauzy wyznaczają `game_paused` i `game_resumed` albo `level_exited`, a `Timer` w poziomie zatrzymuje się w pauzie sam. Bez sygnału w pauzie potrzebne jest `game_resumed`, bo inaczej koniec pauzy byłby znany dopiero z następnego zdarzenia.
  - Pauza i wyjście z ekranu końcowego nie są ani grą, ani rezygnacją: `level_exited` po `level_completed` trafiłoby do analizy punktów rezygnacji, a `game_paused` przesuwałoby koniec sesji wyznaczany przez ETL.
  - Zdarzenia z tej samej klatki (np. `player_died` i `coin_lost`) mają ten sam `occurred_at` (D30). `seq` daje pewną kolejność niezależnie od sposobu wysyłania, a luki w numeracji pokazują zdarzenia utracone lub odrzucone (422). Podobny indeks zdarzenia w sesji ma Snowplow. `seq` jest kolumną, bo jak reszta koperty służy do sortowania i łączenia zdarzeń sesji (D27).
  - Według SchemaVer (Snowplow) zmiana niekompatybilna wymaga nowej wersji schematu. Wersja 2 oddziela też stare zdarzenia deweloperskie w bazie lokalnej.
  - Monety są osobnymi zdarzeniami, choć GameAnalytics zaleca agregowanie częstych zdarzeń waluty: tu są tylko 7 monet. Analiza potrzebuje kolejności zebrania, utraty i zabezpieczenia względem śmierci, a agregat na końcu poziomu pominąłby graczy, którzy go nie ukończą.
  - Monety z odcinka N zwykle zabezpiecza checkpoint N + 1, więc koniec poziomu jako 8 daje od razu liczbę odcinków, przez które gracz niósł monetę, a w grze pozwala przekazywać numer jako liczbę całkowitą.
  - `level_completed` zawiera liczniki gry, niezależne od telemetrii. Ich porównanie z wynikami ETL (np. liczbą śmierci) sprawdza, czy potok nie gubi danych.
  - `cause` i `obstacle` dzielą mapę śmierci według przeszkód. Przeszkody i warunki śmierci to podstawowe elementy opisu platformówek (Melcer, Cuerdo), a miejsca śmierci są klasycznym przedmiotem analizy przestrzennej w grach (Drachen, Canossa).
- **Wady przyjętego rozwiązania:**
  - `seq` wymaga migracji i zmian w API, kliencie i testach; stare wiersze deweloperskie mają `seq` = 0 zamiast prawdziwego numeru.
  - Zdarzenia zgubione na końcu kolejki przy zamknięciu gry (D31) nie tworzą luki w `seq`. Widać je tylko w porównaniu z `level_completed`, czyli dla ukończonych przejść.
  - Koniec sesji jest znany z dokładnością do 15 s, a przy zamknięciu gry w pauzie – tylko do chwili `game_paused`.
  - `obstacle` zależy od nazw węzłów w scenie. Dla kolców w mapie kafelków to stała nazwa mapy, a miejsce wskazują `x`, `y`.
  - Numer 8 w `coin_secured` nie odpowiada żadnemu węzłowi w scenie, więc jego znaczenie trzeba znać (stała `LEVEL_END`).
  - Wartości z `level_completed` pochodzą od gry, więc mogą być sfałszowane (D4).
- **Uwaga:**
  - Przed `v1.0-badanie` zamrażane są też rozmieszczenie checkpointów i monet (jedna na odcinek) oraz nazwy przeszkód (D3).
  - Checkpoint 1 stoi w miejscu startu gracza, więc nowa gra wysyła `checkpoint_reached` 1 zaraz po `level_started`. `segment` 0 trwa jedną klatkę i praktycznie nie występuje w danych, a lejek progresji zaczyna się od checkpointu 1.
  - Zakresy sprawdza Pydantic (D4): `segment` 0–7, checkpointy i monety 1–7 (w `coin_secured` 1–8), listy monet 1–7 elementów, `obstacle` 1–64 znaki, `seq` oraz liczniki w `level_completed` do maksimum typu `integer` w PostgreSQL (`seq` jest kolumną tego typu, a liczniki ETL rzutuje na ten typ; zbyt duża wartość daje 422 zamiast 500).
  - API nie sprawdza zgodności `obstacle` z `cause`, `coin` z `segment` ani powtórzeń na listach monet – to kontrola wiarygodności w ETL.
  - Odrzucone zdarzenie jest tracone (D9), więc scenariusz testowy gry przed `v1.0-badanie` obejmuje każdy typ zdarzenia i każdą wartość `cause`. Odrzucenia w trakcie badania widać jako luki w `seq`.
  - `game_time` (`gui.seconds`) i `deaths` to liczniki gry, kumulowane między sesjami od wybrania Start. Czasem zdarzeń jest `occurred_at` (D30).
  - `heartbeat` to jedyny wyjątek od konwencji nazw z D19: utrwalona nazwa okresowego sygnału, a nie fakt z rozgrywki.
  - Porównanie graczy zbierających i omijających monety pokazuje różnice między grupami, a nie przyczynę (lepsi gracze mogą częściej zbierać monety).
- **Rozważane alternatywy:**
  - wzorzec postępu GameAnalytics `segment_started` / `segment_completed` / `segment_failed` (odrzucone: te same informacje, dwa zdarzenia na każdą śmierć zamiast jednego);
  - numer odcinka odtwarzany w ETL z kolejności zdarzeń (odrzucone: wrażliwy na utratę jednego zdarzenia);
  - zdarzenie końca sesji przy wyjściu z gry (odrzucone: prawie nigdy by nie dotarło);
  - `heartbeat` także w pauzie (odrzucone: wiersze z czasu bez gry);
  - `heartbeat` tylko po okresie bez innych zdarzeń, jak w Unity Analytics (odrzucone: więcej logiki w kliencie, nieregularne próbki pozycji);
  - bez `game_resumed` (odrzucone: koniec pauzy znany z opóźnieniem do 15 s);
  - kolejność według `received_at` zamiast `seq` (odrzucone: działa tylko dzięki wysyłaniu po jednym zdarzeniu (D31), przestałaby działać np. przy wysyłaniu paczkami (D20) i nie pokazuje braków);
  - `seq` w `payload` zamiast kolumny (odrzucone: bez migracji, ale pola koperty są kolumnami (D27, D28), a sortowanie wymagałoby rzutowania z JSON w każdym zapytaniu);
  - `seq` = `NULL` dla starych wierszy (odrzucone: kolumna na stałe dopuszczałaby brak numeru, wbrew D27) i usunięcie starych wierszy w migracji (odrzucone: migracja kasująca dane);
  - `schema_version` bez zmiany (odrzucone: stare i nowe zdarzenia deweloperskie byłyby nierozróżnialne);
  - koniec poziomu w `coin_secured` jako `null` (odrzucone: w grze parametr typu `int` nie przyjmuje `null`, a ETL i tak zamieniałby `null` na 8);
  - prawdziwy, ósmy checkpoint w scenie na końcu poziomu (odrzucone: zapis gry w strefie końca, odcinek 8 w zdarzeniach i `checkpoint_reached` równoczesne z `level_completed`);
  - monety zagregowane w `level_completed` (odrzucone: brak kolejności względem śmierci, brak danych od graczy, którzy nie ukończą poziomu);
  - liczniki mechanik ruchu (dash, podwójny skok, skok od ściany), zdarzenie przy każdym skoku, FPS w `heartbeat`, czytanie tablic samouczka, informacje o sprzęcie (odrzucone: brak zaplanowanej analizy; sprzęt także ze względu na minimalizację danych, D5);
  - pole z kanałem rekrutacji testera (odrzucone: porównanie grup testerów jest poza zakresem analizy, a rozróżnienie kanałów wymagałoby osobnego buildu dla każdego).
- **Źródła:**
  - GameAnalytics – zdarzenia postępu (https://docs.gameanalytics.com/event-types/progression-events/);
  - GameAnalytics – typy zdarzeń i wspólne pola, w tym zdarzenie końca sesji i zalecenie agregowania częstych zdarzeń waluty (https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/api/event-types/);
  - Unity Analytics – zdarzenia standardowe: okresowy sygnał działania gry i zdarzenie końca gry, które może nie dotrzeć (https://docs.unity.com/ugs/en-us/manual/analytics/manual/standard-events);
  - Segment – dobre praktyki planu śledzenia (https://www.twilio.com/docs/segment/protocols/tracking-plan/best-practices);
  - Snowplow – SchemaVer (https://docs.snowplow.io/docs/api-reference/iglu/common-architecture/schemaver);
  - Snowplow – encja sesji klienta, pole `eventIndex` (https://docs.snowplow.io/docs/sources/web-trackers/tracking-events/session/);
  - PostgreSQL 18 – typy liczbowe, zakres `integer` (https://www.postgresql.org/docs/18/datatype-numeric.html);
  - Hadiji F. i in.: Predicting player churn in the wild, IEEE CIG 2014 – długość sesji i odstępy między sesjami jako cechy przy przewidywaniu rezygnacji (do sprawdzenia w oryginale);
  - Drachen A., Canossa A.: Analyzing spatial user behavior in computer games using geographic information systems, MindTrek 2009 – analiza miejsc śmierci (do sprawdzenia w oryginale);
  - Melcer E.F., Cuerdo M.A.M.: Death & Rebirth in Platformer Games, w: Game User Experience and Player-Centered Design, Springer 2020 – przeszkody, warunki śmierci, utrata postępu, miejsce odrodzenia (do sprawdzenia w oryginale).
- **Status:** przyjęte (backend wdrożony: modele w `events.py`, migracja `seq`, testy; gra – gałąź `feature/telemetry-events`)

## D33. Zakres badania: znajomi autora i osoby przez nich polecone

- **Decyzja:** Build `v1.0-badanie` trafia wyłącznie do znajomych autora oraz osób, które znajomi polecą. Każdy uczestnik dostaje grę bezpośrednio od autora, razem z klauzulą informacyjną, i przed pobraniem gry potwierdza zgodę na udział i na przetwarzanie danych (dwa osobne oświadczenia, D38); potwierdzenia (wiadomości w komunikatorze) są przechowywane osobno i nie są łączone z identyfikatorami graczy ani danymi z gry. Gra nie jest udostępniana publicznie (internet, serwer Discord koła naukowego), a uczestnicy nie przekazują jej dalej, tylko polecają kolejne osoby autorowi.
- **Uzasadnienie:**
  - Autor wie, kto dostał build, i ma kontakt z każdym uczestnikiem, więc może przekazać klauzulę, odebrać zgodę i obsłużyć żądanie usunięcia danych (D5, D27).
  - Badanie trwa w okresie świątecznym, w tym przez kilka dni, w których autor nie może reagować na bieżąco; przy uczestnikach znanych bezpośrednio lub przez znajomych pytania i żądania można obsłużyć z opóźnieniem.
  - Brak publicznej rekrutacji skraca przygotowania: nie jest potrzebna zgoda administratorów serwera Discord koła naukowego ani czas na publikację ogłoszenia.
  - Mniejsze ryzyko fałszywych danych od osób spoza badania (D4); podstawowe zabezpieczenia serwera obowiązują niezależnie od zakresu.
  - Polecenia przez znajomych zwiększają liczbę uczestników bez utraty kontroli nad tym, kto dostał grę.
  - RODO obowiązuje także przy znajomych: wyjątek dla czynności o czysto osobistym lub domowym charakterze (art. 2 ust. 2 lit. c) nie obejmuje badania na potrzeby pracy dyplomowej, więc klauzula, zgoda i usuwanie danych na żądanie zostają (D5).
- **Wady przyjętego rozwiązania:**
  - Mniej uczestników niż przy rekrutacji publicznej.
  - Próba nieprzypadkowa (dobór wygodny, częściowo przez polecenia): wyniki opisują tę grupę, a nie graczy ogółem; znajomi mogą też grać inaczej niż obce osoby (np. dłużej, z uprzejmości). Do opisania w ograniczeniach badania.
  - Przekazanie gry każdej osobie osobno wymaga więcej pracy autora niż jeden publiczny link.
- **Rozważane alternatywy:**
  - znajomi i ogłoszenie na serwerze Discord koła naukowego AGH Code Industry (odrzucone: zgoda administratorów i czas na publikację przed świętami, obsługa nieznanych osób w czasie, gdy autor nie może reagować, potrzeba dodatkowych zabezpieczeń przed fałszywymi danymi);
  - prywatny link przekazywany dalej przez znajomych (odrzucone: autor nie wiedziałby, kto ma grę i czy dostał klauzulę);
  - start ze znajomymi i rozszerzenie rekrutacji na publiczną w trakcie badania (odrzucone: zmiana klauzuli w trakcie badania, brak obsługi nowych uczestników w czasie nieobecności autora).
- **Źródła:** Rozporządzenie Parlamentu Europejskiego i Rady (UE) 2016/679 (RODO), art. 2 ust. 2 lit. c.
- **Status:** przyjęte (klauzula informacyjna i zgody – D38; sposób przechowywania potwierdzeń zmieniony 21.12.2026: osobno, a nie razem z danymi badania)

## D34. Ponawianie wysyłki zdarzeń z gry: kody chwilowych błędów, rosnące opóźnienie, kolejka tylko w pamięci

- **Decyzja:**
  - Klient ponawia wysłanie zdarzenia przy braku odpowiedzi oraz przy kodach 408, 429, 502, 503 i 504 (stała `RETRY_CODES` w `Telemetry.gd`). Pozostałe kody spoza 2xx, w tym 500, są ostateczne (D28).
  - Opóźnienie przed ponowieniem rośnie dwukrotnie po każdej nieudanej próbie: 5, 10, 20, 30 s, dalej co 30 s (górny limit). Po pierwszej ostatecznej odpowiedzi wraca do 5 s. Liczba prób w czasie działania gry nie jest ograniczona.
  - Kolejka zostaje tylko w pamięci: bez zapisu na dysk, bez limitu długości i bez czekania na wysłanie zaległych zdarzeń przy zamykaniu gry.
  - Ponawianie przez stare buildy po zakończeniu badania rozwiązuje data końca badania w grze (D37).
- **Uzasadnienie:**
  - Na serwerze przed API działa serwer pośredniczący (etap wdrożenia). Gdy API się restartuje albo nie odpowiada na czas, serwer pośredniczący odpowiada 502 lub 504. Dotąd takie zdarzenia były usuwane jako odrzucone (D31), więc krótka przerwa w pracy API oznaczała utratę danych.
  - 429 oznacza przekroczenie limitu żądań (D4), np. gdy po przerwie gra wysyła zaległe zdarzenia jedno za drugim. 408 i 503 według RFC 9110 również opisują sytuacje przejściowe.
  - 500 pozostaje ostateczny, bo oznacza błąd w kodzie API (D28). Zdarzenie, którego API nie umie zapisać, stałoby na początku kolejki do końca sesji, a wszystkie późniejsze zdarzenia by przepadły.
  - Rosnące opóźnienie zmniejsza liczbę żądań i ostrzeżeń w logu gry przy dłuższej awarii i nie dokłada obciążenia serwerowi, który ma problem. Biblioteki klienckie Google Cloud również podwajają opóźnienie i ograniczają je z góry (zwykle do 30–64 s).
  - Górny limit jest krótki (30 s), bo kolejka jest tylko w pamięci: po powrocie serwera zaległe zdarzenia są wysyłane najpóźniej po 30 s, więc zamknięcie gry w tym czasie traci mniej danych. Przy 20–30 uczestnikach (D33) ok. 120 prób na godzinę awarii na gracza nie obciąża serwera.
  - Kolejka tylko w pamięci to świadome ograniczenie zakresu z powodu harmonogramu (D9). Zapis na dysk uratowałby tylko zdarzenia z sesji zakończonych w czasie awarii i tylko wtedy, gdy ten sam gracz uruchomi grę ponownie; dla uczestników grających raz nic nie zmienia. Większą część strat ogranicza skrócenie awarii po stronie serwera (automatyczny restart kontenerów, powiadomienia o niedostępności – etap wdrożenia).
- **Wady przyjętego rozwiązania:**
  - Zdarzenia z kolejki giną, gdy gracz zamknie grę w czasie awarii serwera albo bez internetu (wszystkie zdarzenia od początku awarii) lub tuż po zdarzeniu (zdarzenie w drodze, np. `level_exited` tuż przed wyjściem z gry). Utrata w środku sesji jest widoczna jako luka w `seq` (D32), utrata zdarzeń z końca sesji – nie. Okresy niedostępności serwera, w których mogły ginąć dane, zostaną opisane przy ocenie jakości danych.
  - Po powrocie serwera wysłanie zaległych zdarzeń opóźnia się najwyżej o 30 s.
- **Rozważane alternatywy:**
  - ponawianie wszystkich kodów 5xx i 429, jak w większości bibliotek Google Cloud (odrzucone: ponawianie 500 blokuje kolejkę, D28);
  - ponawianie wszystkiego poza 2xx i 422 (odrzucone: np. 404 przy błędnym adresie albo 413 blokuje kolejkę na stałe);
  - stałe opóźnienie 5 s, jak dotąd (zaleta: po powrocie serwera zaległe zdarzenia są wysyłane najpóźniej po 5 s, więc zamknięcie gry w tym czasie traci mniej danych; odrzucone: przy dłuższej awarii ok. 720 prób i ostrzeżeń w logu gry na godzinę na gracza, a różnica w stratach jest niewielka – najwyżej 25 s dłuższe oczekiwanie po powrocie serwera);
  - górny limit 60 s (odrzucone: dłuższe oczekiwanie po powrocie serwera przy kolejce tylko w pamięci, bez istotnej korzyści przy kilkudziesięciu graczach);
  - losowy rozrzut opóźnień (jitter), przydatny, gdy wielu klientów ponawia jednocześnie (odrzucone: przy 20–30 graczach jednoczesne ponowienia są rzadkie, a losowe odstępy utrudniają test);
  - uwzględnianie nagłówka `Retry-After` z odpowiedzi 429 i 503 (odrzucone: nagłówek jest opcjonalny i ma dwa formaty – liczbę sekund albo datę; konfiguracja serwera pośredniczącego jest pod kontrolą autora, a rosnące opóźnienie wystarcza);
  - zapis kolejki na dysk i wysłanie zaległych zdarzeń przy następnym uruchomieniu, jak w Unity Analytics (do 5 MB) i zgodnie z zaleceniem GameAnalytics (trwała baza, np. SQLite) (odrzucone: kilka godzin pracy z testami przed wysyłką gry, korzyść tylko dla graczy uruchamiających grę ponownie);
  - czekanie przy zamykaniu gry na wysłanie kolejki (odrzucone: zmiana obsługi zamykania okna w menu – `auto_accept_quit` w `main_menu.gd` – i ryzyko błędu w grze tuż przed wysyłką; między wyjściem z poziomu a zamknięciem gry mija zwykle więcej czasu niż jedno żądanie);
  - limit długości kolejki (odrzucone: sesja to ok. 130–300 zdarzeń, a nawet kilka tysięcy zajmuje poniżej 1 MB pamięci);
  - limit prób na zdarzenie (odrzucone: przy dłuższej awarii gubiłby dane).
- **Źródła:** RFC 9110 – HTTP Semantics, sekcje 15.5.9 (408), 15.6.3–15.6.5 (502, 503, 504), 10.2.3 (`Retry-After`) (https://www.rfc-editor.org/rfc/rfc9110.html); RFC 6585, sekcja 4 – 429 Too Many Requests (https://www.rfc-editor.org/rfc/rfc6585.html); Brooker M.: Timeouts, retries, and backoff with jitter, Amazon Builders' Library (https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/); Google Cloud Storage – Retry strategy (https://cloud.google.com/storage/docs/retry-strategy); Unity Analytics – zachowanie SDK (https://docs.unity.com/en-us/analytics/sdks-and-apis/sdk-behaviour); GameAnalytics – zalecenia dla SDK (https://docs.gameanalytics.com/event-tracking-and-integrations/sdks-and-collection-api/api/event-types/); dokumentacja Godot 4.4 – `Timer` (https://docs.godotengine.org/en/4.4/classes/class_timer.html).
- **Status:** przyjęte (sprawdzone testem z serwerem testowym zwracającym kolejno 502, 429, 202, 500 i 503 oraz testem z wyłączonym API)

## D35. API na serwerze: obraz Dockera budowany z repozytorium i osobny plik Compose dla serwera

- **Decyzja:**
  - API działa na serwerze w kontenerze. Obraz powstaje z `Dockerfile` w repozytorium systemu i jest budowany na samym serwerze (`git clone`, `docker compose build`), bez rejestru obrazów.
  - Obraz bazowy `python:3.14.11-slim-trixie` (Python 3.14 – D16; Debian 13, jak obraz bazy – D22). W obrazie są tylko zależności uruchomieniowe, kod API i migracje; `.dockerignore` wyklucza m.in. `.env`, testy i dokumentację.
  - Zależności instalowane z `requirements.lock`: pełna lista pakietów z dokładnymi wersjami, także pośrednich (D11), ustalona dla Linuksa i Pythona 3.14. `requirements.txt` zostaje listą zależności bezpośrednich.
  - Proces API działa jako zwykły użytkownik systemu w kontenerze (nie `root`); uvicorn z `--no-access-log`.
  - Ustawienia serwera są w osobnym pliku `compose.server.yaml`, dokładanym do `compose.yaml` (na serwerze `COMPOSE_FILE=compose.yaml:compose.server.yaml` w `.env`). Lokalnie nic się nie zmienia: `docker compose` uruchamia tylko bazę. Plik serwera dodaje usługę `api`, zadanie `migrate`, automatyczny restart (`restart: unless-stopped`) bazy i API oraz limit logów Dockera (3 pliki po 10 MB na kontener).
  - API łączy się z bazą jako osobna rola (`API_DB_USER`, D23). Migracje uruchamia ręcznie zadanie `migrate` z danymi administratora bazy: `docker compose run --rm migrate`.
  - Port API jest opublikowany tylko na `127.0.0.1:8000` serwera (sprawdzanie przez SSH); z internetu API jest dostępne wyłącznie przez serwer pośredniczący.
- **Uzasadnienie:**
  - Budowanie na serwerze z publicznego repozytorium wymaga najmniej elementów (bez rejestru, tokenów i CI), a na serwerze działa dokładnie kod z GitHuba. Aktualizacja: `git pull` i `docker compose build`.
  - Obraz `slim` jest mniejszy i nie ma kompilatorów; nie są potrzebne, bo wszystkie zależności mają gotowe pakiety binarne dla Linuksa i Pythona 3.14 (sprawdzone przed budowaniem).
  - Pełna lista wersji sprawia, że przebudowa obrazu w trakcie badania (np. po poprawce) instaluje te same pakiety. Bez niej zależności pośrednie (np. Starlette) mogłyby zmienić wersję bez wiedzy autora (D11).
  - Zwykły użytkownik zamiast `root` ogranicza skutki błędu w API: nie daje on uprawnień administratora w kontenerze.
  - uvicorn domyślnie zapisuje każde żądanie razem z adresem IP klienta; wyłączenie dziennika żądań realizuje minimalizację danych (D5).
  - Osobny plik serwera zostawia lokalną pracę bez zmian (baza w Compose, API z venv), a wszystkie różnice serwera są w jednym miejscu.
  - Docker domyślnie nie ogranicza rozmiaru logów; bez limitu mogłyby z czasem zapełnić dysk serwera w czasie badania.
  - Automatyczny restart skraca przerwy po awarii i po restarcie maszyny (np. prace serwisowe dostawcy), a krótkie przerwy prawie nie powodują utraty zdarzeń (D34).
  - Tworzenie tabel wymaga uprawnień administratora, których API nie ma (D23); migracje są uruchamiane świadomie, raz na zmianę schematu, a nie przy każdym starcie API.
- **Wady przyjętego rozwiązania:**
  - Budowanie na serwerze trwa chwilę i wymaga dostępu serwera do Docker Hub i PyPI. Gdyby repozytorium stało się prywatne, serwer potrzebowałby klucza tylko do odczytu.
  - Dwie listy zależności: po zmianie `requirements.txt` trzeba ponownie wygenerować `requirements.lock` (polecenie w nagłówku pliku).
  - `requirements.lock` nie zawiera sum kontrolnych pakietów, więc nie chroni przed podmienionym pakietem w PyPI.
- **Rozważane alternatywy:**
  - obraz budowany przez GitHub Actions i wysyłany do rejestru (GHCR), skąd pobiera go serwer (odrzucone: konfiguracja workflow i uprawnień do rejestru; korzyść – powtarzalne budowanie – niewielka przy jednym serwerze);
  - budowanie na komputerze autora i kopiowanie obrazu na serwer (`docker save` / `docker load`) (odrzucone: ręczne, plik kilkuset MB, mało pamięci na komputerze autora);
  - pełny obraz `python:3.14.11-trixie` (odrzucone: kilkakrotnie większy, kompilatory niepotrzebne);
  - obraz Alpine (odrzucone: inna biblioteka C (musl) niż w gotowych pakietach `manylinux`, ryzyko kompilowania zależności);
  - jeden plik Compose z profilem serwera albo uruchamianie lokalnie tylko usługi `db` (odrzucone: lokalnie łatwo przypadkiem uruchomić usługi serwera, a restart i limity logów dotyczyłyby też komputera autora);
  - migracje przy każdym starcie kontenera API (odrzucone: API potrzebowałoby uprawnień administratora bazy);
  - lista wersji z sumami kontrolnymi (`--require-hashes`) (odrzucone na razie: trudniejsza aktualizacja; do rozważenia po badaniu);
  - przypięcie obrazu bazowego do skrótu (digest) zamiast tagu, zalecane przez Dockera, bo tagi mogą się zmieniać (odłożone: tag `3.14.11-slim-trixie` wskazuje konkretne wydanie Pythona, choć może być odświeżany poprawkami systemu; skrót można dopisać po pierwszym zbudowaniu na serwerze).
- **Źródła:** Docker – dobre praktyki budowania obrazów (https://docs.docker.com/build/building/best-practices/); Docker Compose – łączenie kilku plików i `COMPOSE_FILE` (https://docs.docker.com/compose/how-tos/multiple-compose-files/merge/); Docker – sterownik logów `json-file`, `max-size` i `max-file` (https://docs.docker.com/engine/logging/drivers/json-file/); uvicorn – ustawienia, `--no-access-log` (https://www.uvicorn.org/settings/); Docker Hub – oficjalny obraz `python` (https://hub.docker.com/_/python).
- **Status:** przyjęte (sprawdzone 20.12.2026: obraz zbudowany lokalnie i na serwerze, pakiety zgodne z `requirements.lock`, proces jako użytkownik `api`, migracje przez `migrate`, zapis i duplikat przez API, brak adresów IP w logach, automatyczny start po restarcie maszyny)

## D36. Serwer badania: maszyna wirtualna w CloudFerro, dostęp i zabezpieczenia

- **Decyzja:**
  - System działa na maszynie wirtualnej w chmurze CloudFerro, w regionie WAW4-1 (Polska), w osobnym projekcie przeznaczonym tylko dla badania: Ubuntu 24.04 LTS, typ `eo1.medium` (2 vCPU, 4 GB RAM, 16 GB dysku), publiczny adres IP przypisany przez router projektu. Koszty pokrywają kredyty CloudFerro na koncie autora (nagroda z hackathonu).
  - Do panelu chmury loguje się tylko autor: konto zarejestrowane na autora, logowanie z drugim składnikiem (aplikacja uwierzytelniająca). Przed wysłaniem gry hasło konta zostaje zmienione, a inne osoby korzystające wcześniej z konta dostają osobne logowanie bez dostępu do projektu badania.
  - Zapora chmury (grupa zabezpieczeń): ruch przychodzący tylko na porty TCP 22 (SSH) i 443 (HTTPS), z dowolnego adresu; ruch wychodzący bez ograniczeń.
  - SSH wyłącznie z kluczem Ed25519 zabezpieczonym hasłem; logowanie hasłem wyłączone, `root` tylko kluczem (sprawdzone poleceniem `sshd -T`). Praca na serwerze jako użytkownik `eouser` z `sudo`, należący do grupy `docker`.
  - Automatyczne instalowanie poprawek bezpieczeństwa Ubuntu (`unattended-upgrades`, włączone ręcznie, bo w obrazie dostawcy było wyłączone). Docker Engine z oficjalnego repozytorium Dockera (wersja 29.10.2; wymaganie D23: co najmniej 28.3.3), aktualizowany ręcznie.
  - API łączy się z bazą jako rola `telemetry_api` z uprawnieniami: `CONNECT` do bazy, `USAGE` na schemacie `public`, `INSERT` na `raw_events` i `SELECT` tylko kolumny `event_id` (D23, D28). Hasła ról bazy są losowe, inne niż lokalne, generowane bezpośrednio do pliku `.env` na serwerze (prawa odczytu tylko dla właściciela) i nigdzie poza nim nie zapisywane.
- **Uzasadnienie:**
  - Dane pozostają w Polsce, u dostawcy z UE (D5); kredyty pokrywają koszt całego badania. Osobny projekt oddziela maszynę, sieć i zaporę od innych projektów na tym samym koncie.
  - Panel chmury daje pełną kontrolę nad maszyną i jej dyskiem (usunięcie, kopia dysku, zmiana zapory), więc dostęp do niego musi mieć tylko administrator danych; zabezpieczenia na samej maszynie nie chronią przed kimś zalogowanym do panelu (RODO, art. 32).
  - Zapora działa poza maszyną, niezależnie od jej konfiguracji: port otwarty przez pomyłkę na maszynie nie jest dostępny z internetu. Port 80 nie jest potrzebny (certyfikat pobierany przez port 443), a port bazy nigdy nie jest otwierany (D23).
  - SSH jest dostępny z dowolnego adresu, bo adres autora się zmienia (także w czasie wyjazdu); przy logowaniu wyłącznie kluczem zgadywanie haseł przez boty nic nie daje.
  - Badanie trwa także wtedy, gdy autor nie może reagować, więc poprawki bezpieczeństwa systemu instalują się bez jego udziału.
  - Przy błędzie w API lub w jego zależnościach rola `telemetry_api` pozwala najwyżej dopisać zdarzenia, co i tak może zrobić każdy przez API (D4); nie pozwala odczytać danych graczy, usunąć wierszy ani zmienić tabel (sprawdzone na serwerze).
  - Hasła generowane prosto do pliku nie pojawiają się na ekranie, w historii poleceń ani w innych miejscach; administrator wchodzi do bazy poleceniem `docker compose exec`, bez hasła (D23).
- **Wady przyjętego rozwiązania:**
  - Dysk maszyny nie jest osobnym wolumenem: usunięcie maszyny usuwa dane. Chronią przed tym kopie zapasowe bazy na osobnym wolumenie (D40).
  - Port 22 jest otwarty dla całego internetu, więc usługę SSH widzą boty; chroni ją wyłącznie logowanie kluczem.
  - Automatyczne poprawki nie restartują maszyny (poprawki jądra działają po ręcznym restarcie), a Docker wymaga ręcznej aktualizacji.
  - Rola `telemetry_api` może policzyć wiersze i odczytać `event_id` (losowe identyfikatory zdarzeń, bez powiązania z graczem); to skutek uprawnienia wymaganego przez `ON CONFLICT` (D28).
  - Jedna maszyna u jednego dostawcy, bez rezerwy: przy awarii API jest niedostępne do czasu naprawy; krótkie przerwy łagodzi ponawianie w grze (D34).
- **Rozważane alternatywy:**
  - serwer VPS u innego dostawcy na osobnym koncie autora, np. OVHcloud (serwer w Polsce, codzienna kopia zapasowa w cenie) (odrzucone: dodatkowy koszt; po rozdzieleniu dostępu konto CloudFerro spełnia te same wymagania);
  - projekt współdzielony na koncie używanym przez kilka osób (odrzucone: inne osoby miałyby dostęp do maszyny i jej dysku, a więc do danych uczestników);
  - SSH dostępny tylko z adresu autora (odrzucone: zmienny adres i wyjazd autora groziłyby utratą dostępu);
  - gotowa grupa zabezpieczeń dostawcy `allow_ping_ssh_icmp_rdp` (odrzucone: otwiera także port RDP 3389, zbędny na serwerze z Linuksem);
  - dysk jako osobny wolumen (odrzucone na razie: więcej konfiguracji; chroni przed usunięciem maszyny, ale nie zastępuje kopii zapasowych);
  - API łączące się z bazą jako administrator (odrzucone: D23).
- **Źródła:** CloudFerro – tworzenie maszyny z Linuksem w Horizon (https://docs.cloudferro.com/en/latest/cloud/How-to-create-a-Linux-VM-and-access-it-from-Windows-desktop-on-CloudFerro-Cloud.html); CloudFerro – sieć z routerem w Horizon (https://docs.cloudferro.com/en/latest/networking/How-to-create-a-network-with-router-in-Horizon-Dashboard-on-CloudFerro-Cloud.html); Docker – instalacja Docker Engine na Ubuntu (https://docs.docker.com/engine/install/ubuntu/); PostgreSQL 18 – GRANT (https://www.postgresql.org/docs/18/sql-grant.html); Rozporządzenie (UE) 2016/679 (RODO), art. 32.
- **Status:** przyjęte (sprawdzone na serwerze 20.12.2026: SSH tylko z kluczem, automatyczne poprawki, zapis i duplikat przez API, brak odczytu danych graczy przez rolę API, automatyczny start po restarcie maszyny; zmiana hasła konta i osobne logowanie innych osób – przed wysłaniem gry)

## D37. Koniec badania: data w grze, po której telemetria się wyłącza, i ochrona po stronie serwera

- **Decyzja:**
  - Zbieranie danych kończy się z końcem 10 stycznia 2027 r. (północ czasu polskiego). Datę zawiera ustawienie `telemetry/study_end` w `project.godot`: `2027-01-10T23:00:00` w UTC, jedna wartość dla wszystkich buildów.
  - `Telemetry.gd` porównuje datę z zegarem komputera raz, przy uruchomieniu gry (`_is_study_open()`). Po tej dacie telemetria się nie włącza: zdarzenia nie są zapisywane ani wysyłane, a `player_id` nie powstaje. Sama gra działa bez zmian.
  - Brak daty albo niepoprawna data także wyłącza telemetrię, z komunikatem błędu.
  - Po dacie końca API na serwerze zostaje wyłączone, a w analizie liczą się tylko zdarzenia odebrane przed tą datą (`received_at`); zdarzenia odebrane później są usuwane.
  - Domena zostaje u autora po badaniu, a wpis DNS jest usuwany przed zwolnieniem adresu IP serwera.
- **Uzasadnienie:**
  - Bez daty końca każda kopia gry wysyłałaby dane przy każdym uruchomieniu, także długo po obronie, a po wyłączeniu serwera ponawiałaby próby bez końca co 30 s (D34). Dane zebrane po badaniu nie służyłyby celowi podanemu uczestnikom (RODO, art. 5 ust. 1 lit. b i c).
  - Data w grze działa bez serwera i jest znana przed wysłaniem gry, więc klauzula informacyjna podaje ten sam termin.
  - Jedna wartość bez nadpisań feature tagami (D30) nie może zostać pominięta przy eksporcie.
  - Przy błędzie w ustawieniu lepiej stracić dane niż wysyłać je bez terminu; pomyłkę widać przy pierwszym uruchomieniu i w teście całości przed wysłaniem gry.
  - Analiza danych zaczyna się 11 stycznia, więc termin nie może być późniejszy. Uczestnicy mają na grę ponad dwa tygodnie, a przy wysłaniu gry dopiero na początku stycznia – ok. tygodnia.
  - Data w grze nie jest zabezpieczeniem, bo klient jest publiczny (D4). Przed danymi wysłanymi mimo końca badania chronią warstwy po stronie serwera; samo wyłączenie API wystarcza, bo baza nie jest dostępna z internetu (D23, D35).
- **Wady przyjętego rozwiązania:**
  - Datę można obejść: cofnąć zegar komputera, nadpisać ustawienie plikiem `override.cfg` obok gry albo zmodyfikować grę.
  - Źle ustawiony zegar w komputerze uczestnika może wyłączyć telemetrię za wcześnie albo za późno.
  - Gra uruchomiona przed północą wysyła zdarzenia aż do zamknięcia; zdarzenia odebrane po terminie są usuwane po stronie serwera.
  - Przedłużenie badania wymaga nowego buildu i zmiany klauzuli.
- **Rozważane alternatywy:**
  - odpowiedź serwera „koniec badania” (np. kod 410), po której gra przestaje wysyłać (zaleta: termin można zmienić bez nowego buildu; odrzucone: serwer i domena musiałyby działać po badaniu, a gra i tak wysyłałaby pierwsze zdarzenie);
  - sprawdzanie daty także przy każdym zdarzeniu (odrzucone: więcej kodu i testów dla sesji trwających o północy, które i tak odcina serwer);
  - samo wyłączenie serwera, bez daty w grze (odrzucone: kopie gry ponawiałyby próby bez końca, a po wygaśnięciu domeny mogłyby wysyłać dane do obcej osoby, D31);
  - osobna data dla buildu badawczego przez feature tag (odrzucone: brak nadpisania przy eksporcie byłby łatwy do przeoczenia).
- **Źródła:** dokumentacja Godot 4.4: `Time` (https://docs.godotengine.org/en/4.4/classes/class_time.html), `ProjectSettings`, w tym plik `override.cfg` (https://docs.godotengine.org/en/4.4/classes/class_projectsettings.html); RFC 9110 – HTTP Semantics, sekcja 15.5.11 (410) (https://www.rfc-editor.org/rfc/rfc9110.html); Rozporządzenie (UE) 2016/679 (RODO), art. 5 ust. 1 lit. b i c.
- **Status:** przyjęte (część w grze sprawdzona 21.12.2026: data przyszła, przeszła i niepoprawna; wyłączenie API, usunięcie późniejszych zdarzeń i wpis DNS – po zakończeniu badania)

## D38. Administrator danych, zgody uczestników i klauzula informacyjna

- **Decyzja:**
  - Administratorem danych uczestników jest autor pracy, jako osoba prywatna. Badanie nie jest projektem AGH i nie wymaga zgłoszenia do uczelnianego rejestru czynności przetwarzania.
  - Dane z gry są traktowane ostrożnościowo jak dane osobowe, chociaż ich status nie jest pewny.
  - Podstawą przetwarzania jest zgoda uczestnika (RODO, art. 6 ust. 1 lit. a). Przed otrzymaniem gry każdy uczestnik składa w jednej wiadomości dwa osobne oświadczenia: zgodę na udział w badaniu (z potwierdzeniem ukończenia 18 lat) i zgodę na przetwarzanie danych z gry.
  - Każdy uczestnik dostaje przed grą klauzulę informacyjną tej samej treści, obejmującą punkty z art. 13 RODO.
  - Surowe dane i ich kopie zapasowe są usuwane najpóźniej 30 kwietnia 2027 r. W pracy zostają tylko zbiorcze wyniki i mapy, bez informacji pozwalających rozpoznać uczestnika.
  - Żądania dotyczące danych (dostęp, usunięcie) są obsługiwane na podstawie `player_id`, który uczestnik odczytuje z pliku `telemetry.cfg` na swoim komputerze; klauzula podaje ścieżkę do tego pliku.
  - Umowa powierzenia przetwarzania danych z dostawcą serwera (D36) nie jest zawierana.
- **Uzasadnienie:**
  - Autor sam ustala cel badania, zakres danych i sposób ich przechowywania, a to według art. 4 pkt 7 RODO określa administratora. Do takiego wniosku skłania się też Inspektor Ochrony Danych AGH, przy założeniu, że badanie jest własną inicjatywą autora.
  - To, czy zdarzenia z losowym identyfikatorem są danymi osobowymi, zależy od realnej możliwości powiązania ich z osobą. Autor zna uczestników i w pojedynczych przypadkach mógłby to zrobić (np. gdy uczestnik napisze, kiedy grał i z jakim wynikiem), więc ostrożniejsze jest stosowanie zasad RODO. Koszt tej ostrożności jest mały: krótka klauzula i dwie zgody.
  - Dostawca serwera nie zna uczestników i nie ma jak ich rozpoznać; w odpowiedzi na pytanie autora uznał, że nie są to dane osobowe i umowa powierzenia nie jest wymagana. Podobnie orzekł Trybunał Sprawiedliwości UE: dane spseudonimizowane nie muszą być danymi osobowymi dla każdego podmiotu (C-413/23 P).
  - Oddzielenie zgody na udział od zgody na przetwarzanie danych zalecił Inspektor Ochrony Danych AGH.
  - Termin usunięcia to ok. trzy miesiące po ostatnim możliwym terminie obrony, z zapasem na poprawki i ponowne sprawdzenie wyników.
- **Wady przyjętego rozwiązania:**
  - Brak umowy powierzenia opiera się na pisemnym stanowisku dostawcy serwera i ocenie autora. Przy innej ocenie statusu danych trzeba byłoby zawrzeć taką umowę (art. 28 RODO) albo zmienić dostawcę; zabezpieczenia danych (D36) pozostają takie same.
  - Zgodę można wycofać w każdej chwili, więc część danych może wypaść z analizy.
  - Bez pliku `telemetry.cfg` (np. po jego usunięciu) nie da się wskazać danych konkretnego uczestnika.
- **Rozważane alternatywy:**
  - uznanie danych za anonimowe i rezygnacja z klauzuli i zgód (odrzucone: status danych jest niepewny, a uczestnicy powinni wiedzieć, co wysyła gra);
  - prawnie uzasadniony interes jako podstawa (art. 6 ust. 1 lit. f) (odrzucone: wymaga oceny i uzasadnienia równowagi interesów; przy bezpośrednim kontakcie z każdym uczestnikiem zgoda jest prostsza i czytelniejsza);
  - jedna wspólna zgoda „zgadzam się” (odrzucone: łączy dwie różne zgody);
  - serwer u dostawcy z umową powierzenia w regulaminie, np. OVHcloud (odrzucone: dodatkowy koszt i ponowna konfiguracja serwera; do rozważenia ponownie, gdyby umowa okazała się konieczna – adres API w grze to własna domena, więc zmiana serwera nie wymaga nowego buildu).
- **Źródła:** Rozporządzenie (UE) 2016/679 (RODO), art. 4 pkt 1, 5 i 7, art. 6 ust. 1, art. 7, 13, 17 i 28; wyrok Trybunału Sprawiedliwości UE z 4 września 2025 r., C-413/23 P (https://eur-lex.europa.eu/eli/C/2025/5551/oj); konsultacja z Inspektorem Ochrony Danych AGH (21.12.2026).
- **Status:** przyjęte (klauzula gotowa 21.12.2026; skrzynka e-mail badania w domenie projektu działa od 22.12.2026)

## D39. Dostęp do API z internetu: własna domena, Traefik, HTTPS i limity

- **Decyzja:**
  - API jest dostępne pod adresem `https://api.escapefromthefactory.pl` (własna domena autora). Ten adres jest wpisany w build badawczy.
  - Jedyną usługą widoczną z internetu jest serwer pośredniczący Traefik (`compose.server.yaml`, wersja 3.8.3) na porcie 443. API i baza nadal są dostępne tylko wewnątrz serwera (D23, D35).
  - Certyfikat HTTPS wystawia i odnawia automatycznie Let's Encrypt (sprawdzenie domeny przez port 443, więc port 80 pozostaje zamknięty).
  - Traefik przepuszcza tylko ścieżki `/events`, `/ready` i `/health`; pozostałe adresy, w tym dokumentacja API `/docs`, dają 404.
  - Limity: 20 żądań na sekundę na adres IP z zapasem 200 żądań (nadmiar: 429) i 10 kB na żądanie (większe: 413).
  - Adresy IP uczestników nie są zapisywane: dziennik żądań Traefika jest wyłączony, a poziom logowania to `ERROR`. Adres IP jest używany tylko w pamięci, do liczenia limitu.
  - Reguły są w pliku `traefik/dynamic.yaml`, bez dostępu Traefika do gniazda Dockera.
- **Uzasadnienie:**
  - Własna domena oddziela grę od serwera: przeniesienie systemu na inną maszynę wymaga tylko zmiany wpisu DNS, bez nowego buildu.
  - Szyfrowanie chroni identyfikatory i zdarzenia w drodze między graczem a serwerem (RODO, art. 32).
  - Traefik ma w jednym programie automatyczne certyfikaty i wbudowane limity, a konfiguracja mieści się w repozytorium.
  - Dostęp do gniazda Dockera dawałby programowi widocznemu z internetu kontrolę nad całym serwerem; przy jednej usłudze reguły w pliku wystarczają.
  - Limit żądań jest wyższy niż możliwości jednego gracza: gra wysyła zdarzenia pojedynczo i czeka na odpowiedź. Próba symulująca powrót serwera po awarii (20 graczy, każdy z zaległymi zdarzeniami): wszystkie zdarzenia zapisane. Przy pierwotnie rozważanym limicie 5 żądań na sekundę też nic nie ginęło, ale zaległości schodziły wolniej, co zwiększa ryzyko, że gracz zamknie grę przed ich wysłaniem (D34).
  - Największe poprawne zdarzenie ma ok. 0,5 kB, więc limit 10 kB odcina tylko żądania spoza gry.
- **Wady przyjętego rozwiązania:**
  - Limit nie zatrzymuje fałszywych zdarzeń, tylko ich tempo (D4): z jednego adresu można wysłać ok. 400 MB danych dziennie. Potrzebny jest codzienny podgląd liczby zdarzeń.
  - Brak dziennika żądań utrudnia ustalenie przyczyny problemu u konkretnego gracza; zostają kody odpowiedzi w logu gry i dane w bazie.
  - Serwer pośredniczący to dodatkowy element, który może ulec awarii (automatyczny restart, D35).
  - Domena kosztuje i musi pozostać u autora po badaniu (D37).
- **Rozważane alternatywy:**
  - Caddy (zaleta: najprostsza konfiguracja i automatyczne certyfikaty; odrzucone: limit żądań wymaga dodatkowego modułu i własnej kompilacji programu);
  - nginx z certbotem (zaleta: bardzo popularny, ma wbudowane limity; odrzucone: certyfikaty obsługuje osobny program, więcej elementów do skonfigurowania i pilnowania);
  - uvicorn z certyfikatem, bez serwera pośredniczącego (odrzucone: brak limitów i automatycznego odnawiania certyfikatu);
  - darmowa subdomena albo sam adres IP (odrzucone: zależność od cudzej domeny, a przy adresie IP każda zmiana serwera wymaga nowego buildu);
  - etykiety w Compose zamiast pliku z regułami (odrzucone: wymagają dostępu do gniazda Dockera);
  - token dostępu w buildzie (odrzucone: gra jest publiczna, więc token da się z niej odczytać; nie jest zabezpieczeniem, D4).
- **Źródła:** dokumentacja Traefik: certyfikaty ACME (https://doc.traefik.io/traefik/reference/install-configuration/tls/certificate-resolvers/acme/), limit żądań (https://doc.traefik.io/traefik/reference/routing-configuration/http/middlewares/ratelimit/), limit rozmiaru (https://doc.traefik.io/traefik/reference/routing-configuration/http/middlewares/buffering/), logi (https://doc.traefik.io/traefik/reference/install-configuration/observability/logs-and-accesslogs/); Rozporządzenie (UE) 2016/679 (RODO), art. 32.
- **Status:** przyjęte (konfiguracja sprawdzona 21.12.2026 poza serwerem: wystawienie certyfikatu przez testowy serwer ACME, dozwolone adresy, limity, brak adresów IP w logach, wysyłka zdarzeń z klienta gry przez HTTPS; uruchomione na serwerze 22.12.2026: certyfikat produkcyjny Let's Encrypt po próbie z testowym serwerem ACME, z internetu odpowiada `/ready`, a `/docs` zwraca 404)

## D40. Kopie zapasowe bazy: codziennie na osobnym dysku i ręcznie na komputerze autora

- **Decyzja:**
  - Skrypt `scripts/backup.sh` codziennie o 3:15 UTC (cron) zapisuje kopię całej bazy (`pg_dump`, format skompresowany) na osobnym wolumenie w tym samym projekcie CloudFerro (5 GB, `/mnt/telemetry-backup`).
  - Po zapisaniu skrypt czyta kopię w całości, żeby wykryć uszkodzony plik. Kopie starsze niż 7 dni są usuwane, ale tylko po udanym wykonaniu nowej.
  - Jeśli wolumen nie jest podłączony, skrypt kończy się błędem, zamiast zapisać kopię na dysku z bazą.
  - Autor dodatkowo pobiera kopię na swój komputer: przed wyjazdem, po powrocie i na koniec badania.
  - Do plików ma dostęp tylko użytkownik serwera, który je tworzy (i administrator).
- **Uzasadnienie:**
  - Baza leży na dysku maszyny, więc usunięcie maszyny usuwa dane (D36). Osobny wolumen istnieje niezależnie od niej i można go podłączyć do innej.
  - Badania nie da się powtórzyć, a w jego trakcie autor przez kilka dni nie może reagować, więc kopie muszą powstawać bez jego udziału.
  - Możliwość szybkiego odtworzenia danych jest jednym z wymagań bezpieczeństwa (RODO, art. 32 ust. 1 lit. c).
  - Krótki okres przechowywania sprawia, że dane usunięte na żądanie uczestnika (D38) znikają także z kopii na serwerze najpóźniej po ok. tygodniu.
  - `pg_dump` uruchamiany w kontenerze bazy ma tę samą wersję co serwer i nie wymaga hasła.
- **Wady przyjętego rozwiązania:**
  - Przy awarii można stracić zdarzenia z ostatniej doby.
  - Wolumen jest na tym samym koncie i w tym samym regionie co maszyna; przed ich utratą chroni tylko kopia na komputerze autora, wykonywana ręcznie.
  - Kopie na serwerze są chronione tak samo jak sama baza (dostęp do konta w chmurze i do serwera, D36). Słabiej chroniona jest kopia pobrana na komputer autora, dlatego jest przechowywana w archiwum szyfrowanym hasłem.
  - Nieudana kopia nie wysyła powiadomienia, wynik trzeba sprawdzać w logu.
  - Po żądaniu usunięcia danych trzeba pamiętać także o kopiach pobranych na komputer.
- **Rozważane alternatywy:**
  - kopie tylko na dysku maszyny (odrzucone: znikają razem z bazą);
  - magazyn obiektowy S3 u tego samego dostawcy (odrzucone: klucz dostępu na serwerze i dodatkowy program, a lokalizacja i konto te same);
  - wyłącznie ręczne pobieranie kopii (odrzucone: nie działa w czasie nieobecności autora);
  - migawki całej maszyny (odrzucone: obejmują także system i hasła, a odtworzenie samej bazy w innym miejscu jest trudniejsze);
  - ciągłe archiwizowanie zmian (WAL) (zaleta: niemal bez utraty danych; odrzucone: znacznie więcej konfiguracji niż wymaga krótkie badanie).
- **Źródła:** PostgreSQL 18 – pg_dump (https://www.postgresql.org/docs/18/app-pgdump.html), pg_restore (https://www.postgresql.org/docs/18/app-pgrestore.html); CloudFerro – dołączanie wolumenu (https://docs.cloudferro.com/en/latest/datavolume/How-to-attach-a-volume-to-VM-less-than-2TB-on-Linux-on-CloudFerro-Cloud.html); Rozporządzenie (UE) 2016/679 (RODO), art. 32 ust. 1 lit. c.
- **Status:** przyjęte (kopia i odtworzenie do osobnej bazy sprawdzone na serwerze 21.12.2026; pierwsza kopia przez cron wykonana 22.12.2026, a po restarcie maszyny dysk z kopiami i cron działają; 28.12.2026 kopia pobrana na komputer autora i zaszyfrowana, archiwum sprawdzone)

## D41. Powiadomienia o niedostępności API: zewnętrzny monitor

- **Decyzja:**
  - Usługa UptimeRobot (plan darmowy) co 5 minut wysyła żądanie `GET https://api.escapefromthefactory.pl/ready`. Brak odpowiedzi albo kod błędu (np. 503 przy niedostępnej bazie) powoduje powiadomienie autora e-mailem i w aplikacji mobilnej.
  - Monitor sprawdza całą drogę z internetu do bazy: DNS, certyfikat, Traefik, API i połączenie roli API z bazą (`SELECT 1`, D17).
  - Monitor działa przez czas zbierania danych i jest usuwany po wyłączeniu API (D37).
  - Postępowanie po alercie jest spisane w krótkiej instrukcji dla autora (stan usług, logi, uruchomienie, miejsce na dysku).
- **Uzasadnienie:**
  - Przez część badania autor nie może na bieżąco sprawdzać serwera, a gra przechowuje niewysłane zdarzenia tylko w pamięci (D34). Niezauważona awaria oznaczałaby utratę danych z całego jej czasu.
  - Monitor zewnętrzny wykrywa także awarię całej maszyny albo sieci, czego nie zrobi skrypt uruchamiany na tym samym serwerze.
  - Historia przerw w działaniu służy do oceny kompletności zebranych danych.
  - Usługa nie dostaje danych uczestników ani dostępu do serwera, tylko publiczny adres i odpowiedź `{"status":"ok"}`.
- **Wady przyjętego rozwiązania:**
  - Sprawdzanie co 5 minut: krótsze przerwy mogą zostać niezauważone (klient ponawia wysyłanie, D34).
  - `/ready` nie sprawdza zapisu do `raw_events` (np. przy pełnym dysku baza przyjmuje połączenia, ale odrzuca zapis). Uzupełnieniem jest podgląd liczby zdarzeń w trakcie badania i sprawdzenie miejsca na dysku.
  - Monitor nie obejmuje kopii zapasowych (D40).
  - Zależność od zewnętrznej usługi; plan darmowy dopuszcza tylko użytek niekomercyjny.
  - Powiadomienie tylko informuje; w czasie nieobecności autor może nie mieć możliwości reakcji.
- **Rozważane alternatywy:**
  - skrypt na serwerze (cron) wysyłający e-mail (odrzucone: nie powiadomi o awarii całej maszyny i wymaga hasła do poczty na serwerze);
  - samodzielnie utrzymywany monitor, np. Uptime Kuma (odrzucone: kolejna maszyna do utrzymania albo zależność od tej samej);
  - inne usługi zewnętrzne, np. Better Stack, HetrixTools (podobne możliwości, ten sam układ ryzyka);
  - brak monitora i ręczne sprawdzanie (odrzucone: nieobecność autora w trakcie badania).
- **Źródła:** UptimeRobot – plan darmowy (https://uptimerobot.com/free-uptime-monitoring/), cennik (https://uptimerobot.com/pricing/).
- **Status:** przyjęte (monitor działa od 23.12.2026)

## D42. Przetwarzanie danych (ETL): tabele wynikowe, obliczenia w SQL, schemat `analytics`, uruchamianie na serwerze

- **Decyzja:**
  - ETL tworzy cztery tabele wynikowe. Dla każdej ustalono, co oznacza jeden wiersz:
    - `deaths` – jedna śmierć: gracz, sesja, `seq`, czas, odcinek, `x`, `y`, przyczyna, przeszkoda;
    - `sessions` – jedno uruchomienie gry: początek, koniec, czas gry bez pauz, liczba śmierci, odcinek na końcu, sposób zakończenia (ukończenie, wyjście do menu, zamknięcie gry), luki w `seq`;
    - `player_segments` – jeden gracz w jednym odcinku (1–7): dotarcie, przejście, liczba śmierci, czas w odcinku, moneta (zebranie, liczba utrat, zabezpieczenie);
    - `players` – jeden gracz: liczba sesji, najdalszy checkpoint, ukończenie, czas przejścia, suma śmierci, zabezpieczone monety, powrót po rezygnacji, liczniki z `level_completed`.
  - Obliczenia to zapytania SQL w plikach (jeden plik na tabelę), uruchamiane przez skrypt w Pythonie (SQLAlchemy Core, D24) w jednej transakcji. Przekształcenia wykonuje baza po zapisaniu surowych danych, czyli w wariancie ELT.
  - Każde uruchomienie przelicza wszystkie tabele od nowa z całego `raw_events`.
  - Tabele są w osobnym schemacie `analytics`. Tworzy je ETL przy każdym uruchomieniu (usunięcie, utworzenie z jawnymi typami kolumn, wypełnienie) w tej samej transakcji; nie są objęte migracjami Alembic.
  - Na danych z badania ETL działa na serwerze jako jednorazowe zadanie w Compose (`docker compose run --rm etl`, ten sam obraz co API) i jest uruchamiany ręcznie: podgląd w trakcie badania i przeliczenie końcowe po jego zakończeniu (D37).
  - Wizualizacja (technologia do wyboru) również działa na serwerze, bez dostępu z internetu. Wykresy do pracy są pobierane jako pliki graficzne bez identyfikatorów graczy.
  - Kod ETL i testy powstają lokalnie, na danych testowych.
  - ETL łączy się z bazą jako osobna rola z minimalnymi uprawnieniami: odczyt `raw_events`, zarządzanie schematem `analytics` (szczegóły przy wdrożeniu).
- **Uzasadnienie:**
  - Każda analiza z rozdziału wyników (mapa śmierci, trudność odcinków, lejek, punkty rezygnacji, sesje, monety) to proste zapytanie do jednej tabeli. Reguły (sesje, czas bez pauz, czyszczenie) są w jednym miejscu i testowane raz, a z wyniku zbiorczego można przejść do szczegółów.
  - Ustalenie, co oznacza wiersz tabeli, przed wyborem jej kolumn zapobiega mieszaniu poziomów szczegółowości (Kimball).
  - Moneta N leży w odcinku N (D32), więc dane o monetach należą do `player_segments`.
  - SQL nie wymaga nowych bibliotek i jest zgodny z D24. Funkcje okna PostgreSQL liczą czas między zdarzeniami sesji, luki w `seq` i serie śmierci. Testy korzystają z bazy testowej (D29).
  - Wyniki są wyprowadzane z niezmiennych danych surowych (D27). Poprawka błędu wymaga tylko ponownego uruchomienia, a dane usunięte na żądanie uczestnika (D38) znikają z wyników przy następnym przeliczeniu. Przy kilkudziesięciu tysiącach zdarzeń przeliczenie trwa sekundy.
  - Osobny schemat oddziela warstwę surową od wyników; rola API nie ma do niego dostępu.
  - Kolumny wyników często zmieniają się w trakcie pracy nad ETL, a wyniki w całości wynikają z `raw_events`, więc migracje nie są potrzebne. Zmiany struktury tabel w PostgreSQL są częścią transakcji, więc wyniki nigdy nie są przeliczone tylko częściowo.
  - Dane uczestników pozostają tam, gdzie wskazuje klauzula (D38): na serwerze i w kopiach (D40). Wszystkie części systemu poza grą działają na serwerze.
  - Wyniki nie są potrzebne na bieżąco, a zbieranie danych trwa krótko, więc wystarcza uruchamianie ręczne.
- **Wady przyjętego rozwiązania:**
  - Cztery tabele do napisania i przetestowania. Część wartości się powtarza (liczba śmierci w trzech tabelach), choć liczy je jedno uruchomienie z tych samych danych.
  - Najbardziej złożona logika (czas gry przypisany do odcinków) jest w SQL trudniejsza do czytania. Możliwe uproszczenie: liczba zdarzeń `heartbeat` w odcinku razy 15 s.
  - Schemat wyników nie ma historii w migracjach, tylko w historii plików `.sql`.
  - Zmiany na serwerze w trakcie badania: przebudowa obrazu oznacza krótką przerwę API, którą klient przeczekuje (D34). Praca na serwerze jest wolniejsza niż lokalnie.
  - Wyniki są aktualne na chwilę ostatniego uruchomienia.
- **Uwaga:**
  - W pracy element nazywany jest ETL, jak ogólna nazwa potoku; ściśle jest to wariant ELT.
  - Definicje (koniec sesji, czas gry bez pauz, kolejne przejścia gry, reguła rage quit, kontrola wiarygodności) – osobna decyzja.
- **Rozważane alternatywy:**
  - jedna tabela na każdy wykres (odrzucone: każda zmiana wykresu to zmiana ETL, brak szczegółów);
  - tylko oczyszczone zdarzenia, a sesje i podsumowania liczone w każdej analizie (odrzucone: ta sama logika w wielu miejscach, trudniejsze testy);
  - bez tabel wynikowych, obliczenia przy każdym wykresie (odrzucone: brak jednego miejsca na reguły);
  - Python z biblioteką pandas (zalety: wygodny przy złożonej logice, testy bez bazy; odrzucone: nowa, duża zależność, rozbieżności typów między pandas a PostgreSQL, tabele tworzone poza kontrolą schematu);
  - Python bez pandas (odrzucone: znacznie więcej kodu);
  - dbt (odrzucone: nowe narzędzie i konfiguracja przy czterech tabelach);
  - widoki zmaterializowane (odrzucone: każda poprawka logiki wymaga migracji);
  - przeliczanie tylko nowych zdarzeń (odrzucone: trwające sesje i zdarzenia spóźnione po ponowieniach komplikują logikę bez korzyści przy tej skali);
  - wyniki w schemacie `public` z przedrostkiem w nazwie (odrzucone: wymieszane warstwy, uprawnienia dla każdej tabeli osobno);
  - osobna baza danych na wyniki (odrzucone: brak zapytań łączących dwie bazy i wspólnej transakcji);
  - tabele wynikowe tworzone migracjami Alembic (odrzucone: migracja przy każdej zmianie kolumny wyników);
  - ETL na komputerze autora, na kopii bazy (zalety: szybsza praca, serwer bez zmian w trakcie badania; odrzucone: dane uczestników w niezaszyfrowanej bazie poza serwerem);
  - ETL na serwerze, a wizualizacja lokalnie na pobranych wynikach (odrzucone: wyniki zawierają identyfikatory graczy);
  - automatyczne uruchamianie (cron) (odrzucone: przydatne tylko przez krótki czas, dodatkowy element do pilnowania).
- **Źródła:** Kimball Group – ziarno tabeli (https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/grain/); PostgreSQL 18 – funkcje okna (https://www.postgresql.org/docs/18/tutorial-window.html); PostgreSQL 18 – schematy (https://www.postgresql.org/docs/18/ddl-schemas.html); PostgreSQL wiki – transakcyjny DDL (https://wiki.postgresql.org/wiki/Transactional_DDL_in_PostgreSQL:_A_Competitive_Analysis); AWS – ETL a ELT (https://aws.amazon.com/compare/the-difference-between-etl-and-elt/); Docker – `docker compose run` (https://docs.docker.com/reference/cli/docker/compose/run/); Kleppmann M., Riccomini C.: Designing Data-Intensive Applications, wyd. 2 (jak w D27).
- **Status:** przyjęte (27.12.2026; implementacja w toku; definicje i zmiana kolumn `player_segments` w D43)

## D43. Definicje w ETL: sesje, odcinki i gracze

- **Decyzja:**
  - Wspólne zasady:
    - ETL bierze tylko zdarzenia w formacie 2 (D32); starsze zdarzenia deweloperskie są pomijane.
    - Czasy liczone są z `occurred_at` (zegar gracza), a nie z `received_at`, które przesuwa się przy ponownym wysyłaniu (D34).
    - Czas gry bez pauz to suma odstępów między kolejnymi zdarzeniami sesji (w kolejności `seq`), z pominięciem odstępów zaczynających się od `session_started`, `game_paused`, `level_exited` i `level_completed` (menu, pauza, wyjście do menu, ekran końcowy).
    - Podsumowania na graczu (`player_segments`, `players`) obejmują grę do pierwszego `level_completed` gracza: powtórki po ukończeniu są pomijane, a ponowny Start przed ukończeniem jest liczony. Tabele `deaths` i `sessions` zawierają wszystkie zdarzenia.
  - `sessions` (sesja = zdarzenia z jednym `session_id`, nadawanym przez grę):
    - początek i koniec to najwcześniejszy i najpóźniejszy `occurred_at`; do tego czas trwania, czas gry, liczba zdarzeń, luki w `seq` (największy numer minus liczba różnych numerów) i liczba śmierci;
    - sposób zakończenia wynika z ostatniego zdarzenia: `level_completed` – `completed`, `level_exited` – `exited`, `game_paused` – `paused`, `session_started` – `no_level`, każde inne – `interrupted`;
    - odcinek na końcu pochodzi z ostatniego zdarzenia z polem `segment` albo z `checkpoint_reached`, a pozycja na końcu – z ostatniego zdarzenia z pozycją (pozycja dodana względem D42, do mapy punktów rezygnacji).
  - `player_segments` – po jednym wierszu na odcinek 1–7 dla każdego gracza, który wszedł do poziomu, także dla odcinków nieosiągniętych:
    - dotarcie: `checkpoint_reached` z numerem N albo zdarzenie z `segment` = N;
    - śmierci: `player_died` z `segment` = N;
    - czas: odstępy czasu gry przypisane do odcinka, w którym gracz był na początku odstępu (dla zdarzeń bez numeru odcinka – ostatni znany odcinek w sesji);
    - moneta N: zebranie (`coin_picked`), liczba utrat (`coin_lost` z N na liście), zabezpieczenie (`coin_secured` z N na liście);
    - odcinek 0 (przed aktywacją pierwszego checkpointu) liczony jest jako odcinek 1;
    - bez kolumny przejścia odcinka (zmiana względem D42): przejście odcinka N to dotarcie do N + 1, a odcinka 7 – ukończenie gry w `players`.
  - `players` – każdy gracz, także ten, który nie wszedł do poziomu: liczba sesji i sesji z grą, liczba przejść (naciśnięć Start), najdalszy odcinek, ukończenie i moment pierwszego ukończenia, śmierci i czas gry do pierwszego ukończenia, liczba zebranych i zabezpieczonych monet, liczba powrotów po rezygnacji oraz liczniki gry z pierwszego `level_completed` (czas, śmierci, monety).
  - Powrót po rezygnacji: sesja z grą zakończona bez ukończenia, przed pierwszym ukończeniem, po której gracz miał jeszcze sesję z grą. Liczone są wszystkie takie powroty.
- **Uzasadnienie:**
  - Sesję wyznacza identyfikator nadawany przez grę, więc nie trzeba dzielić zdarzeń na sesje według przerw w czasie.
  - Odstępy między zdarzeniami dają czas z dokładnością zegara i pozwalają przypisać go do odcinków. Po awarii gry przepada najwyżej czas od ostatniego zdarzenia, bo `heartbeat` przychodzi co 15 s gry (D32).
  - Gra nie wysyła zdarzenia zamknięcia (D32), więc o sposobie zakończenia mówi ostatnie zdarzenie. Przycisk zamknięcia okna w poziomie włącza pauzę, więc zwykła rezygnacja kończy się `level_exited`.
  - Gra do pierwszego ukończenia opisuje pierwsze zetknięcie z trudnością. Powtórki, np. dla rekordów, dokładałyby efekt nauki do wczesnych odcinków, a pominięcie ponownego Startu przed ukończeniem ucinałoby postęp w lejku i przesuwało punkty rezygnacji.
  - Wiersze także dla odcinków nieosiągniętych sprowadzają lejek do policzenia graczy z dotarciem.
  - Liczniki gry w `players` pozwalają sprawdzić, czy potok nie gubi danych (D32).
  - Liczba powrotów zamiast odpowiedzi tak/nie pokazuje także wielokrotne powroty przy tym samym koszcie.
- **Wady przyjętego rozwiązania:**
  - Czas po ostatnim zdarzeniu przerwanej sesji (do ok. 15 s) nie jest liczony. Utrata `game_paused` zawyża czas gry o długość pauzy, a utrata `game_resumed` zaniża go o najwyżej ok. 15 s; obie sytuacje widać jako luki w `seq`.
  - Zmiana zegara gracza w trakcie sesji fałszuje odstępy (do kontroli wiarygodności).
  - Powtórki po ukończeniu nie są analizowane; dane o nich zostają w `raw_events`.
  - Porównanie liczników gry z wynikami ETL ma sens tylko dla graczy z jednym Startem do pierwszego ukończenia, bo licznik gry liczy od ostatniego Startu.
  - Mapa śmierci z `deaths` obejmuje także powtórki; wykresy do pracy muszą stosować tę samą zasadę co podsumowania (moment pierwszego ukończenia w `players`).
- **Rozważane alternatywy:**
  - czas gry jako liczba zdarzeń `heartbeat` razy 15 s (odrzucone: błąd do 15 s w każdym fragmencie gry);
  - czas gry z timera w `level_completed` (tylko dla graczy, którzy ukończyli; używany do kontroli);
  - sposób zakończenia według całej sesji, np. ukończenie w dowolnym miejscu sesji (odrzucone: pytanie dotyczy końca sesji, a ukończenie jest w `players`);
  - suma wszystkich przejść gracza (odrzucone: powtórki zawyżają liczby we wczesnych odcinkach);
  - tylko pierwsze przejście (odrzucone: ponowny Start zamiast Continue ucina postęp w lejku);
  - osobny wiersz na każde przejście (zaleta: pełny zapis; odrzucone: wybór przejść przenosi się do każdej analizy, większa złożoność);
  - kolumna przejścia odcinka w `player_segments` (odrzucone: powtarza dotarcie do następnego odcinka);
  - powrót po rezygnacji jako tak/nie (odrzucone: nie odróżnia wielokrotnych powrotów).
- **Źródła:** PostgreSQL 18 – funkcje okna (jak w D42); zdarzenie końca gry i długość sesji – Unity Analytics, Hadiji i in. (jak w D32).
- **Status:** przyjęte (27.12.2026; `sessions` zaimplementowane, `player_segments` i `players` w toku)

---

## Do ustalenia

- [x] Baza danych – PostgreSQL (D21), wersja 18.7 w Dockerze (D22)
- [x] Model zdarzeń telemetrii: lista zdarzeń, pola, format – wersja prowizoryczna w szkielecie (koperta i `player_died`, D18), ostateczna przed `v1.0-badanie` (D9) – ostateczny model w D32. Do uwzględnienia:
  - gracze grający raz i gracze wracający (nie wiadomo, jakie będą proporcje),
  - koniec sesji – propozycja: zdarzenia wysyłane od razu, `session_end` przy normalnym wyjściu z gry, heartbeat co 10–15 s z pozycją gracza i bieżącym odcinkiem, koniec sesji wyliczany po stronie serwera po braku zdarzeń; buforowanie zdarzeń do następnej sesji (jak w Unity) mało przydatne przy graczach jednorazowych,
  - postęp jako próby przejścia odcinka (`segment_started` / `segment_completed` / `segment_failed`, wzorzec zdarzeń postępu z GameAnalytics) zamiast osobnych `checkpoint_reached` i `player_died` – do porównania,
  - źródła: Unity Analytics – zdarzenia standardowe (heartbeat, zdarzenie końca gry może nie dotrzeć), GameAnalytics (`session_end`), Hadiji i in. 2014 (długość sesji jako cecha przy przewidywaniu churnu),
  - zdarzenia potrzebne do analizy punktów rezygnacji (koniec sesji, heartbeat, pauza, śmierć z numerem odcinka) zebrać niezależnie od tego, jak głęboka będzie analiza rage quit – po badaniu nie da się ich dozbierać (D9),
  - ewentualne pole z kanałem rekrutacji testera (znajomi / koło naukowe), np. przez osobny link do pobrania gry – pozwoliłoby porównać grupy,
  - numer kolejny zdarzenia w sesji jako pole koperty: pewna kolejność zdarzeń z tej samej klatki (np. śmierć i utrata monet) i możliwość policzenia zdarzeń utraconych po drodze (D30)
- [ ] Omówić z promotorem: jeśli wielu testerów zagra tylko raz, retencja wielodniowa będzie bliska zera – główny nacisk na lejek progresji w obrębie sesji; doprecyzować, co promotor rozumie przez „lejek retencji” (w pierwszym mailu: „lejek retencji graczy (lejek progresji)”)
- [ ] Omówić z promotorem: przy kilkudziesięciu testerach rage quit da się opisać jako studium przypadków z jawną regułą heurystyczną i opisanymi ograniczeniami (bez modelu predykcyjnego) – czy to wystarczy; oczekiwany poziom testów (D29)
- [ ] Krótka ankieta po grze (powód zakończenia gry, poziom frustracji) do sprawdzenia reguły rage quit; powiązanie z danymi przez kod gracza pokazywany w grze (ten sam mechanizm co przy usuwaniu danych, D27); ujęcie w klauzuli – z promotorem
- [x] Rekrutacja testerów: znajomi i Discord koła naukowego AGH Code Industry; zgoda administratorów koła na post; klauzula informacyjna dostępna przed pobraniem gry; koło jako grupa o ponadprzeciętnym doświadczeniu – opisać jako cechę próby – ostatecznie tylko znajomi i osoby przez nich polecone, bez Discorda koła (D33)
- [ ] Notatki z rozdz. 2 i 10 książki Game Analytics (później)
- [ ] Technologia dashboardu
- [x] Hosting backendu na czas zbierania danych od testerów – kandydat: maszyna wirtualna w CloudFerro z docker compose (dane w UE, posiadane kredyty; sprawdzić ich ważność); zasady dostępu do bazy w D23 – CloudFerro, region WAW4-1, osobny projekt tylko dla badania (D36)
- [x] Serwer: port bazy na `127.0.0.1` (dostęp przez tunel SSH) czy bez publikowania portu; kopie zapasowe bazy (D23) – port bazy także na serwerze tylko na `127.0.0.1` (D35); kopie zapasowe – codziennie na osobnym wolumenie (D40)
- [x] Osobna rola bazy dla API bez uprawnień superużytkownika – przed `v1.0-badanie` (D23); potrzebne prawa: `INSERT` na `raw_events` i `SELECT` na kolumnie `event_id` (wymaga tego `ON CONFLICT`, D28) – rola `telemetry_api` (D36)
- [x] Zabezpieczenia API na serwerze: limit liczby żądań (D4) i rozmiaru żądania; wyłączenie zapisu adresów IP w logach uvicorna i serwera pośredniczącego (D5) oraz konfiguracja logów aplikacji; opcjonalny token w buildzie (odsiewa przypadkowy ruch, ale nie jest zabezpieczeniem, D4), np. osobny dla każdego kanału rekrutacji; wyłączenie API po badaniu – uvicorn bez dziennika żądań (D35), limity i logi Traefika, bez tokenu (D39), wyłączenie API po badaniu (D37)
- [ ] Kontrola wiarygodności zdarzeń w ETL (pozycje poza poziomem, czas spoza okresu badania, nieznana wersja gry, nienaturalna liczba zdarzeń) – oznaczanie podejrzanych sesji bez zmian w `raw_events` (D27); codzienny podgląd liczby zdarzeń w trakcie badania; wersja gry jako ustawienie ETL (na serwerze `1.0.0`, w lokalnej bazie deweloperskiej tylko `0.1.0`, więc stały filtr opróżniłby tam wyniki)
- [x] Definicje w ETL (D42): koniec sesji, czas gry bez pauz (także w odcinkach), kolejne przejścia gry przez tego samego gracza, reguła rage quit z progami – definicje w D43; reguła rage quit osobno (punkt niżej)
- [ ] Reguła rage quit z progami (seria śmierci przed końcem sesji) jako kolumna w `sessions` (D43)
- [ ] Model zagrożeń jako fragment pracy: kto i jak może wysyłać fałszywe dane, co jest chronione, czego świadomie nie chronimy (D4)
- [x] Administrator danych w badaniu (ja czy AGH) i klauzula informacyjna dla testerów – z promotorem, ewentualnie z Inspektorem Ochrony Danych AGH (D5) – administratorem jest autor, podstawą zgoda (D38)
- [x] Jak tester może poznać swój identyfikator (`player_id`), żeby zażądać usunięcia swoich danych (RODO, art. 17) – razem z klauzulą (D5, D27); identyfikator jest zapisany w pliku `user://telemetry.cfg` na komputerze testera (D30) – ścieżka do pliku w klauzuli (D38)
- [ ] Narzędzie do bibliografii (wstępnie Mendeley)
- [x] Zamrożenie wszystkich zależności, także pośrednich (lock file), przed `v1.0-badanie` (D11). Generowane pod Linuksa (obraz Dockera), bo zestaw pakietów różni się między Windows a Linuksem (np. `uvloop`, `colorama`). – `requirements.lock` (D35)
- [x] Endpoint gotowości (readiness) sprawdzający bazę – `GET /ready` (D17, D24)
- [ ] Sposób oznaczania kodu tworzonego z AI w repozytorium (Komunikat 3/2026, pkt 6) – na razie prywatny dziennik poza repo; do omówienia z promotorem
- [x] Klient w Godot (`Telemetry.gd`): identyfikatory, czas zdarzeń i konfiguracja (D30), wysyłanie z kolejką i ponawianiem (D31)
- [x] Niezawodność klienta przed `v1.0-badanie` (krok 4b, D31): zapis niewysłanych zdarzeń na dysk z limitem rozmiaru i wieku, wysłanie zaległych przy zamykaniu gry, rosnące opóźnienie ponawiania z górnym limitem, ponawianie także przy 429, 502 i 504, limit długości kolejki, mniej komunikatów w logu (ostrzeżenie przy pierwszej porażce i przy powrocie połączenia) – zakres ograniczony: ponawianie 408, 429, 502, 503 i 504 oraz rosnące opóźnienie z limitem 30 s; bez zapisu na dysk, limitu kolejki, czekania przy zamykaniu gry i zmian w logach (D34)
- [ ] Build dla testerów w ustawieniach projektu (D30): włączona telemetria i adres serwera tylko w eksporcie badawczym (feature tags); na `master` repo gry telemetria włączona tylko w buildach debug (D2, D30)
- [ ] Scenariusz testowy gry przed `v1.0-badanie`: każdy typ zdarzenia i każda wartość `cause` przyjęte przez API (D32)
- [x] Data końca badania wpisana w build `v1.0-badanie` (po niej telemetria się wyłącza) i nieoddawanie domeny API przez jakiś czas po badaniu, żeby stare buildy nie wysyłały danych do obcej osoby – razem z klauzulą (D5, D31) – koniec 10 stycznia 2027 r. (D37)
