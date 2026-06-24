# US Category Matching Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI that matches non-US category rows to the US knowledge-base category via Volcengine Knowledge Base API and exports the required Excel deliverable.

**Architecture:** Keep file parsing, API access, response parsing, caching, and Excel writing in separate modules so the non-network logic is testable without credentials. The CLI composes these modules and supports dry runs, cached resumes, and configurable input/output paths.

**Tech Stack:** Python 3.9+, pandas/openpyxl for `.xlsx`, requests for HTTP, pytest for tests.

---

### Task 1: Core Data Transformations

**Files:**
- Create: `tests/test_core.py`
- Create: `src/us_match_leimu/core.py`
- Create: `src/us_match_leimu/__init__.py`

- [x] **Step 1: Write failing tests**

Cover station parsing, ID splitting, input file discovery, and API response ID extraction.

- [x] **Step 2: Run tests and verify failure**

Run: `python -m pytest tests/test_core.py -q`

Expected: fails with `ModuleNotFoundError: No module named 'us_match_leimu'`.

- [ ] **Step 3: Implement minimal core code**

Add pure functions for station parsing, ID split, file discovery, and response parsing.

- [ ] **Step 4: Run tests and verify pass**

Run: `python -m pytest tests/test_core.py -q`

Expected: all tests pass.

### Task 2: API Client and Pipeline

**Files:**
- Create: `tests/test_pipeline.py`
- Create: `src/us_match_leimu/volc_client.py`
- Create: `src/us_match_leimu/pipeline.py`

- [ ] **Step 1: Write failing tests**

Cover matching a tiny workbook with a fake client and writing normalized rows.

- [ ] **Step 2: Run tests and verify failure**

Run: `python -m pytest tests/test_pipeline.py -q`

Expected: fails because pipeline functions do not exist.

- [ ] **Step 3: Implement API client and pipeline**

Use Bearer API key, configurable service resource ID, JSON cache, retry-friendly exceptions, and fake-client-compatible interface.

- [ ] **Step 4: Run tests and verify pass**

Run: `python -m pytest tests/test_pipeline.py -q`

Expected: all tests pass.

### Task 3: CLI, Packaging, and Documentation

**Files:**
- Create: `src/us_match_leimu/cli.py`
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `.gitignore`
- Create: `README.md`

- [ ] **Step 1: Add CLI tests or smoke command**

Verify `python -m us_match_leimu.cli --help` exits successfully after package setup.

- [ ] **Step 2: Implement CLI and docs**

Expose `run`, `--input-dir`, `--output`, `--cache`, `--dry-run`, `--limit`, and `--include-us`.

- [ ] **Step 3: Run verification**

Run:

```powershell
python -m pytest -q
python -m us_match_leimu.cli --help
python -m us_match_leimu.cli run --input-dir "..\交付物2\三级类目" --output "sample_output.xlsx" --dry-run --limit 5
```

Expected: tests pass, help renders, dry-run writes a sample workbook without network access.

### Task 4: GitHub Push

**Files:**
- All project files

- [ ] **Step 1: Confirm no secrets**

Run: `rg -n "apikey|Bearer|gho_|your apikey|VOLCENGINE_KB_API_KEY|AKIA|secret" .`

Expected: only safe docs/example references.

- [ ] **Step 2: Commit and push**

Run:

```powershell
git add .
git commit -m "feat: add US category matching pipeline"
git push origin main
```

Expected: push succeeds to `AmierHan030121/US_match_leimu.git`.
