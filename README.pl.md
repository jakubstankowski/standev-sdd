# standev-sdd

> Spec-driven development dla agentów AI. Mały, z bramkami jakości, zapisany w Twoim repo.

[English version](README.md)

## Instalacja

W katalogu głównym projektu (Claude Code, Codex, Cursor, Copilot):

```bash
npx skills add jakubstankowski/standev-sdd
```

Albo jako plugin:

```text
/plugin marketplace add jakubstankowski/standev-sdd      # Claude Code
/plugin install standev-sdd@standev-sdd
```

```bash
codex plugin marketplace add jakubstankowski/standev-sdd   # Codex
codex plugin add standev-sdd@standev-sdd
```

ChatGPT i Claude.ai: [pobierz `sdd.skill`](https://github.com/jakubstankowski/standev-sdd/releases/latest/download/sdd.skill)
i wgraj go w Skills. Szczegóły dla każdej platformy znajdziesz w sekcji
[Wybierz platformę](#wybierz-platformę).

Potem wklej ticket do `docs/tasks/proj-12/00-raw-task.md` i uruchom `/sdd-spec proj-12`.

---

standev-sdd prowadzi zadanie od surowego ticketu do zmergowanego kodu przez stały
pipeline: specyfikacja, plan i kod, każde z własnym review, a na końcu raport
z dostarczenia. Każdy etap zapisuje plik markdown w folderze zadania, obok poprzednich. Jeśli review nie
przejdzie, następny etap się nie uruchomi. Wcześniej możesz sprawdzić cały PRD i podzielić
go na backlog.

To zestaw [Agent Skills](https://agentskills.io), więc te same pliki działają w Claude
Code, Codex, Cursor, GitHub Copilot, Claude.ai i ChatGPT.

## Jak to działa

```
ticket ─► specyfikacja ─► review ─► plan ─► review ─► [akceptujesz plan]
       ─► implementacja ─► code review w rundach ─► [zgadzasz się na merge]
       ─► raport z dostarczenia ─► merge robisz Ty
```

Agent pisze specyfikację, plan i kod. Każdy z tych trzech kroków sprawdza osobne review,
najlepiej w nowej sesji. Jeśli review nie przejdzie, praca wraca do autora z listą
problemów. Ty podejmujesz dwie decyzje: akceptujesz plan, zanim powstanie kod, i zgadzasz
się na merge konkretnego commita. Skille nigdy nie pushują ani nie mergują. Merge robisz
sam.

Każdy krok możesz uruchomić ręcznie. Możesz też wpisać jedną komendę, `sdd-run`, która
idzie dalej sama i zatrzymuje się tylko wtedy, gdy potrzebna jest Twoja decyzja.

## Co nowego w 0.3

Pełna lista zmian jest w [CHANGELOG](CHANGELOG.md). W skrócie:

- **Review planu.** `sdd-review-plan` sprawdza plan, zanim powstanie kod: czy pokrywa
  specyfikację, czy da się go wykonać w tym kodzie i czy ma testy. Po review akceptujesz
  plan.
- **Implementacja.** `sdd-implement` pisze kod według planu na osobnej gałęzi (domyślnie
  `sdd/{task-id}`) i commituje po kolejnych krokach. Po nieudanym review poprawia tylko
  to, co review wskazało. Na koniec zostawia w `task.md` checkpoint, od którego nowa sesja
  może kontynuować.
- **Code review w rundach.** Review ocenia jeden commit i zapisuje jego SHA. Każde kolejne
  uruchomienie to nowa runda: najpierw sprawdza wcześniejsze blokery, potem to, co się
  zmieniło. Na tym samym commicie uruchamia Twoje checki (`checks` w configu). Czerwony
  check oznacza FAIL.
- **Zgoda na merge dla konkretnego commita.** Jeśli po zgodzie zmieni się kod, zgoda
  przepada i potrzebna jest nowa runda. `sdd-done` nie zamknie zadania, jeśli kod różni się
  od sprawdzonego.
- **`sdd-run`.** Prowadzi zadanie przez wszystkie kroki, odsyła nieudane review do autora
  w ramach budżetu i zatrzymuje się na Twoich decyzjach, blokujących pytaniach albo
  blokerze.
- **Numerowane konwencje.** Reguły w `conventions.md` mają numery `C-1`, `C-2`… i wagę
  `blocker` albo `issue`. Review zapisuje kandydatów na nowe reguły, a `sdd-conventions`
  zamienia ich w reguły, gdy je zaakceptujesz.
- **Wersja w configu.** `sdd_version` w `.sdd/config.yml` mówi, dla której wersji
  ustawione jest repozytorium. Starsze repozytorium aktualizuje `sdd-update`, zobacz
  [Aktualizacja](#aktualizacja).

Stare foldery zadań działają bez zmian.

## Co robi

- **Pyta, zanim napisze.** Etap specyfikacji wypisuje wymagania niejasne, niepełne
  i sprzeczne, a potem czeka na Twoje odpowiedzi. Odpowiedzi trafiają do specyfikacji.
- **Pilnuje każdego kroku.** Gdy review specyfikacji kończy się wynikiem FAIL, planowanie
  jest zablokowane. Code review sprawdza kod względem specyfikacji, planu, konwencji
  projektu i inwariantów.
- **Zostawia Ci dwie decyzje.** Akceptujesz sprawdzony plan przed implementacją i każdy
  sprawdzony commit przed merge. Akceptacja trafia do `task.md` i dotyczy tego planu i tego
  commita: nowy plan albo nowy kod potrzebuje nowej.
- **Ocenia commit, nie gałąź.** Każda runda code review ocenia jeden commit, uruchamia na
  nim Twoje checki i zapisuje jego SHA. Kolejna runda najpierw sprawdza wcześniejsze
  blokery, a po dwóch FAIL z rzędu szuka wspólnej przyczyny. `sdd-done` nie przyjmie
  kodu, który zmienił się po review.
- **Uczy się Twoich konwencji.** Zasady pisania kodu siedzą w
  `.sdd/context/conventions.md` jako numerowane reguły (`C-1`, `C-2`…), każda oznaczona
  jako `blocker` albo `issue`, a review powołuje się na nie po numerze. Gdy review
  wciąż wytyka coś, czego żadna reguła nie opisuje, zapisuje kandydata na konwencję.
  `sdd-conventions` zamienia kandydatów na reguły, które akceptujesz, na osobnej gałęzi.
  Zadanie nigdy nie zmienia reguł, według których ocenia je jego własne review.
- **Zna Twoje inwarianty.** Wpisujesz zasady, których nie wolno złamać: izolację
  tenantów, akceptację przed publikacją, sposób obchodzenia się z sekretami. Każde review
  sprawdza je po kolei, z nazwy. Naruszenie zawsze oznacza FAIL.
- **Śledzi ryzyko.** Zadania, które dotykają pieniędzy, danych klientów albo operacji nie
  do cofnięcia, dostają ryzyko `high`. Każdy kolejny etap przypomina, że przed merge
  musi je przejrzeć człowiek.
- **Trzyma historię w repo.** Foldery zadań leżą tam, gdzie wskażesz (domyślnie
  `docs/tasks`). W pull requeście widać specyfikację, plan i review obok kodu.
- **Pasuje do Twojego trackera.** Pobiera tickety z YouTracka, Jiry, Lineara albo GitHuba
  przez MCP lub CLI. Możesz też wkleić ticket ręcznie.

Nie pisze za Ciebie całego kodu za jednym zamachem i nie zastępuje review człowieka przy
ryzykownych zmianach.

## Pipeline: siedem kroków na zadanie

Tyle wystarczy, w nowym projekcie i w starym. Bez PRD, bez trackera, bez pliku
konfiguracyjnego:

| # | Skill | Czyta | Zapisuje |
|---|---|---|---|
| 1 | `sdd-spec` | `00-raw-task.md` + opcjonalne zrzuty w `ui/` | `02-spec.md` |
| 2 | `sdd-review-spec` | `00` + `02` | `03-spec-review.md` |
| 3 | `sdd-plan` | `02` + `03` | `04-implementation-plan.md` |
| 4 | `sdd-review-plan` | `02` + `03` + `04` | `04-plan-review.md`, potem pyta o akceptację planu |
| 5 | `sdd-implement` | zaakceptowany `04` albo runda review z FAIL | commity na gałęzi taska, checkpoint w `task.md` |
| 6 | `sdd-review-code` | commit na `HEAD` + `02` + `04` | `05-code-review.md`: jedna runda na uruchomienie, z checkami na tym commicie |
| 7 | `sdd-done` | pliki źródłowe + wszystkie artefakty | `06-implementation-done.md` ze scenariuszami testowymi do przeklikania UI |

`sdd-plan` ruszy dopiero wtedy, gdy review specyfikacji nie skończy się wynikiem `FAIL`.
Code review wymaga review planu bez `FAIL` i Twojej akceptacji planu. Raport z dostarczenia
wymaga poprzednich etapów. Dwie decyzje należą tylko do Ciebie: akceptacja planu i zgoda
na merge sprawdzonego commita. Skille o nie pytają i zapisują odpowiedź, ale nigdy nie
decydują same.

### Jedna komenda: `sdd-run`

`sdd-run proj-12` sam przeprowadza zadanie przez te kroki. Każde review odpala w świeżym
subagencie, jeśli Twój agent to umie. Specyfikację, plan albo kod, które nie przeszły
review, odsyła do autora i ponawia w ramach budżetu (`run` w configu). Zatrzymuje się
tylko wtedy, gdy jesteś potrzebny: blokujące pytania, propozycja podziału, akceptacja
planu, zgoda na merge, wyczerpany budżet albo bloker. `sdd-run all` przechodzi przez
wszystkie otwarte zadania w kolejności zależności i zbiera wszystkie zatrzymania w jednym
raporcie.

### Dodatki

Dokładasz je, kiedy się przydają. Siedem kroków działa bez nich.

| Skill | Zapisuje | Kiedy |
|---|---|---|
| `sdd-fetch-tasks` | `00-raw-task.md`, `task.md` | Trzymasz tickety w YouTracku, Jirze, Linearze albo na GitHubie, albo wolisz wkleić ticket, niż pisać plik |
| `sdd-init` | `.sdd/config.yml`, `.sdd/context/*` | Chcesz inny folder na zadania, tracker, inwarianty projektu albo spisane konwencje |
| `sdd-project-review` | `_project/project-review.md` | Nowy projekt zaczyna się od PRD: bramka PASS/FAIL dla całego dokumentu |
| `sdd-task-breakdown` | `_project/task-breakdown.md` | Dzielisz sprawdzony PRD na backlog do wklejenia w trackerze |
| `sdd-archive` | — | Przenosisz skończone zadania do `_archive/` |
| `sdd-conventions` | `.sdd/context/conventions.md`, `.sdd/conventions-log.md` | Spisujesz numerowane zasady kodu z tego, co już jest w kodzie, albo zamieniasz kandydatów z review na zasady, które akceptujesz |
| `sdd-update` | `.sdd/config.yml` | Repozytorium było ustawione starszą wersją standev-sdd |
| `sdd` | każdy z powyższych | Jeden punkt wejścia, który sam wybiera etap. Ten plik wgrywasz do ChatGPT i Claude.ai |

Pełny łańcuch dla projektu, który zaczyna się od PRD:

```
PRD ─► sdd-project-review ─► sdd-task-breakdown ─► tickety ─► sdd-fetch-tasks
    ─► siedem kroków ─► sdd-archive
```

## Aktualizacja

Zaktualizuj skille tą samą komendą, którą je instalowałeś, a potem uruchom `sdd-update`
w repozytorium. Porównuje `sdd_version` z `.sdd/config.yml` z zainstalowanymi skillami,
pokazuje nowe klucze configu i to, co zmienia się dla zadań w toku, a config zapisuje po
Twoim „tak”. Foldery zadań nie wymagają zmian. Skille powinien zaktualizować każdy, kto
pracuje w repozytorium: skill starszy niż `sdd_version` repozytorium zatrzymuje się,
zamiast zmieniać pliki. Co zmieniło się w każdej wersji, jest w [CHANGELOG](CHANGELOG.md).

## Wybierz platformę

| Używasz | Instalacja | Jak wywołać |
|---|---|---|
| Claude Code, Codex, Cursor, Copilot | `npx skills add` | `/sdd-spec PROJ-12` |
| Claude Code (plugin) | marketplace pluginów | `/standev-sdd:sdd-spec PROJ-12` |
| Codex (plugin) | marketplace pluginów | `$sdd-spec PROJ-12` |
| ChatGPT, Claude.ai | wgranie `sdd.skill` | `Użyj sdd, żeby napisać specyfikację tego zadania: …` |

### Dowolny agent kodujący: `npx skills`

W katalogu głównym projektu:

```bash
npx skills add jakubstankowski/standev-sdd
```

Instalator zapyta, do których agentów i które skille zainstalować. Skille trafiają do
projektu bez prefiksu pluginu, więc w Claude Code wywołujesz je jako `/sdd-spec`.

### Claude Code: plugin

W sesji Claude Code:

```text
/plugin marketplace add jakubstankowski/standev-sdd
/plugin install standev-sdd@standev-sdd
/reload-plugins
```

Skille z pluginu mają przed nazwą nazwę pluginu: `/standev-sdd:sdd-spec PROJ-12`. Jeśli
wolisz krótkie `/sdd-spec`, zainstaluj przez `npx skills`.

### Codex: plugin

```bash
codex plugin marketplace add jakubstankowski/standev-sdd
codex plugin add standev-sdd@standev-sdd
```

Rozpocznij nowe zadanie w Codex i wpisz `$sdd-spec PROJ-12` albo napisz zwykłymi
słowami, czego chcesz. Codex sam dobierze skill po opisie.

### ChatGPT i Claude.ai: tryb rozmowy

1. [Pobierz `sdd.skill`](https://github.com/jakubstankowski/standev-sdd/releases/latest/download/sdd.skill).
2. ChatGPT: **Skills** → **Create** → **Upload from your computer** albo otwórz
   [chatgpt.com/skills](https://chatgpt.com/skills). Skille są dostępne w planach
   [wymienionych przez OpenAI](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).
3. Claude.ai: włącz **Code execution and file creation** w **Settings** →
   **Capabilities**, a potem wgraj plik w **Customize** → **Skills**. Szczegóły są
   w [instrukcji Anthropic](https://support.claude.com/en/articles/12512180-use-skills-in-claude).
4. Napisz: `Użyj sdd, żeby napisać specyfikację tego zadania:` i wklej ticket.

Czat nie widzi Twojego repozytorium. W trybie rozmowy skill prosi o wklejenie tego,
czego potrzebuje dany etap: ticketu, wcześniejszych plików, PRD albo diffa do code
review. Każdy plik oddaje jako blok markdown ze ścieżką, pod którą masz go zapisać.
Pełny pipeline na Twoich plikach
uruchomisz w Claude Code albo Codex.

## Szybki start

W dowolnym projekcie z zainstalowanymi skillami wklej treść ticketu do
`docs/tasks/proj-12/00-raw-task.md` i uruchom:

```text
/sdd-spec proj-12
/sdd-review-spec proj-12
/sdd-plan proj-12
/sdd-review-plan proj-12
/sdd-implement proj-12
/sdd-review-code proj-12
/sdd-done proj-12
```

To cały workflow. Bez `.sdd/config.yml` skille używają `docs/tasks` i wartości domyślnych
opisanych niżej.

Resztę dokładasz krok po kroku:

- `/sdd-fetch-tasks PROJ-12` zapisuje `00-raw-task.md` z trackera albo z ticketu, który
  wkleisz.
- `/sdd-init` czyta `AGENTS.md`, `CLAUDE.md`, README, manifesty i dokumentację. Proponuje,
  gdzie zapisywać zadania, z jakiego trackera korzystasz i które zasady są Twoimi
  inwariantami. Każdy plik pokazuje, zanim go zapisze.
- `/sdd-project-review` i `/sdd-task-breakdown` zamieniają PRD w backlog, zanim powstanie
  pierwszy ticket.

Każde review najlepiej uruchamiać w nowej sesji i modelem co najmniej tak mocnym jak ten,
który napisał sprawdzany plik. Recenzent, który patrzył, jak powstaje praca, zwykle ją
zatwierdza.

W [`examples/`](examples/) znajdziesz jedno zadanie przeprowadzone przez wszystkie etapy.

## Konfiguracja

`.sdd/config.yml` w katalogu głównym repozytorium. Każdy klucz jest opcjonalny.

```yaml
sdd_version: 0.3                 # wersja, dla której ustawione jest repo
tasks_dir: docs/tasks
task_id_case: lower              # proj-12 na dysku, PROJ-12 w plikach
prd: docs/PRD.md
tracker:
  type: youtrack                 # youtrack | jira | linear | github | paste
  project: PROJ
  issue_url: https://example.youtrack.cloud/issue/{ISSUE_ID}
context:                         # wczytywane przez każdy etap
  - .sdd/context/role.md
  - .sdd/context/rules.md
  - .sdd/context/conventions.md
source_of_truth:                 # czytane przed specyfikacją, review i planem
  - docs/ARCHITECTURE.md
  - docs/decisions/*.md
invariants:                      # sprawdzane z nazwy w każdym review
  source: .sdd/context/rules.md
  section: Non-negotiable invariants
language:
  artifacts: en                  # rozmowa toczy się w Twoim języku
base_branch: main
checks:                          # uruchamiane na sprawdzanym commicie w każdej rundzie
  - npm run lint
  - npm test
branch_pattern: sdd/{task-id}    # gałąź, którą zakłada sdd-implement
run:                             # ile rund poprawek próbuje sdd-run, zanim zapyta
  max_spec_rounds: 2
  max_plan_rounds: 2
  max_code_rounds: 3
```

Bez tego pliku skille używają wartości domyślnych i podpowiadają `sdd-init`.

## Folder zadania

```
docs/tasks/proj-12/
├── task.md                     status, ryzyko, zależności, wyniki review
├── 00-raw-task.md              ticket słowo w słowo
├── 02-spec.md
├── 03-spec-review.md
├── 04-implementation-plan.md
├── 04-plan-review.md
├── 05-code-review.md           rundy review, checki, zgoda na merge
├── 06-implementation-done.md
└── ui/                         opcjonalne zrzuty ekranu, które czyta sdd-spec
```

Nie ma pliku `01-`. Numeracja została bez zmian, żeby foldery z `sdd-claude-workflow`
dalej działały. Foldery bez `task.md` też działają: status wynika z tego, które pliki
już istnieją.

Zadanie zbyt duże na jedną zmianę do review można podzielić na części. `sdd-plan`
proponuje podział i czeka na Twoją zgodę. Każda część dostaje wtedy własny plan i własne
code review, a specyfikacja, jej review, review planu i raport z dostarczenia zostają
wspólne:

```
04-implementation-plan-a.md    05-code-review-a.md
04-implementation-plan-b.md    05-code-review-b.md
```

## Czym różni się od spec-kit

[GitHub spec-kit](https://github.com/github/spec-kit) też jest spec-driven i obsługuje
wielu agentów. standev-sdd jest mniejszy i zbudowany wokół review. Każde zadanie
przechodzi trzy bramki PASS/FAIL (specyfikacja, plan, kod), a dwie decyzje zostają przy
człowieku: akceptacja planu i zgoda na merge. PRD ma własną bramkę, zanim powstanie
backlog. Inwarianty projektu są sprawdzane z nazwy w każdym review, a ryzyko idzie za
zadaniem od podziału aż do merge.
Pracuje z trackerem, którego już używasz, zamiast generować zadania w repozytorium.

## Przejście z sdd-claude-workflow

`sdd-init` wykryje starą instalację. Przeniesie `.claude/context/*` do `.sdd/context/`
bez zmian, zaproponuje przeniesienie `.claude/specs/tasks/*` do Twojego `tasks_dir`
przez `git mv` i zaproponuje usunięcie starych plików z `.claude/commands/`
i `.claude/workflows/`.

| Stara komenda | Nowy skill |
|---|---|
| `/spec` | `sdd-spec` |
| `/review-spec` | `sdd-review-spec` |
| `/plan`, `/plan-fullstack` | `sdd-plan` |
| `/scaffold` | usunięty; implementujesz według planu |
| `/code-review` | `sdd-review-code` |
| `/done` | `sdd-done` |

## Układ repozytorium

```text
shared/                     jedno źródło: zasady, etapy, szablony
plugins/standev-sdd/
  .codex-plugin/            manifest pluginu dla Codex
  skills/sdd-*/             zbudowane skille: SKILL.md + zsynchronizowane references/ i assets/
.claude-plugin/             plugin i marketplace dla Claude Code
.agents/plugins/            marketplace dla Codex
examples/                   jedno zadanie przez wszystkie etapy
scripts/                    budowanie i walidacja
tests/
```

## Rozwój

Edytuj `shared/` i pliki `SKILL.md`. Nie edytuj ręcznie zsynchronizowanych folderów
`references/`, `assets/` ani `agents/`. Potem:

```bash
python scripts/build.py                    # synchronizuje shared/ do skilli, buduje dist/sdd.skill
python scripts/validate.py                 # frontmatter, synchronizacja, odwołania, manifesty, paczka
python -m unittest discover -s tests -v
```

Tag `v*` buduje `sdd.skill` i dołącza go do release'u na GitHubie.

## Licencja

MIT. Zobacz [LICENSE](LICENSE).
