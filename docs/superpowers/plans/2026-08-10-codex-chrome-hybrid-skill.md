# AGICO Codex Chrome Hybrid Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Codex-native AGICO inquiry skill that uses Chrome plus validated OKKI page-context APIs, with UI fallback and safe local persistence.

**Architecture:** Keep `SKILL.md` as a short router. Put Chrome/API details, research rules, and report schema in separate references. Use deterministic Python scripts for SQLite state and structured run logs, covered by unit and contract tests.

**Tech Stack:** Markdown skill package, Codex Browser/Chrome, page-context JavaScript `fetch`, Python 3 standard library (`sqlite3`, `json`, `unittest`), HTML/CSS.

## Global Constraints

- Scan the inbox for the latest 15 days.
- Require the “接收分发邮件” tag, `reply_flag=0`, and a non-reply subject.
- Process at most 10 inquiries per run.
- Never click Send; only save a reply draft after research.
- Treat sanctions work as public-list screening, not legal clearance.
- Use mail ID as the primary deduplication key.
- Use asynchronous page-context requests with concurrency 1; stop on 403/429 or contract mismatch.
- Fall back to visible Chrome UI when the fast API path is unavailable.

---

### Task 1: Package Contract and Skeleton

**Files:**
- Create: `agico-customer-inquiry-research/tests/test_skill_contract.py`
- Create: `agico-customer-inquiry-research/agents/openai.yaml`
- Create: `agico-customer-inquiry-research/SKILL.md`

**Interfaces:**
- Consumes: Codex skill discovery contract.
- Produces: discoverable skill named `agico-customer-inquiry-research` and direct references to every bundled resource.

- [ ] **Step 1: Write the failing contract test**

```python
def test_skill_contract():
    text = SKILL.read_text(encoding="utf-8")
    assert "name: agico-customer-inquiry-research" in text
    assert "15 天" in text
    assert "最多 10" in text
    assert "不得点击发送" in text
    assert len(text.splitlines()) <= 500
```

- [ ] **Step 2: Run the test and verify RED**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Expected: FAIL because the package does not exist.

- [ ] **Step 3: Create the minimal package contract**

Create valid two-field YAML frontmatter, the six-stage workflow, explicit API/UI branch predicates, resource routing, and Chrome prerequisite. Generate `agents/openai.yaml` with display name, short description, and default prompt matching the skill.

- [ ] **Step 4: Run the contract test and verify GREEN**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Expected: PASS for contract assertions implemented so far.

### Task 2: Safe Persistence Scripts

**Files:**
- Create: `agico-customer-inquiry-research/scripts/customer_db.py`
- Create: `agico-customer-inquiry-research/scripts/run_log.py`
- Create: `agico-customer-inquiry-research/tests/test_customer_db.py`
- Create: `agico-customer-inquiry-research/tests/test_run_log.py`

**Interfaces:**
- Produces: `customer_db.py check|add|list --db PATH`; `run_log.py new|phase|finish|read --log PATH`.
- Guarantees: `mail_id` uniqueness and `run_id`-scoped status updates.

- [ ] **Step 1: Write failing database tests**

```python
def test_same_company_different_mail_ids_do_not_overwrite(self):
    add(self.db, "m1", "A", "a@example.com", "ACME", "r1.html", "5.0", "P3")
    add(self.db, "m2", "B", "b@example.com", "ACME", "r2.html", "6.0", "P2")
    self.assertEqual(2, len(list_records(self.db)))

def test_same_mail_id_updates_one_record(self):
    add(self.db, "m1", "A", "a@example.com", "ACME", "r1.html", "5.0", "P3")
    add(self.db, "m1", "A", "a@example.com", "ACME", "r2.html", "6.0", "P2")
    rows = list_records(self.db)
    self.assertEqual(1, len(rows))
    self.assertEqual("r2.html", rows[0]["report_path"])
```

- [ ] **Step 2: Write failing run-log isolation test**

```python
def test_finish_changes_only_current_run(self):
    first = new_run(self.log)
    second = new_run(self.log)
    finish_run(self.log, second, "done")
    records = read_records(self.log)
    self.assertEqual("running", records[0]["status"])
    self.assertEqual("completed", records[1]["status"])
```

- [ ] **Step 3: Run tests and verify RED**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Expected: FAIL because modules/functions are absent.

- [ ] **Step 4: Implement minimal scripts**

Use SQLite `INSERT ... ON CONFLICT(mail_id) DO UPDATE` for inquiries. Use JSON Lines with a unique UUID `run_id`; append immutable events and compute current status when reading instead of replacing historical text.

- [ ] **Step 5: Run tests and verify GREEN**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Expected: all persistence tests PASS.

### Task 3: Chrome/API Workflow and Research Resources

**Files:**
- Create: `agico-customer-inquiry-research/references/okki-chrome-workflow.md`
- Create: `agico-customer-inquiry-research/references/research-and-scoring.md`
- Create: `agico-customer-inquiry-research/references/report-schema.md`
- Create: `agico-customer-inquiry-research/tests/fixtures/mail-list.json`
- Create: `agico-customer-inquiry-research/tests/fixtures/mail-detail.json`
- Extend: `agico-customer-inquiry-research/tests/test_skill_contract.py`

**Interfaces:**
- Produces: a page-context JavaScript snippet returning `{mode, candidates, errors}` and an observable fallback decision.
- Contract: list response has an array, candidate ID, tag list, subject, and reply state; detail response has plain text or HTML.

- [ ] **Step 1: Add failing resource/contract assertions**

Assert every referenced file exists, old runtime names (`browser_console`, `sessions_spawn`, `workspace_memory`, `present_files`) are absent, and forbidden sync XHR is absent.

- [ ] **Step 2: Run tests and verify RED**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Expected: FAIL for missing references and fixtures.

- [ ] **Step 3: Write the minimal resources**

Document Chrome selection, same-origin awaited `fetch`, runtime contract validation, sequential detail requests, stop conditions, and visible-UI fallback. Define source hierarchy, identity-confidence rules, six-dimension score, P1–P4 labels, and report evidence fields.

- [ ] **Step 4: Run tests and verify GREEN**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Expected: all resource and contract tests PASS.

### Task 4: HTML Report Asset

**Files:**
- Create: `agico-customer-inquiry-research/assets/report-template.html`
- Extend: `agico-customer-inquiry-research/tests/test_skill_contract.py`

**Interfaces:**
- Consumes: report-schema fields.
- Produces: printable Chinese HTML with nine numbered sections and no real customer PII.

- [ ] **Step 1: Add failing template assertions**

Assert UTF-8 metadata, nine numbered section headings, print CSS, placeholder-only email, source links, and no known sample email/name.

- [ ] **Step 2: Run tests and verify RED**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Expected: FAIL because the template is absent.

- [ ] **Step 3: Implement the minimal template**

Create a responsive, printable template with escaped placeholders for identity, evidence, screening, scoring, strategy, reply draft, sources, and limitations.

- [ ] **Step 4: Run tests and verify GREEN**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Expected: all tests PASS.

### Task 5: Validation, Installation, and Chrome Smoke Test

**Files:**
- Validate: `agico-customer-inquiry-research/`
- Install copy: `C:/Users/Administrator/.codex/skills/agico-customer-inquiry-research/`

**Interfaces:**
- Produces: installed Codex skill and read-only smoke-test evidence.

- [ ] **Step 1: Run full automated verification**

Run: `python -m unittest discover -s agico-customer-inquiry-research/tests -v`
Run: `quick_validate.py agico-customer-inquiry-research`
Run: `git diff --check`
Expected: zero failures/errors.

- [ ] **Step 2: Install the verified package**

Copy only the verified skill directory to the personal Codex skills directory. Do not install tests if the validator or runtime excludes them.

- [ ] **Step 3: Connect to explicit Chrome and read its complete control documentation**

Use the Browser skill’s Chrome selection flow. If unavailable, stop and report the extension connection issue.

- [ ] **Step 4: Execute read-only one-message smoke test**

Open or reuse OKKI CRM, verify login, run the list contract check, select at most one candidate, fetch its detail, and compare tag/reply/body fields with the visible UI. Do not write a draft and do not send.

- [ ] **Step 5: Record actual result**

Report API mode or UI fallback, candidate count, contract status, elapsed time, and any schema difference. Do not expose the email body or customer PII in the final response.
