# standev-sdd jako sterowany pipeline — research i propozycja

Status: P1, P2, P3, P5, P6, sdd-implement i sdd-run (rozszerzone P8) oraz pętla konwencji (część P10: numerowane zasady, kandydaci, sdd-conventions) wdrożone na tej gałęzi (zob. CHANGELOG, „Unreleased”). Reszta to szkic do decyzji.

## 1. Skąd to

Dwa źródła:

- **Diagram „Od briefu do merge”** — pipeline z etapami, bramkami (Ocena planu, Recenzja,
  Testy), decyzjami człowieka (Akceptacja, Zgoda), pętlami poprawek (Korekta planu, Poprawka
  kodu, Synchronizacja) i warstwą infrastruktury (kontroler, dziennik zdarzeń, panel i kolejka,
  sandboxy autora i recenzenta, proxy sieciowe, GitHub i CI).
- **[overment/limen](https://github.com/overment/limen)** — runtime Adama Gospodarczyka:
  issue na GitHubie → sandboxowany builder (Pi) → host pushuje i otwiera PR → świeży reviewer
  ocenia dokładny commit → reguła repo decyduje, kto merguje.

## 2. Co z limen warto przenieść (a co nie)

Limen to **runtime** (host, locki, GitHub Apps, sandbox, polling). standev-sdd to **zestaw
skilli** działający w każdym agencie i w czacie. Nie kopiujemy runtime'u — bierzemy zasady,
które da się wyrazić w artefaktach i regułach stage'y.

| Zasada w limen | Gdzie w limen | Co z tego dla sdd |
|---|---|---|
| Prawda jest w Git i na GitHubie; sesja nic nie trzyma | `spec/vision.md` p.1, p.7 | Już mamy (folder taska w repo). Dopisać: stan pętli i decyzji też w `task.md`, nie w czacie. |
| Approval nigdy nie przechodzi na inny commit | `docs/how-it-works.md` (second pass) | **Kandydat = SHA.** Review i testy wiążą się z konkretnym commitem. |
| Reviewer startuje bez czatu buildera | `prompts/roles/reviewer.md`, `host/engine.ts` | Review w świeżym kontekście (subagent / nowa sesja), wejście = artefakty + diff + handoff. |
| Zmiana nie może przepisać własnych kryteriów review | `docs/how-it-works.md` (Project rules) | Reguły i inwarianty czytane z `base_branch`, nie z gałęzi. Zmiana w `.sdd/context` = zawsze człowiek. |
| Tryby review: initial / re-review / convergence | `host/review-mode.ts` | Pętla „Poprawka kodu” z numerowanymi rundami i eskalacją po 2 FAIL. |
| Polish i spekulacja nigdy nie blokują | `prompts/roles/reviewer.md` | Doprecyzować kryteria FAIL w `review-code`. |
| `continue` + task memory (9 kluczy, limit bajtów) | `spec/task-memory.md` | Checkpoint w `task.md` przy pracy rozbitej na sesje. Pokrywa się z moją regułą HANDOFF. |
| Jedna refleksja przed `finish` → propozycja wiedzy | `prompts/contract.md`, `prompts/reflection.md` | Sekcja „Knowledge proposals” w `06`: co by zmieniło decyzję przyszłego agenta. |
| `ready-fast`: bez review tylko małe, w pełni pokryte testami, zielony check na head | `loop/merge-rule.ts` | Fast-track dla `risk: low`, nigdy dla `high`. |
| „Judgment is prose, mechanism is code” | `spec/vision.md` p.3 | Bramki liczy skrypt (deterministycznie), ocenę robi model. |
| `doctor --inbox`: co czeka na mnie | `machine/decision-inbox.ts` | `sdd-status`: lista tasków i decyzji czekających na człowieka. |

Czego **nie** bierzemy: hosta pushującego za agenta, GitHub Apps, locków na refach, pollingu,
sandboxa i proxy. To warstwa harnessu (Claude Code, Codex, limen, CI) — sdd ma ją opisać jako
zalecenie, nie implementować. Dzięki temu dalej działa wszędzie, także w czacie.

## 3. Diagram vs obecne sdd

| Etap na diagramie | Teraz w sdd | Luka |
|---|---|---|
| Brief | `00-raw-task.md` (`sdd-fetch-tasks`) | brak |
| Specyfikacja | `sdd-spec` → `02` + review `03` | sdd ma bramkę na spec, diagram nie — zostawiamy, to nasza przewaga |
| Plan | `sdd-plan` → `04` | brak |
| **Ocena planu** (bramka) + pętla Korekta planu | — | **nie ma review planu** |
| **Akceptacja** (decyzja) | domyślnie „user mówi dalej” | **decyzja nie jest zapisana** |
| Kod (sandbox autora) | „implement” poza skillami | brak kontraktu wyjścia |
| **Kandydat** | — | **implementacja nie kończy się konkretnym SHA** |
| Recenzja (bramka, sandbox recenzenta) + Poprawka kodu | `sdd-review-code` → `05` | brak świeżego kontekstu, brak rund, brak wiązania z SHA |
| **Testy** (bramka, checki) | komendy zapisywane dopiero w `06` | **testy nie są osobną bramką** |
| PR i CI | poza sdd | brak powiązania wyniku CI z taskiem |
| **Zgoda** (decyzja) + Synchronizacja | `risk: high` mówi „human review” | **brak zapisu zgody; brak reguły „nowy head = nowa zgoda”** |
| Merge | poza sdd | ok — merge zostaje u człowieka |
| Kontroler | user wybiera skill ręcznie | **brak „co dalej”** |
| Dziennik zdarzeń | `updated:` w `task.md` | **brak historii** |
| Panel i kolejka | — | **brak widoku wszystkich tasków** |

## 4. Docelowy pipeline

```mermaid
flowchart LR
  B[00 Brief] --> S[02 Spec] --> SR{03 Spec review}
  SR -- FAIL --> S
  SR --> P[04 Plan] --> PR{04r Plan review}
  PR -- FAIL: korekta planu --> P
  PR --> A([Akceptacja planu<br/>decyzja człowieka])
  A --> C[Kod<br/>sesja autora]
  C --> K[Kandydat<br/>candidate: SHA]
  K --> R{05 Code review<br/>świeży kontekst}
  R -- FAIL: poprawka kodu --> C
  R --> T{Checks<br/>na tym samym SHA}
  T -- FAIL --> C
  T --> D[06 Done + PR]
  D --> Z([Zgoda<br/>decyzja człowieka])
  Z -- nowy commit: synchronizacja --> K
  Z --> M[Merge — człowiek]
```

Nowe elementy, każdy osobno do przyjęcia lub odrzucenia:

### P1. Kandydat = SHA (fundament reszty)
- Implementacja kończy się commitem; `task.md` dostaje `candidate: <sha>`.
- `05` zapisuje `Reviewed commit: <sha>`; checks zapisują SHA, na którym biegły.
- `sdd-done` sprawdza `git rev-parse HEAD` == `candidate` == SHA z review i z checków.
  Inaczej: „review jest dla innego commita” → wraca do Recenzji.
- W chat mode: user podaje SHA albo diff; brak SHA = jawna adnotacja w `06`.

### P2. Bramka „Ocena planu” + zapis Akceptacji
- Nowy krótki stage `sdd-review-plan` (albo tryb `sdd-review-spec --plan`), plik
  `04-plan-review.md`, wynik w `task.md: plan_review`.
- Sprawdza: pokrycie spec → kroki planu, rozmiar (czy trzeba dzielić na części), testy w planie,
  inwarianty, ryzyko.
- Po PASS: `task.md: plan_approved: {by: human, at: 2026-12-21}`. Bez tego implementacja się
  nie zaczyna (gate w `core.md` §5). Dla `risk: low` akceptacja może być domyślna — do decyzji.

### P3. Pętla poprawek z trybami review (z limen)
- `05-code-review.md` dostaje sekcję rund (`## Round 1 — <sha>`, `## Round 2 — <sha>`),
  zamiast nadpisywania.
- Tryby: **initial** (całość), **re-review** (najpierw poprzednie blokery, potem delta
  `prev_sha..sha`), **convergence** (po 2 FAIL na różnych SHA: szukaj wspólnej przyczyny,
  rozważ powrót do planu = pętla Korekta planu).
- Kryteria blokera: udowodniony defekt, złamany inwariant, brak wymaganego dowodu (testu).
  Polish i spekulacja → sugestie, nigdy FAIL.

### P4. Świeży kontekst dla recenzenta
- `sdd-review-spec`, `sdd-review-plan`, `sdd-review-code`: zalecenie uruchomienia w
  subagencie / nowej sesji. Wejście: artefakty, diff na `candidate`, opcjonalny handoff autora.
  Nie czat autora.
- Reguły (`context`, `invariants`) czytane z `base_branch` (`git show main:.sdd/...`).
  Jeśli diff zmienia pliki reguł → automatycznie `risk: high` i wymagana Zgoda człowieka.

### P5. Testy jako bramka
- `config.yml: checks:` — lista komend (lint, testy, build).
- Stage (albo krok w review-code) uruchamia je na `candidate` i zapisuje
  `task.md: checks: {sha, result, at}`. Zasada już istniejąca: nigdy „passed” bez uruchomienia.
- Jeśli CI jest zielone na tym SHA — wystarczy link, bez lokalnego rerunu (jak w limen).

### P6. Zgoda i synchronizacja
- `task.md: merge_approval: {sha, by, at}`. Zgoda dotyczy jednego SHA.
- Nowy commit po zgodzie (rebase, fix z CI) → zgoda wygasa → wraca do Kandydata.
- `risk: high` zawsze wymaga zgody; `low` może iść fast-trackiem: brak review tylko gdy
  checks zielone na head, zmiana mała i plan to dopuszczał (odpowiednik `ready-fast`).

### P7. Dziennik zdarzeń
- `events.jsonl` w folderze taska (append-only), jedna linia na zdarzenie:
  `{"at":"…","stage":"review-code","result":"FAIL","sha":"…","round":2,"actor":"agent"}`.
- Źródło dla panelu i statystyk („ile rund review średnio”, „gdzie taski stoją”).
- Alternatywa lżejsza: sekcja `## History` w `task.md`. Rekomenduję JSONL — łatwy do parsowania.

### P8. Kontroler: `sdd-next` / `sdd-status`
- `sdd-next <id>`: czyta `task.md` + gates i mówi, jaki jest następny krok albo na jaką
  decyzję człowieka czeka. Nie uruchamia sam kolejnych stage'y bez zgody (na start).
- `sdd-status`: wszystkie taski, ich etap, i **„co czeka na mnie”** (akceptacje planów, zgody,
  FAIL w convergence). Odpowiednik `limen doctor --inbox`.
- Mechanizm (obliczenie stanu) jako skrypt Python w `scripts/` — deterministyczny,
  testowalny; skill tylko go woła i interpretuje. W chat mode skill robi to samo prozą.

### P9. Panel jak na obrazku
- `sdd-status --html` generuje statyczny `docs/tasks/_board.html`: każdy task jako rząd
  etapów z diagramu, kolor bramek z `task.md`, pętle z `events.jsonl`. Zero serwera.
- Ten widok to też materiał na film/karuzelę — pipeline pokazany na prawdziwych taskach.

### P10. Checkpoint i refleksja
- Implementacja w kilku sesjach: `task.md: checkpoint` w formacie podobnym do limen
  (objective, decisions, confirmed_facts, failed_approaches, remaining_work, verification) —
  z limitem rozmiaru, bez sekretów.
- `06` dostaje sekcję **Knowledge proposals**: co ten task odkrył, co zmieniłoby decyzję
  przyszłego agenta → propozycja zmiany w `.sdd/context/*`, nie edycja.

### P11. Zalecenia dla harnessu (tylko dokumentacja)
- Sandbox autora: Claude Code sandbox / Codex `workspace-write`, sieć przez allowlistę.
- Agent commituje, nie pushuje na `main`; merge zawsze człowiek.
- Integracja z limen: issue limen = `00-raw-task.md`, a `AGENTS.md` + `context` w
  `.github/limen.json` mogą wskazywać na `.sdd/context/*`. sdd daje treść kroków,
  limen daje runtime.

## 5. Kolejność wdrożenia

1. **P1 + P3 + P5** — Kandydat, rundy review, bramka testów. Największy zysk, zmiana głównie w
   `core.md`, `review-code.md`, `done.md`, `task.md`. Bez nowych skilli.
2. **P2 + P6** — review planu i zapis decyzji człowieka. Jeden nowy skill.
3. **P7 + P8** — dziennik i kontroler ze skryptem + testy w `tests/`.
4. **P9** — panel HTML.
5. **P4, P10, P11** — można dorzucać na bieżąco, to głównie tekst.

## 6. Otwarte decyzje

- Czy `risk: low` może pominąć Akceptację planu i/lub review kodu (fast-track)?
- Review planu jako osobny skill czy tryb istniejącego `sdd-review-spec`?
- `events.jsonl` czy `## History` w `task.md`?
- Czy kontroler ma kiedyś odpalać stage'e sam (tryb autonomiczny, jak limen), czy zawsze
  tylko podpowiada?
- Numeracja: plan review jako `04r-plan-review.md` czy przenumerowanie (łamie stare foldery —
  odradzam).
