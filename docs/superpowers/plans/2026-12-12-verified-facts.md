# Verified facts (`tadu fact`) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship stage 0 (frozen task behaviour) and stage 1 (`tadu fact`: sealed, evidence-backed facts with doctor checks over citing documents) of the record-types design.

**Architecture:** A fact layer beside format v2 that never touches task code paths: its own manifest (`tadu-facts.json`), files, validator, writer and doctor checks, wired into the CLI as a nested `fact` subcommand outside the operation registry, into `doctor` and `prime` per git checkout, and into MCP as two read-only tools offered only when the scope holds a collection. Already-generic pieces are reused: `write_file_atomically`, `create_file_exclusively`, `backlog_lock`, `Finding`, `run_git`, `secret_lines`.

**Tech Stack:** Python ≥ 3.12, stdlib plus the existing `filelock` and `platformdirs`; git CLI; optional `pdftotext` on PATH. Tests with pytest.

**Spec:** `docs/superpowers/specs/2026-12-12-record-types-and-facts-design.md`. Read it whole before any task; this plan cites its sections and does not repeat its tables.

## Global Constraints

- One top-level unit per source file, one responsibility; each module has its own test file under `tests/` (`AGENTS.md`). Board JS rules do not apply here.
- The pytest run enforces 100 % line coverage (`--cov-fail-under=100`) and a suite time budget from `codeality-py.toml`: every new branch needs a test, and git-heavy tests (Tasks 11, 14) must stay small; mark `pdftotext` tests `skipif` and cover the no-`pdftotext` path with a monkeypatched `shutil.which`.
- No new runtime dependency. JSON Schema files are documentation and parity tests only; the validator is hand-written.
- Gate before every commit: `uv sync && uv run pytest -v && uv run ruff check . && uv run ruff format --check . && uv run mypy tadu tests && uv run codeality-py gate`.
- Every fact write command is a dry run until `--write`.
- Manifest file name: `tadu-facts.json`. Fact id: `f-` + lowercase UUID4. Folders: `open/` (claimed), `closed/` (verified, refuted, dropped).
- Seal: `sha256:` + 64 lowercase hex over the normal form (spec, Sealing).
- `verified_by` is never `agent:<name>`.
- Doctor codes and severities exactly as the spec's final table (K001–K003, V001–V021, D001–D006). Errors exit 1, warnings alone exit 0.
- Commands, outputs, bytes and exit statuses for repositories without a fact collection do not change; intended changes are only those the spec's anti-goals list.
- Fixtures, examples and tests use invented data only. This repository is public.
- Commit messages in English, conventional style used by the repo (`feat:`, `test:`, `docs:`).

## Review Focus

1. Non-ASCII text (accented Spanish, NFD from PDF extraction) in statements, quotes and paths: normal form and quote search must agree on Unicode. Quote search applies NFKC and `casefold()` to both sides; test in Task 5.
2. A quote that `pdftotext` splits across a line break: whitespace normalisation must join it; a hyphenated break is a known miss and reports "not found", never a crash. Test in Task 5.
3. Evidence paths and collection directories with spaces and accents (real archives have them). Test in Task 5 and in the acceptance fixture (Task 14).
4. Human-typed values: `--value 1.234,56` for money, `2026-02-30` for a date, `yes` for a bool are refused with a message naming the expected form (`1234.56`, a real `YYYY-MM-DD`, `true`/`false`). Test in Task 4.
5. A fact command run outside a git checkout, or with `--dir` pointing at a directory with no manifest: exit 2 with one line on stderr, nothing written. Test in Task 7.

---

### Task 0: Freeze task behaviour (stage 0)

**Files:**
- Create: `tests/golden_repos.py` (builds the fixture repositories), `tests/golden_run.py` (runs one command with fixed clock and ids, returns exit, stdout, stderr, and the tree's bytes), `tests/test_task_golden.py`, `tests/golden/` (expected outputs, one file per case)
- Modify: none in `tadu/`

**Interfaces:**
- Produces: `golden_repos.format1_repo(tmp: Path) -> Path`, `golden_repos.format2_repo(tmp: Path) -> Path` (open, closed, archived tasks; unknown and nested `x-` keys; one newer-version file), `golden_run.run_golden(repo: Path, argv: list[str]) -> GoldenResult`, and a `--update-golden` pytest option that rewrites `tests/golden/` instead of comparing. Task 10 reuses these with a mixed repository.

- [ ] **Step 1:** Write `test_task_golden.py` parametrised over both repos and these commands: `doctor .`, `doctor . --json`, `prime .`, `list --json`, `show <first id>`, `ready`, `fmt`, `fmt --write`, `add --title X --category general --type untriaged --write`, `close --id <id> --evidence E --write`, `set <id> priority=high --write`, MCP `tools/list` at `--allow write` (via `mcp_handle` with `operation_tools("write")`), and `board_payload` output. Fix the clock by monkeypatching `tadu.dispatch.datetime` and ids by monkeypatching `uuid.uuid4` to a counter. Each case asserts exit status, stdout, stderr and the sorted map of relative path to bytes equal the stored golden file.
- [ ] **Step 2:** Run `uv run pytest tests/test_task_golden.py --update-golden`, then `uv run pytest tests/test_task_golden.py -v`. Expected: all PASS. Read three golden files by eye to confirm they hold real output, not empty strings.
- [ ] **Step 3:** Run the full gate. Commit: `test: freeze task command behaviour in golden fixtures`.

### Task 1: Fact constants, strict JSON, normal form, seal, canonical text

**Files:**
- Create: `tadu/fact_layout.py` (`FACT_MANIFEST = "tadu-facts.json"`, `FACT_OPEN = "open"`, `FACT_CLOSED = "closed"` — one constant group of layout names, following `todo_layout.py`), `tadu/fact_folder.py` (`FACT_FOLDER: dict[str, str]` state to folder), `tadu/fact_key_order.py` (`FACT_KEY_ORDER: tuple[str, ...]`, the spec's field-table order), `tadu/fact_id_pattern.py` (`FACT_ID_PATTERN: re.Pattern[str]`), `tadu/new_fact_id.py`, `tadu/parse_strict_json.py`, `tadu/strict_json_error.py`, `tadu/fact_normal_form.py`, `tadu/fact_seal.py`, `tadu/canonical_fact_text.py`, `spec/fact-seal-vectors.json`, and one test file per module.

**Interfaces:**
- Produces: `new_fact_id() -> str`; `parse_strict_json(text: str) -> object` raising `StrictJsonError(message)` on duplicate keys, `NaN`/`Infinity`, or any JSON float; `fact_normal_form(fact: dict[str, object]) -> bytes` (drops `seal`, `json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()`); `fact_seal(fact: dict[str, object]) -> str` returning `"sha256:" + hex`; `canonical_fact_text(fact: dict[str, object]) -> str` (keys in `FACT_KEY_ORDER`, then unknown keys sorted, then `x-` keys sorted; `indent=2`, `ensure_ascii=False`, final newline; drops keys whose value is `None`, `""` or `[]` **except `value`**, which is kept even when `None`).

- [ ] **Step 1:** Tests. `test_parse_strict_json`: `'{"a":1,"a":2}'` raises; `'{"a":NaN}'` raises; `'{"a":1.5}'` raises; `'{"a":1,"b":"x"}'` returns the dict. `test_fact_seal`: for each entry of `spec/fact-seal-vectors.json` (`input`, `normal_form`, `seal`), `fact_normal_form(input) == normal_form.encode()` and `fact_seal(input) == seal`; a dict with and without `seal` gives the same seal; reordering keys gives the same seal; changing one character of `statement` changes it. Write three vectors by hand: ASCII only, accented invented text such as `"señal recibida"`, and one with `"value": null` and an `x-note` key. `test_canonical_fact_text`: `value: None` is kept; `notes: []` is dropped; key order follows `FACT_KEY_ORDER`; `canonical_fact_text(parse_strict_json(canonical_fact_text(f))) == canonical_fact_text(f)`. `test_new_fact_id`: matches `FACT_ID_PATTERN`.
- [ ] **Step 2:** Run `uv run pytest tests/test_parse_strict_json.py tests/test_fact_seal.py tests/test_canonical_fact_text.py tests/test_new_fact_id.py -v`. Expected: FAIL, modules missing.
- [ ] **Step 3:** Implement the modules with the signatures above. `parse_strict_json` uses `json.loads` with `object_pairs_hook` (duplicates), `parse_constant` (NaN/Infinity) and `parse_float` (floats) raising `StrictJsonError`.
- [ ] **Step 4:** Run the same tests. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): strict JSON, normal form, seal and canonical text for facts`.

### Task 2: Collection manifest and discovery

**Files:**
- Create: `tadu/fact_predicate.py` (dataclass), `tadu/fact_collection.py` (dataclass), `tadu/fact_collection_error.py`, `tadu/load_fact_collection.py`, `tadu/find_fact_manifests.py`, `tadu/checkout_top.py`, `tadu/glob_matches.py`, tests for each.

**Interfaces:**
- Produces:
  - `FactPredicate(value_type: str, values: tuple[str, ...], stale_after_days: int | None)`; value types `bool`, `date`, `money`, `number`, `text`, `enum`.
  - `FactCollection(directory: Path, manifest: Path, version: int, name: str, topics: dict[str, str], predicates: dict[str, FactPredicate], claimed_stale_after_days: int, evidence_roots: dict[str, Path], scan: tuple[str, ...], scan_exclude: tuple[str, ...])`.
  - `load_fact_collection(manifest: Path) -> FactCollection`, raising `FactCollectionError(path: Path, problems: tuple[str, ...])` for unreadable JSON, missing `tadu`/`record`/`topics`/`predicates`, `record != "fact"`, an unknown key other than `x-`, a bad predicate type, `enum` without `values`, a non-positive `stale_after_days`, or an invalid glob; and raising `NewerFormatError` (existing class) when `tadu` > 2.
  - `checkout_top(path: Path) -> Path | None`: `run_git(path, ("rev-parse", "--show-toplevel"))`, `None` on `HistoryError`.
  - `find_fact_manifests(top: Path) -> tuple[Path, ...]`: `git ls-files --cached --others --exclude-standard -z` filtered on the basename `tadu-facts.json`, sorted.

- [ ] **Step 1:** Tests. Loader: the spec's example manifest loads with `claimed_stale_after_days == 14` by default and `~` expanded in roots; each listed defect raises with a problem naming the key; `"tadu": 3` raises `NewerFormatError`. Discovery (real `git init` in `tmp_path`): a committed manifest, an untracked one and an ignored one (in `.gitignore`) give the first two; a directory not under git gives `()` and `checkout_top` gives `None`; a manifest under `my dir/ñ/` is found.
- [ ] **Step 2:** Run the tests. Expected: FAIL.
- [ ] **Step 3:** Implement. Glob validity: reject absolute patterns and `..` segments; match with `PurePosixPath.full_match` (3.13+) or `fnmatch` on POSIX paths if the floor is 3.12 — check `requires-python` (it is `>=3.12`, so use a small `glob_matches(path: str, pattern: str) -> bool` module translating `**` correctly, with its own test).
- [ ] **Step 4:** Run the tests. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): collection manifest loader and discovery`.

### Task 3: Placement rules (K002) and predicate history (K003) data

**Files:**
- Create: `tadu/collection_placement_problems.py`, test.

**Interfaces:**
- Consumes: `FactCollection`, `find_fact_manifests`, `TODO_DIR`.
- Produces: `collection_placement_problems(top: Path, manifests: tuple[Path, ...]) -> tuple[tuple[Path, str], ...]`: a manifest whose directory is inside a `todo/` directory, inside another manifest's directory, or which contains `todo/tadu.json` or `TODO.md` below it.

- [ ] **Step 1:** Tests for each of the three placements and one clean layout.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): collection placement rules`.

(K003 needs history and is built in Task 11.)

### Task 4: Fact validation

**Files:**
- Create: `tadu/fact_value_problem.py`, `tadu/source_problems.py`, `tadu/fact_problems.py`, `tadu/fact_settable_keys.py` (`FACT_SETTABLE_KEYS: frozenset[str]`, the spec's list), `tadu/fact_set_problems.py`, `tadu/parse_fact_value.py`, tests.

**Interfaces:**
- Consumes: `FactCollection`, `FACT_ID_PATTERN`, `fact_seal`.
- Produces:
  - `parse_fact_value(text: str, predicate: FactPredicate) -> object` for CLI input: `bool` from `true`/`false`; `date` a real `YYYY-MM-DD`; `money` from `AMOUNT CUR` or `AMOUNT` (currency default `EUR`) where AMOUNT matches `-?\d+(\.\d{1,2})?`, giving `{"amount": "1234.56", "currency": "EUR"}`; `number` a decimal string; `text`; `enum` one of `values`; `null` from the literal `null`. Raises `ValueError` with the expected form in the message.
  - `fact_value_problem(value: object, predicate: FactPredicate) -> str | None` (stored values).
  - `source_problems(source: dict[str, object]) -> tuple[str, ...]`: required fields per kind (spec, "Source kinds and their required fields"); `checks` only with the allowed shape.
  - `fact_problems(fact: dict[str, object], collection: FactCollection) -> tuple[str, ...]`: required keys, `id` pattern, declared topic and predicate, value type, the state rules of the spec section "State rules and transitions" that one file can show (verified needs sources, `verified`, `verified_by` not `agent:`, `seal`, `checks` on each document; refuted needs sources, `closed`, `resolution`; dropped needs `closed`, `resolution`; open facts hold none of `verified`, `verified_by`, `seal`, `closed`, `resolution`; `null` value needs `supersedes` and sources), tripwires compile under `re.IGNORECASE`, `seal` well-formed.
  - `fact_set_problems(old: dict[str, object], changes: dict[str, object]) -> tuple[str, ...]`: refused unless `old["state"] == "claimed"` and every changed key is in `FACT_SETTABLE_KEYS`.

- [ ] **Step 1:** Tests. `parse_fact_value`: `"1.234,56"` money raises with `1234.56` in the message; `"2026-02-30"` raises; `"yes"` bool raises; `"null"` gives `None`; `"95 EUR"` gives the money dict with `"95"`. `fact_problems`: the spec's example fact (with a computed seal) is clean; each violated rule above yields a problem naming the key; `verified_by: "agent:x"` is a problem. `fact_set_problems`: changing `state`, `seal`, `sources` or `verified_by` is refused; changing `value` on a verified fact is refused; changing `title` on a claimed fact is clean.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): value parsing and fact validation`.

### Task 5: Evidence checks

**Files:**
- Create: `tadu/resolve_evidence_path.py`, `tadu/evidence_error.py`, `tadu/file_sha256.py`, `tadu/document_text.py`, `tadu/normalise_for_quote.py`, `tadu/quote_found.py`, `tadu/source_check.py` (dataclass), `tadu/check_source.py`, tests.

**Interfaces:**
- Consumes: `FactCollection`.
- Produces:
  - `resolve_evidence_path(collection: FactCollection, source: dict[str, object]) -> Path`: `root` names an `evidence_roots` entry, else the path is relative to the collection directory. Resolves symlinks; raises `EvidenceError(code, message)` with code `"V020"` when the result escapes its root, `"V009"` when the root or file is missing.
  - `file_sha256(path: Path) -> str` (hex).
  - `document_text(path: Path, page: int | None) -> tuple[str | None, str]`: text and a reason; direct read for `.md .txt .eml .html .json .csv`; `pdftotext -layout -f P -l P path -` (or the whole file) for `.pdf` when `shutil.which("pdftotext")`; `None` with reason `"no pdftotext"`, `"no text layer"` (empty output) or `"format not readable"` otherwise.
  - `normalise_for_quote(text: str) -> str`: NFKC, `casefold()`, every whitespace run to one space, stripped.
  - `quote_found(text: str, quote: str) -> bool`.
  - `SourceCheck(hash: str | None, quote: str, reason: str, problem_code: str | None, message: str)` where `quote` is `found`, `found-on-page`, `unchecked` or `missing`.
  - `check_source(collection: FactCollection, source: dict[str, object]) -> SourceCheck`: for `document` (and `ruling` with `path`): hash compare (`V008` on mismatch), quote check (`V019` when checkable and missing, `V010` when unchecked); other kinds return `quote="unchecked"`, reason `"not a document"`, no problem.

- [ ] **Step 1:** Tests in `tmp_path`, with a tiny PDF generated in the test only if `pdftotext` is available (`pytest.mark.skipif`), else a `.txt`: path escaping the root via `..` and via a symlink gives V020; missing root gives V009; hash mismatch gives V008; quote across a line break is found; quote differing in case and NFD accents (`"Señal"` against `"Señal"`) is found; a hyphenated break is `missing` (V019), not an exception; a `.png` is `unchecked` with `"format not readable"`; a file under `evidencias con espacio/ñ.txt` works.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement. `subprocess.run([...], capture_output=True, text=True, timeout=60, check=False)`.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): evidence path, hash and quote checks`.

### Task 6: Reading facts, the index and computed status

**Files:**
- Create: `tadu/fact_file.py` (dataclass), `tadu/read_fact_files.py`, `tadu/fact_index.py` (dataclass), `tadu/build_fact_index.py`, `tadu/fact_status.py`, `tadu/resolve_fact_id.py`, tests.

**Interfaces:**
- Consumes: Tasks 1, 2, 4.
- Produces:
  - `FactFile(path: Path, folder: str, data: dict[str, object] | None, problem: str | None)`; `read_fact_files(collection: FactCollection) -> tuple[FactFile, ...]` over `open/*.json` and `closed/*.json`, parsing with `parse_strict_json`; never filtered by date.
  - `FactIndex(collections: tuple[FactCollection, ...], facts: dict[str, tuple[FactCollection, dict[str, object]]], successors: dict[str, tuple[str, ...]])` where `successors[id]` lists the ids of **verified** facts whose `supersedes` is `id`.
  - `build_fact_index(collections: tuple[FactCollection, ...]) -> FactIndex` (facts that fail to parse are left out; doctor reports them).
  - `fact_status(index: FactIndex, fact_id: str, today: date) -> str`, one of `claimed`, `refuted`, `dropped`, `superseded` (any verified successor), `retracted` (current with `value` None), `stale` (current, not retracted, past `review_after` or `as_of + stale_after_days`), `current`.
  - `resolve_fact_id(index: FactIndex, text: str) -> str | tuple[str, ...]`: the full id, or the candidates (empty when unknown); a prefix needs at least 8 hex digits after `f-`.

- [ ] **Step 1:** Tests: A ← B ← C chain (B supersedes A, C supersedes B, all verified) gives A and B `superseded`, C `current`; a claimed successor of A leaves A `current`; a verified `null` successor gives `retracted`; a later verified D superseding the retraction gives D `current`; staleness flips exactly the day after `as_of + stale_after_days` with an injected `today`; a retraction never goes stale; an 8-hex prefix shared by two facts returns both.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): fact index and computed status`.

### Task 7: Writer, `fact` CLI wiring, and `init`, `add`, `source`, `set`, `check`

**Files:**
- Create: `tadu/save_fact.py`, `tadu/fact_scope.py` (finds the collection for `--dir`, default `./facts`, and the checkout top), `tadu/add_fact_parser.py`, `tadu/fact_commands.py` (`FACT_COMMANDS: dict[str, str]` subcommand to runner module), `tadu/run_fact.py`, `tadu/run_fact_init.py`, `tadu/run_fact_add.py`, `tadu/run_fact_source.py`, `tadu/run_fact_set.py`, `tadu/run_fact_check.py`, tests.
- Modify: `tadu/build_parser.py` (call `add_fact_parser(commands)` after the operations loop, before config arguments are added to every command), `tadu/dispatch.py` (when `name == "fact"`: runner `"run_fact"`, arguments `(args, today)`, no `lock_when_writing`; `run_fact` takes the collection lock itself).

**Interfaces:**
- Consumes: Tasks 1–6, `backlog_lock`, `create_file_exclusively`, `write_file_atomically`.
- Produces:
  - `save_fact(collection: FactCollection, fact: dict[str, object], *, previous: Path | None, write: bool) -> Path`: validates with `fact_problems` (raises `FactWriteError(problems)`), writes `canonical_fact_text` to `<dir>/<FACT_FOLDER[state]>/<id>.json`; a new file or a move uses `create_file_exclusively`, an in-place change `write_file_atomically`; on a move, unlinks `previous` only after the destination exists. When the destination already exists with identical normal form (a rerun after an interrupted close), it unlinks `previous` and succeeds. Dry run (`write=False`) prints the planned file and writes nothing.
  - `run_fact(args: argparse.Namespace, today: date) -> int` dispatching on `args.fact_command`; every subcommand runs inside `backlog_lock(collection.directory)` when it writes.
  - Exit codes: 0 success, 1 validation refused, 2 usage or scope error (no git checkout, no manifest, newer format).

- [ ] **Step 1:** Tests through `tadu.cli.main([...])` in a `git init` repo: `fact init --dir facts --write` creates `facts/tadu-facts.json` with `{"tadu": 2, "record": "fact", "name": "facts", "topics": {}, "predicates": {}}`; `fact add` with a declared predicate writes `facts/open/f-….json` and prints similar facts (same subject and predicate) first; without `--write` nothing is written; `fact source ID document --path p.txt --quote "…" --write` adds a source with `sha256`; `fact set ID title=New --write` works on a claimed fact and `fact set ID state=verified --write` is refused with exit 1; `fact check ID` prints each source's check and writes nothing; outside git, or with a `--dir` lacking a manifest, exit 2 with one stderr line and no files written. `save_fact`: interrupted move (destination present, source present) finishes on rerun; destination present with different content raises.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement. `tadu --help` lists `fact` after the operations; `test_task_golden` stays green except the intended `--help` change, which Task 0 does not capture.
- [ ] **Step 4:** Run the new tests and `tests/test_task_golden.py`. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): fact writer and init, add, source, set, check commands`.

### Task 8: `verify`, `refute`, `drop`

**Files:**
- Create: `tadu/run_fact_verify.py`, `tadu/run_fact_close.py` (refute and drop: one responsibility, closing without verifying), `tadu/supersede_problems.py`, tests.

**Interfaces:**
- Consumes: Tasks 5–7.
- Produces: `supersede_problems(index: FactIndex, fact: dict[str, object]) -> tuple[str, ...]`: target exists, same collection, subject and predicate, target `current` (not superseded, not claimed); called under the lock at verification. `verify` flow: refuse `--by agent:…`; re-run `check_source` on every source and refuse on V008, V009, V019, V020; store `checks` per document source (`{"hash": "ok", "quote": …}`); set `verified`, `verified_by`; compute `seal` last; `save_fact` with `previous`.

- [ ] **Step 1:** Tests: verify moves the file to `closed/` with a seal equal to `fact_seal` of the written content; `--by agent:claude` exits 1 and writes nothing; a changed evidence file exits 1 (V008); two claimed successors of one fact: the first verifies, the second is refused (target no longer current); refute without sources exits 1; drop with `--resolution` closes; rerunning `verify` after deleting the destination's source half-way (simulate by copying the closed file back into `open/`) finishes cleanly.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): verify, refute and drop`.

### Task 9: `list`, `show`, `cite`

**Files:**
- Create: `tadu/run_fact_list.py`, `tadu/run_fact_show.py`, `tadu/run_fact_cite.py`, `tadu/fact_line.py` (one-line text rendering of a fact with its status, value and `verified_by`, marking `attestation` sources), `tadu/fact_citing_documents.py`, `tadu/find_citations.py`, tests.

**Interfaces:**
- Consumes: Task 6; `fact_citing_documents(index: FactIndex, top: Path, fact_id: str) -> tuple[tuple[Path, int], ...]` scans every collection's `scan` files for `[[fact:<prefix>]]` resolving to `fact_id` (shared with Task 12 through `find_citations` defined there: implement `find_citations` here first, in `tadu/find_citations.py`, returning `(line_number, id_text, allow: bool)` triples for one text).
- Produces: `list` default shows `current`, `retracted` (labelled) and `claimed`; `--current`, `--stale`, `--claimed`, `--topic`, `--subject`, `--json` (a list of objects: the stored keys plus `status`); `show` prints the fact, successor, predecessor and citing documents; `cite` prints `[[fact:<full id>]]`. Repository-wide: all collections of the checkout.

- [ ] **Step 1:** Tests on a fixture with a chain and a retraction: default list contains the current and the retraction labelled `retracted`, not the superseded ones; `--json` statuses match `fact_status`; `show` of A names B as successor and lists a document citing A by an 8-hex prefix; `cite` prints the full id.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): list, show and cite`.

### Task 10: Doctor integration and per-file findings

**Files:**
- Create: `tadu/fact_file_findings.py` (V001–V006, V011, V012, V014, V015, V017, V018, V020, V021 for one collection), `tadu/fact_stale_findings.py` (V013), `tadu/fact_manifest_findings.py` (K001, K002), `tadu/checkout_fact_findings.py`, `tadu/fact_evidence_findings.py`, `tadu/task_checks_apply.py`, `tadu/fmt_fact_files.py`, tests; extend `tests/golden_repos.py` with `mixed_repo(tmp)` and `fact_only_repo(tmp)`.
- Modify: `tadu/root_findings.py` (skip task checks when `task_checks_apply(root)` is false), `tadu/run_doctor.py` (after root findings, add `checkout_fact_findings` once per distinct `checkout_top` of the roots, with `today`; `today` defaults to the local date when `None`), `tadu/run_fmt.py` (also call `fmt_fact_files` for the checkout of each root).

**Interfaces:**
- Produces:
  - `checkout_fact_findings(top: Path, today: date) -> tuple[Finding, ...]`: manifests, then each collection's file, stale, evidence (Task 11 adds history, Task 12 documents) findings, sorted by path then line then code.
  - `task_checks_apply(root: Path) -> bool`: false only when the root has no `todo/tadu.json`, no `TODO.md`, no `TODO_LOG.md`, and its checkout holds at least one fact manifest.
  - Evidence findings for verified facts reuse `check_source` (V008, V009, V010, V019, V020) in `tadu/fact_evidence_findings.py`.
  - `fmt_fact_files(top: Path, *, write: bool) -> tuple[Path, ...]`: rewrites fact files that are not in `canonical_fact_text` form (V003) only when their normal form, and so their seal, is unchanged; a file whose content would change is left alone and reported.

- [ ] **Step 1:** Tests: `fmt --write` on a verified fact with shuffled keys rewrites it, keeps its seal and leaves doctor clean; each code in this task's list from a minimal broken fixture, with exact code and severity; V012 for two current facts on one subject and predicate; V018 for one id in both folders; the golden suite run on `mixed_repo` matches the format-2 goldens for every task command except `doctor` and `prime`, whose outputs only add fact lines; `fact_only_repo` `doctor .` has no `T001`; a repo with neither keeps its `T001` golden.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run the new tests and `tests/test_task_golden.py`. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): doctor checks for collections and fact files`.

### Task 11: History checks (V007, V016, K003)

**Files:**
- Create: `tadu/verified_history.py`, `tadu/verified_version.py` (dataclass), `tadu/fact_history_findings.py`, `tadu/predicate_type_findings.py`, tests.
- Modify: `tadu/checkout_fact_findings.py` (append both).

**Interfaces:**
- Consumes: `run_git`, `git_checkout` (shallow flag), `parse_strict_json`, `fact_normal_form`.
- Produces:
  - `VerifiedVersion(fact_id: str, commit: str, normal_form: bytes)`.
  - `verified_history(top: Path, collection_dir: str) -> tuple[dict[str, VerifiedVersion], tuple[tuple[str, str, bytes | None], ...]]`: walks `git log --reverse --format=%H -- <collection_dir>` from `HEAD`; for each commit reads every `*.json` under the collection's `open/` and `closed/` at that commit (`git ls-tree -r --name-only`, `git show <commit>:<path>`), keyed by the `id` inside the file, not the path. Returns the first verified version of every id, and every later `(commit, id, normal_form or None if absent)` observation.
  - `fact_history_findings(top: Path, collection: FactCollection, working: dict[str, dict[str, object]]) -> tuple[Finding, ...]`: V007 when a later commit or the working tree differs from the first verified normal form, lacks the id, or holds it in another state, naming the first offending commit (or `working tree`); V016 once when `git_checkout(top)` reports shallow or `git log` has no commits.
  - `predicate_type_findings(...)`: K003 when the manifest's current type for a predicate differs from its type in the commit where a verified fact using it was first recorded.

- [ ] **Step 1:** Tests with real commits in `tmp_path`: verify and commit, then (a) edit and reseal without committing: V007 `working tree`; (b) edit, commit, revert, commit: V007 names the first edit commit; (c) delete and commit: V007; (d) move the file to `open/` with state `claimed` and commit: V007; (e) delete the whole collection directory: V007 for each id; (f) an uncommitted verified fact: no V007; (g) `git clone --depth 1` of the repo: V016 once and no V007; (h) change a used predicate's type: K003; (i) merge of two branches each adding a different verified fact: no finding.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement. Batch reads with one `git cat-file --batch` process per collection if the per-file `git show` makes the test suite exceed its time budget.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): sealed history checks by fact id`.

### Task 12: Document scan (D001–D006)

**Files:**
- Create: `tadu/fact_document_findings.py`, `tadu/scanned_documents.py`, tests (and `tadu/find_citations.py` from Task 9 is reused).
- Modify: `tadu/checkout_fact_findings.py`.

**Interfaces:**
- Produces: `scanned_documents(top: Path, collection: FactCollection) -> tuple[Path, ...]` (tracked and untracked-not-ignored files matching `scan` minus `scan_exclude`); `fact_document_findings(top: Path, index: FactIndex, today: date) -> tuple[Finding, ...]`: per file, skip when its first line is `<!-- tadu:frozen -->` and D006 above 2 000 000 bytes; D001 unknown or ambiguous citation or allow marker (message lists candidates); D002 claimed, refuted or dropped; D003 superseded, naming the successor; D004 stale; D005 a line matching a tripwire of a current verified fact of the collection whose scan includes the file, unless the line holds `<!-- tadu:allow <id or prefix> -->` resolving to that fact. A retracted fact cited is clean.

- [ ] **Step 1:** Tests: the spec's example tripwire matches "We are still waiting for the authority's letter" and "the letter is pending"; the same line with an allow marker is clean; the line in a `scan_exclude` file is clean; a frozen file is clean; a citation of A after B supersedes it gives D003 naming B; a citation of the retraction is clean; an ambiguous 8-hex prefix gives D001 with both ids; a 3 MB file gives D006.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): citation and tripwire checks over documents`.

### Task 13: `prime` lines and MCP tools

**Files:**
- Create: `tadu/prime_fact_lines.py`, `tadu/fact_tools.py`, `tadu/fact_tool_call.py`, `tadu/scope_has_facts.py`, tests.
- Modify: `tadu/run_prime.py` (print `prime_fact_lines` after the briefing when non-empty), `tadu/run_mcp.py` (when `scope_has_facts(scope)`: `tools = {**operation_tools(args.allow), **FACT_TOOLS}` and route `fact_list` / `fact_show` to `fact_tool_call`; otherwise unchanged).

**Interfaces:**
- Produces: `prime_fact_lines(tops: tuple[Path, ...], today: date) -> tuple[str, ...]`, one line per collection: `Facts <name> (<relative dir>): N current, N retracted, N stale, N claimed. Read them with \`tadu fact list --current --dir <dir>\`; state a fact only from that list, with its citation.`; `FACT_TOOLS: dict[str, dict[str, object]]` with read-only annotations (same shape as `operation_tool` output); `fact_tool_call(name: str, arguments: object, host: OperationHost) -> dict[str, object]` building argv `["fact", "list", ...]` or `["fact", "show", id]` explicitly and running it with `captured_run(host.main, argv)` under `OPERATION_LOCK`; `scope_has_facts(scope: Scope) -> bool`. `run_prime` derives `tops` from the same roots it reads (`scope_roots` for a workspace, else its paths), each mapped through `checkout_top` and deduplicated.

- [ ] **Step 1:** Tests: prime on the mixed repo prints the golden task briefing followed by exactly one fact line; prime on a format-2 repo without facts matches its golden; MCP `tools/list` without facts equals the Task 0 golden; with facts it adds exactly `fact_list` and `fact_show`; `tools/call fact_show` returns the same text as `tadu fact show`; `board_payload` is unchanged in both.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: PASS.
- [ ] **Step 5:** Gate, commit: `feat(fact): prime summary and read-only MCP tools`.

### Task 14: Spec, docs and the acceptance fixture

**Files:**
- Create: `spec/facts-format.md` (normative text derived from the design's Stage 1 sections), `spec/fact.v1.schema.json`, `spec/fact-collection.v1.schema.json`, `tests/test_fact_schema_agreement.py` (structure only: keys, types, enums, per-state required keys agree with `FACT_KEY_ORDER`, `fact_problems` and the loader), `tests/test_facts_acceptance.py`.
- Modify: `docs/doctor.md` (K, V and D tables), `docs/commands.md` (`tadu fact` section, including that `--by` is declared attribution and what the document scan cannot catch), `README.md` (one paragraph), `CHANGELOG.md` (Unreleased: Added), `docs/superpowers/specs/2026-12-12-record-types-and-facts-design.md` (status line: approved 2026-12-12).

- [ ] **Step 1:** Write `test_facts_acceptance.py` exactly as the spec's "Acceptance" section lists, one test function driving one git repository through every step via `tadu.cli.main`, asserting the `fact list --json` statuses and the exact `doctor --json` codes after each step.
- [ ] **Step 2:** Run it. Expected: PASS (the behaviour exists from Tasks 1–13); any failure is a bug in the owning task's code, fixed there with its own test first.
- [ ] **Step 3:** Write the spec, schema and docs files; run `uv run pytest tests/test_fact_schema_agreement.py -v`. Expected: PASS.
- [ ] **Step 4:** Run the full gate and `uv run pytest tests/test_crash.py -v`. Expected: PASS.
- [ ] **Step 5:** Commit: `docs(fact): facts format spec, schemas, doctor codes and acceptance test`.

---

## Out of this plan

- Stage 2 (the first private user) is a separate plan in that private repository: create its collection, extract and verify facts, freeze old reports, add the agent rule. Not to be written here (public repository).
- Stages 3–5 (lead, core extraction, tasks onto the core) get their own designs and plans.
