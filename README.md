# Podstawy Programowania - zarządzanie zależnościami w uv

Ćwiczenia dotyczące zarządzania zależnościami w [uv](https://docs.astral.sh/uv/) (plik `pyproject.toml`, ograniczenia wersji, plik `uv.lock`) z przedmiotu Podstawy Programowania.

## Jak utworzyć własne repozytorium (fork)

Zanim rozpoczniesz rozwiązywanie zadania, musisz utworzyć własną kopię tego projektu na swoim koncie GitHub. Tym razem robisz to przez **fork**. Aby to zrobić, postępuj zgodnie z poniższymi krokami:

1. Upewnij się, że jesteś zalogowany na swoje konto GitHub.
2. Na stronie głównej tego repozytorium (w prawym górnym rogu) znajdź i kliknij przycisk **"Fork"**.
3. W formularzu tworzenia forka:
   * **Owner:** Wybierz swoje konto studenta.
   * **Repository name:** Nazwij swoje repozytorium zgodnie z następującym szablonem `grupa-nralbumu-Nazwisko-Imie-uv` (np. `INF-1-12-26-27Z-12345-Sikora-Mateusz-uv`).
   * **Copy the `main` branch only:** zostaw zaznaczone.
4. Kliknij przycisk **"Create fork"**.
5. GitHub utworzy na Twoim koncie kopię repozytorium **razem z historią commitów** i powiązaniem z oryginałem (pod nazwą zobaczysz `forked from ...`). Fork publicznego repozytorium jest publiczny.
6. W swoim forku wejdź w zakładkę **Actions** i kliknij **"I understand my workflows, go ahead and enable them"**. GitHub domyślnie wyłącza workflowy w forkach, a bez tego CI nie ruszy.
7. Otwórz terminal, sklonuj **swój fork** na dysk (`git clone <link-do-twojego-forka>`) i przejdź do instrukcji poniżej.

## Jaki jest cel

Program `src/main.py` korzysta z **11 bibliotek zewnętrznych** (`requests`, `pydantic`, `numpy`,
`pandas`, `rich`, `click`, `PyYAML`, `Jinja2`, `python-dateutil`, `tabulate`, `colorama`).
Twoim zadaniem jest dodać je do projektu poleceniem **`uv add`**. Każda z nich ma być
opisana **innym ograniczeniem wersji**. uv zapisze je w liście `dependencies` w sekcji `[project]`
pliku `pyproject.toml`, a dokładne wersje w pliku **`uv.lock`**. Oba pliki wysyłasz do repozytorium.

Testy w `tests/test_pyproject.py` opisują, jak plik ma wyglądać. To one są specyfikacją.

Metoda pracy (TDD - Test Driven Development):

1. Otwierasz `pyproject.toml` i czytasz opis zadania w komentarzach nad listą `dependencies`. Każdy punkt mówi, **którego operatora** użyć i **w jaką wersję** mniej więcej celować (linie `hint:`).
2. Dla każdego punktu wykonujesz jedno polecenie `uv add "pakiet<ograniczenie>"`.
3. Uruchamiasz testy i sprawdzasz, czy są zielone.
4. Powtarzasz, aż wszystkie testy przechodzą.

Listy `dependencies` **nie edytujesz ręcznie**. Robi to za Ciebie `uv add`.

Potrzebujesz **aktualnej wersji uv** (na starszych może brakować np. opcji `uv add --raw`). Pythona 3.12, 3.13 lub 3.14 uv znajdzie na komputerze,
a jeśli go nie ma, **sam go pobierze**. CI działa na wszystkich trzech wersjach.

## Struktura repozytorium

| Plik | Co zawiera |
|---|---|
| `pyproject.toml` | konfiguracja projektu z opisem 11 punktów i podpowiedziami; `uv add` zapisuje w nim **Twoje rozwiązanie** (lista `dependencies` w sekcji `[project]`) |
| `uv.lock` | dokładne wersje wszystkich pakietów (także zależności zależności); **tworzy go i aktualizuje `uv add`** |
| `src/main.py` | program, który używa wszystkich 11 bibliotek |
| `tests/test_pyproject.py` | testy sprawdzające Twój `pyproject.toml` |
| `.github/workflows/uv.yml` | CI uruchamiające testy, `uv sync` i program |

Pozostałych sekcji `pyproject.toml` **nie zmieniaj**:

* `[project]` - nazwa, wersja i `requires-python = ">=3.12,<3.15"`. uv rozwiązuje zależności dla **wszystkich** tych wersji Pythona naraz (tzw. *universal lock*), więc wybrana wersja pakietu musi działać na 3.12, 3.13 i 3.14.
* `[dependency-groups]` z grupą `dev` - osobna **grupa** narzędzi potrzebnych tylko programiście (`pytest`, `packaging`). Nie wlicza się do 11 pakietów. Takie pakiety dodaje się poleceniem `uv add --dev pakiet`.
* `[tool.uv]` z `package = false` - mówi uv, że to nie jest biblioteka do publikowania, tylko projekt, któremu zarządzamy zależnościami (uv nie będzie go budować ani instalować jako pakietu).

## Ograniczenia wersji w uv

uv nie ma własnej składni. Używa **standardu PEP 508 / PEP 440** - dokładnie tego samego, który znasz
z `pip install` i plików `requirements.txt`. Pakiet dodajesz poleceniem `uv add "pakiet<ograniczenie>"`.

| Polecenie | Wpis w `pyproject.toml` | Znaczenie |
|---|---|---|
| `uv add --raw flask` | `"flask"` | dowolna wersja (brak ograniczenia) |
| `uv add "django==5.1.4"` | `"django==5.1.4"` | dokładnie ta wersja |
| `uv add "scipy!=1.14.0"` | `"scipy!=1.14.0"` | każda wersja oprócz tej |
| `uv add "matplotlib<=3.9.2"` | `"matplotlib<=3.9.2"` | ta wersja lub starsza |
| `uv add "httpx>=0.27"` | `"httpx>=0.27"` | ta wersja lub nowsza |
| `uv add "pytest<9"` | `"pytest<9"` | starsza niż ta wersja |
| `uv add "urllib3>2.0"` | `"urllib3>2.0"` | nowsza niż ta wersja |
| `uv add "fastapi~=0.115.0"` | `"fastapi~=0.115.0"` | *compatible release*: zmienia się tylko **ostatnia** liczba (`~=0.115.0` to `>=0.115.0,<0.116`) |
| `uv add "Django~=5.1"` | `"django~=5.1"` | *compatible release* z dwiema liczbami (`~=5.1` to `>=5.1,<6`) |
| `uv add "boto3==1.35.*"` | `"boto3==1.35.*"` | dowolna wersja zaczynająca się od `1.35.` |
| `uv add "certifi>=2024,<2026"` | `"certifi>=2024,<2026"` | łączenie kilku warunków przecinkiem (wszystkie muszą być spełnione) |

> Przykłady w tabeli celowo używają innych pakietów. Wersje w swoim rozwiązaniu dobierz sam według
> podpowiedzi z `pyproject.toml`.

Operator `~=` (*compatible release*) zawsze „zamraża” wszystkie liczby **oprócz ostatniej**, którą
napisałeś. Dlatego liczba segmentów ma znaczenie: `~=3.1` dopuszcza `3.9`, a `~=3.1.0` już nie.

Na co uważać:

* **Zawsze bierz argument w cudzysłów.** Bez niego powłoka potraktuje `<` i `>` jako przekierowanie, a `*` jako znak specjalny.
* **`uv add pakiet` bez ograniczenia** dopisze dolną granicę z najnowszą wersją (np. `"requests>=2.32.5"`). Żeby zapisać pakiet bez żadnego ograniczenia, użyj **`uv add --raw pakiet`**.
* **Pomyłkę poprawisz, wywołując `uv add` jeszcze raz** z nowym ograniczeniem (uv nadpisze wpis). Pakiet usuniesz poleceniem `uv remove pakiet`.
* uv zapisuje nazwy małymi literami (`pyyaml`, `jinja2`) i sortuje listę alfabetycznie. To normalne, testy na to pozwalają.
* Jeśli `uv add` zgłosi błąd (np. `No solution found when resolving dependencies` albo `Because there is no version of ...`), **nic nie zostanie zapisane**. Wybrana wersja nie istnieje albo nie da się jej pogodzić z `requires-python` lub z innymi pakietami. Popraw ją według podpowiedzi i spróbuj ponownie.

Dostępne wersje pakietu sprawdzisz poleceniem:

```bash
uvx pip index versions pandas
```

albo na stronie `https://pypi.org/project/<pakiet>/#history`.

Dokumentacja:

* https://docs.astral.sh/uv/guides/projects/
* https://docs.astral.sh/uv/concepts/projects/dependencies/
* https://packaging.python.org/en/latest/specifications/version-specifiers/

## Przygotowanie środowiska

Wszystkie komendy uruchamiaj **z głównego katalogu repozytorium**.

Zainstaluj uv (jednorazowo, globalnie dla użytkownika) zgodnie z instrukcją w dokumentacji:
https://docs.astral.sh/uv/getting-started/installation/

Sprawdź instalację:

```bash
uv --version                     # powinno pokazać uv 0.x.y
```

**Nie tworzysz** ręcznie `venv`. uv samo zakłada wirtualne środowisko projektu w katalogu `.venv`
i instaluje do niego pakiety (na start są to `pytest` i `packaging` z grupy `dev`, która instaluje się domyślnie):

```bash
uv sync
```

Polecenia uruchamiasz w tym środowisku przez `uv run ...` (np. `uv run pytest`).
Środowisko leży w katalogu `.venv` (przydaje się do wskazania interpretera w IDE). Nie commitujesz go -
jest w `.gitignore`.

## Jak uruchomić testy

### Wszystkie testy naraz

```bash
uv run pytest -v tests
```

### Pojedynczy test

```bash
uv run pytest -v tests/test_pyproject.py::test_01_requests_any_version
uv run pytest -v tests/test_pyproject.py::test_11_colorama_bounds
```

### Testy pasujące do nazwy

```bash
uv run pytest -v tests -k colorama
```

Flaga `-v` (verbose) wypisuje nazwy testów. Bez niej zobaczysz tylko kropki.
Na końcu zawsze pojawi się podsumowanie:

```
27 passed in 0.05s
```

Jeśli test nie przechodzi, przeczytaj komunikat. Mówi, czego brakuje, np.:

```
AssertionError: Package 'requests' is missing from [project].dependencies - add it with `uv add`.
```

## Jak sprawdzić, czy wszystko naprawdę działa

Testy sprawdzają tylko **składnię i operatory**. Każde `uv add` od razu rozwiązuje zależności,
aktualizuje `uv.lock` i instaluje pakiet, więc na koniec wystarczy sprawdzić spójność i uruchomić program:

```bash
uv lock --check                  # sprawdza, czy uv.lock jest aktualny względem pyproject.toml
uv sync --locked                 # instaluje dokładnie to, co jest w uv.lock (np. po sklonowaniu repo)
uv run python src/main.py --name Jan
```

Przydatne polecenia do podglądu:

```bash
uv pip list                      # zainstalowane pakiety i ich wersje
uv tree                          # drzewo zależności (co wciąga np. pandas)
uv tree --outdated               # drzewo z informacją, które pakiety mają nowsze wersje
```

### Po co `uv.lock`?

`pyproject.toml` mówi, **jakie wersje są dopuszczalne** (np. `"click<9"`).
`uv.lock` zapisuje, **które dokładnie wersje zostały wybrane** - dla Twoich 11 pakietów i dla wszystkich
ich zależności (np. `numpy` wciągane przez `pandas`, `markupsafe` przez `Jinja2`), razem z sumami kontrolnymi plików.
Dzięki temu `uv sync` na każdym komputerze i w CI instaluje **identyczny zestaw** pakietów.
Plik `uv.lock` **commitujesz razem z `pyproject.toml`**. Jeśli zacommitujesz tylko jeden z nich,
CI zgłosi, że plik blokady nie zgadza się z `pyproject.toml`.

## Tryb pracy krok po kroku

1. Zainstaluj środowisko: `uv sync`.
2. Uruchom testy: `uv run pytest -v tests`. Prawie wszystkie będą czerwone. To normalne.
3. Wybierz punkt (np. `# 1. requests`), przeczytaj komentarz i dodaj pakiet (np. `uv add --raw requests`).
4. Uruchom testy tego punktu (np. `uv run pytest -v tests -k requests`).
5. Gdy są zielone, zrzuć pracę do Gita i wyślij na GitHub
   (np. `git add pyproject.toml uv.lock && git commit -m "Dodano requests z dowolną wersją" && git push`).
   Rób tak po **każdym** zielonym punkcie.
   Lepiej wiele małych commitów niż jeden duży.
6. Powtarzaj dla kolejnych punktów, aż do `# 11. colorama`.
7. Na koniec puść całość testów (`uv run pytest -v tests`), sprawdź `uv lock --check` i uruchom program.

## CI

Każdy push odpala automatycznie workflow GitHub Actions
(`.github/workflows/uv.yml`) osobno dla Pythona 3.12, 3.13 i 3.14 (kontenery `python:3.X-slim`). Składa się z dwóch kroków:

1. **uv version constraints** - uruchamia testy `pytest -v tests`.
2. **uv sync + run** - instaluje uv, sprawdza `uv lock --check` (czy `uv.lock` istnieje
   i zgadza się z `pyproject.toml`), instaluje biblioteki poleceniem `uv sync --locked --no-dev`
   (bez grupy `dev`) i uruchamia `src/main.py`.
   Startuje tylko wtedy, gdy testy z kroku 1 przeszły na wszystkich wersjach Pythona.

Czerwone CI w trakcie pracy to normalny etap TDD, a nie błąd. Zadanie jest skończone,
gdy **oba kroki są zielone na wszystkich trzech wersjach Pythona**.
