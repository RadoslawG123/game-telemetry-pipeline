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
- **Uzasadnienie:** Minimalna ingerencja w kod gry. Gra działa normalnie bez backendu (np. offline lub dla graczy spoza badania). Gałąź można scalić do `main` wcześniej, przy wyłączonej fladze.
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
- **Status:** przyjęte (klauzula do przygotowania)

## D6. Przetwarzanie wsadowe / near-real-time zamiast streamingu

- **Decyzja:** MVP bez systemów strumieniowych (Kafka itp.). Dashboard odświeżany cyklicznie (sekundy–minuty).
- **Uzasadnienie:** Zatwierdzony temat nie wymaga czasu rzeczywistego, a streaming znacząco komplikuje MVP. Do opisania jako kierunek rozwoju.
- **Status:** przyjęte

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
- **Status:** przyjęte (prowizoryczne do `v1.0-badanie`, D9)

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
- **Status:** przyjęte (do ponownej oceny przy pisaniu `Telemetry.gd`)

## D21. Baza danych: PostgreSQL

- **Decyzja:** Zdarzenia i wyniki ETL są przechowywane w PostgreSQL, uruchamianym w Dockerze (lokalnie i na serwerze).
- **Uzasadnienie:** Z bazy korzysta jednocześnie kilka procesów (API, ETL, dashboard), każdy w osobnym kontenerze (D10), więc baza musi być dostępna przez sieć. Pełny SQL z funkcjami okna przyda się do sesji i lejka, typ `JSONB` do przechowywania surowych zdarzeń, a rozszerzenia (np. PostGIS do analizy przestrzennej) można dodać bez zmiany bazy. Obsługuje zapis pojedynczych zdarzeń (D20). Skala badania (rząd dziesiątek tysięcy zdarzeń) nie była kryterium.
- **Wady przyjętego rozwiązania:** Osobny serwer do uruchomienia i utrzymania, więcej konfiguracji niż przy SQLite. Baza wierszowa, więc przy bardzo dużych ilościach danych analizy są wolniejsze niż w bazach kolumnowych.
- **Rozważane alternatywy:** SQLite (odrzucone: baza w pliku, jeden zapisujący proces naraz, nieprzeznaczona do dostępu przez sieć z wielu kontenerów); MongoDB (odrzucone: elastyczny schemat niepotrzebny przy walidacji Pydantic (D18), lejek i sesje prostsze w SQL); ClickHouse (odrzucone: zalety ujawniają się przy ogromnych ilościach danych, a zalecany zapis paczkami kłóci się z D20); DuckDB (odrzucone jako baza dla API: plik i jeden proces zapisujący; możliwe użycie w analizach lub dashboardzie).
- **Źródła:** SQLite – Appropriate Uses For SQLite (https://www.sqlite.org/whentouse.html); SQLite – SQLite over a network (https://sqlite.org/useovernet.html); ClickHouse – wybór strategii zapisu (https://clickhouse.com/docs/best-practices/selecting-an-insert-strategy); Kleppmann M., Riccomini C.: Designing Data-Intensive Applications, wyd. 2 – rozdział o przechowywaniu danych, OLTP a OLAP (numer rozdziału do sprawdzenia).
- **Status:** przyjęte (wersja PostgreSQL do ustalenia w kroku 3b)

---

## Do ustalenia

- [x] Baza danych – PostgreSQL (D21)
- [ ] Model zdarzeń telemetrii: lista zdarzeń, pola, format – wersja prowizoryczna w szkielecie (koperta i `player_died`, D18), ostateczna przed `v1.0-badanie` (D9). Do uwzględnienia:
  - gracze grający raz i gracze wracający (nie wiadomo, jakie będą proporcje),
  - koniec sesji – propozycja: zdarzenia wysyłane od razu, `session_end` przy normalnym wyjściu z gry, heartbeat co 10–15 s z pozycją gracza i bieżącym odcinkiem, koniec sesji wyliczany po stronie serwera po braku zdarzeń; buforowanie zdarzeń do następnej sesji (jak w Unity) mało przydatne przy graczach jednorazowych,
  - postęp jako próby przejścia odcinka (`segment_started` / `segment_completed` / `segment_failed`, wzorzec zdarzeń postępu z GameAnalytics) zamiast osobnych `checkpoint_reached` i `player_died` – do porównania,
  - źródła: Unity Analytics – zdarzenia standardowe (heartbeat, zdarzenie końca gry może nie dotrzeć), GameAnalytics (`session_end`), Hadiji i in. 2014 (długość sesji jako cecha przy przewidywaniu churnu)
- [ ] Omówić z promotorem: jeśli wielu testerów zagra tylko raz, retencja wielodniowa będzie bliska zera – główny nacisk na lejek progresji w obrębie sesji
- [ ] Notatki z rozdz. 2 i 10 książki Game Analytics (później)
- [ ] Technologia dashboardu
- [ ] Hosting backendu na czas zbierania danych od testerów – kandydat: maszyna wirtualna w CloudFerro z docker compose (dane w UE, posiadane kredyty; sprawdzić ich ważność)
- [ ] Narzędzie do bibliografii (wstępnie Mendeley)
- [ ] Zamrożenie wszystkich zależności, także pośrednich (lock file), przed `v1.0-badanie` (D11). Generowane pod Linuksa (obraz Dockera), bo zestaw pakietów różni się między Windows a Linuksem (np. `uvloop`, `colorama`).
- [ ] Endpoint gotowości (readiness) sprawdzający bazę – przy kroku 3 szkieletu (D17)
- [ ] Sposób oznaczania kodu tworzonego z AI w repozytorium (Komunikat 3/2026, pkt 6) – na razie prywatny dziennik poza repo; do omówienia z promotorem
- [ ] Klient w Godot (`Telemetry.gd`): generator UUID v4 (Godot nie ma wbudowanego), czas w UTC z oznaczeniem strefy (`Z`), pozycja przez `get_tree().current_scene.to_local(...)`, kolejka żądań (D18–D20)
