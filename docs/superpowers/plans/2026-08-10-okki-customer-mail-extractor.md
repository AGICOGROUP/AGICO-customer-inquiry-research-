# OKKI Customer Mail Extractor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create, install, validate, and package a standalone Codex skill that extracts a customer's OKKI timeline email bodies through the proven next-message workflow in under three minutes for 30 messages under normal conditions.

**Architecture:** Keep triggering and outcome rules in `SKILL.md`; keep fragile OKKI selectors, browser loop, load gates, output schema, and verification recipe in one direct reference. Install the skill under the Codex personal skills directory and create a ZIP copy in the workspace for delivery.

**Tech Stack:** Codex Agent Skills, Markdown, YAML, Chrome browser-control plugin, Playwright-compatible browser API, PowerShell ZIP packaging.

## Global Constraints

- Extract only email data from the explicitly selected OKKI customer.
- Do not research the customer, draft replies, send messages, or change CRM records.
- Use the page's available count; never duplicate or mix customer emails to reach a requested number.
- Require changed mail ID, refreshed body, non-empty subject/body, and stable body before advancing.
- Validate every saved body against the browser result before claiming completion.

---

### Task 1: Initialize the skill package

**Files:**
- Create: `C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor/SKILL.md`
- Create: `C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor/agents/openai.yaml`
- Create: `C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor/references/okki-customer-mail-workflow.md`

**Interfaces:**
- Consumes: approved design at `docs/superpowers/specs/2026-08-10-okki-customer-mail-extractor-design.md`
- Produces: a discoverable personal skill folder named `okki-customer-mail-extractor`

- [ ] **Step 1: Record the failing baseline**

Use the observed pre-skill Forest Links run: total 5m45s, repeated selector exploration, `contentDocument` returning unusable data, and multiple batch interruptions. This proves the current reusable skill is missing.

- [ ] **Step 2: Initialize the skill skeleton**

Run `init_skill.py okki-customer-mail-extractor --path C:/Users/Administrator/.codex/skills --resources references` with Chinese display metadata.

- [ ] **Step 3: Verify the skeleton exists**

Run `Get-ChildItem -Recurse C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor` and require the three files above.

### Task 2: Implement the proven extraction contract

**Files:**
- Modify: `C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor/SKILL.md`
- Modify: `C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor/references/okki-customer-mail-workflow.md`
- Modify: `C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor/agents/openai.yaml`

**Interfaces:**
- Consumes: OKKI customer heading, customer number, `往来邮件(N)` count, browser tab binding
- Produces: ordered records `{mail_id, subject, time, direction, attachments, body, body_chars}` and a verified Markdown file

- [ ] **Step 1: Write the main skill contract**

Specify scope, required browser sub-skill, quick workflow, stopping rules, performance target, and concise final delivery.

- [ ] **Step 2: Write the low-freedom browser reference**

Include `.mail-previewer-drawer-header .mail-paging-btn.right-btn`, `.mail-previewer-drawer`, `a[href*="/pro/mail/detail"]`, `frameLocator('.mail-previewer-drawer iframe').locator('body').innerText()`, the next-button loop, 15-second per-message deadline, two-read stability gate, output layout, and SHA-256 verification recipe.

- [ ] **Step 3: Keep UI metadata synchronized**

Set display name `OKKI 客户邮件正文提取`, concise description, and a default prompt that asks for customer name and maximum email count.

### Task 3: Validate and forward-test

**Files:**
- Test: `C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor/SKILL.md`
- Test: `C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor/references/okki-customer-mail-workflow.md`

**Interfaces:**
- Consumes: completed skill package and actual Forest Links/Musram trace facts
- Produces: validation evidence with zero placeholders and required selectors/load gates present

- [ ] **Step 1: Run structural validation**

Run `quick_validate.py C:/Users/Administrator/.codex/skills/okki-customer-mail-extractor`; expected result: valid skill.

- [ ] **Step 2: Run static contract checks**

Require the exact next-button selector, iframe `frameLocator`, mail ID change, body stability, 15-second timeout, unique ID check, SHA-256 check, and three-minute target.

- [ ] **Step 3: Forward-test with a fresh agent**

Give only the new skill and a synthetic request to extract 30 customer timeline emails. Confirm the agent selects the next-message loop, does not return to the list per email, and does not use `contentDocument` as the primary body path.

### Task 4: Package and deliver

**Files:**
- Create: `D:/AGICO-Customer-Inquiry-Research/dist/okki-customer-mail-extractor.zip`

**Interfaces:**
- Consumes: validated installed skill directory
- Produces: portable ZIP containing one skill folder with three files

- [ ] **Step 1: Create the ZIP**

Compress the installed `okki-customer-mail-extractor` directory into `dist/okki-customer-mail-extractor.zip`.

- [ ] **Step 2: Verify package contents**

List the ZIP entries and require `SKILL.md`, `agents/openai.yaml`, and `references/okki-customer-mail-workflow.md` with no unrelated files.

- [ ] **Step 3: Deliver clickable paths**

Return links to the installed `SKILL.md` and ZIP, plus the validation result and exact file count.
