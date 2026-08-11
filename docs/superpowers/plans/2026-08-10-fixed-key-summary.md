# Fixed Key Summary Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在所有客户背调 HTML 中固定加入 3×2「关键信息摘要」，并将右上角客户分级改为纯彩色文字。

**Architecture:** 以 `assets/report_template.html` 作为唯一结构源，新增六个必填摘要占位符；`validate.py` 将六格数量、标题顺序、占位符清理和纯文字分级设为硬校验。工作区 Skill 与已安装 Skill 同步，当前 F Kneifel 报告和可分享版使用同一结构更新。

**Tech Stack:** HTML5、CSS3、Python 3 标准库、现有 Skill 校验器。

## Global Constraints

- 摘要始终为 3 列×2 行、恰好 6 格，移动端仅改为单列，不改变字段顺序。
- 字段固定为：客户类型、核心需求、采购参数、身份核验、付款建议、下一动作。
- 缺失信息写“数据暂缺”，不得删除、调序、改名或增加字段。
- 客户分级仅保留文字；P1 绿、P2 蓝、P3 橙、P4 红，不显示信号灯、胶囊背景、边框或阴影。
- 不改变左侧评分圆环、六维评分算法、九章正文和来源列表。
- 不使用 computer-use。

---

### Task 1: 固定模板结构与硬校验

**Files:**
- Create: `tests/test_fixed_key_summary_template.py`
- Modify: `agico-customer-inquiry-research/assets/report_template.html`
- Modify: `agico-customer-inquiry-research/validate.py`
- Modify: `agico-customer-inquiry-research/SKILL.md`
- Sync: `C:/Users/Administrator/.codex/skills/agico-customer-inquiry-research/`

**Interfaces:**
- Consumes: 现有 `{{VALUE_SCORE_GAUGE_COLOR}}`、`{{RISK_STATUS_TEXT}}` 和报告模板占位符替换流程。
- Produces: 六个 `SUMMARY_*` 占位符、六个 `data-summary-item` 节点和 `check_key_summary(html)` 硬校验。

- [ ] **Step 1: 写结构失败测试**

  用 `HTMLParser` 读取真实模板，断言恰好六个摘要项、标题与占位符按固定顺序出现；断言存在 `risk-status-text`，且不存在 `risk-dot`、`risk-status-pill` 和 `executive-strip`。

- [ ] **Step 2: 运行测试确认 RED**

  Run: `python tests/test_fixed_key_summary_template.py`

  Expected: FAIL，指出模板缺少固定摘要结构或仍存在信号灯。

- [ ] **Step 3: 实现最小模板与校验器改动**

  在综合评分总览前插入固定六格；分级文字颜色复用 `{{VALUE_SCORE_GAUGE_COLOR}}`。在 `validate.py` 新增 `check_key_summary(html)`，检查数量、标题顺序、六个摘要值非空且无残留占位符，并禁止旧信号灯/胶囊结构。

- [ ] **Step 4: 固化 Skill 生成规则并同步安装副本**

  在 `SKILL.md` 明确六字段、短句、缺省值和禁止变更规则；将模板、校验器和 Skill 文档同步到已安装目录。

- [ ] **Step 5: 运行模板与 Skill 验证**

  Run: `python tests/test_fixed_key_summary_template.py`

  Expected: PASS。

  Run: `python C:/Users/Administrator/.codex/skills/.system/skill-creator/scripts/quick_validate.py C:/Users/Administrator/.codex/skills/agico-customer-inquiry-research`

  Expected: `Skill is valid!`

---

### Task 2: 更新当前报告与可分享版本

**Files:**
- Modify: `report_builders/build_f_kneifel_report.py`
- Modify: `report_builders/make_shareable_f_kneifel.py`
- Modify: `reports/F_Kneifel_个人买家_背调报告_v1_20260810.html`
- Modify: `reports/F_Kneifel_个人买家_背调报告_v1_20260810_可分享本地版.html`
- Modify: `tests/test_f_kneifel_summary_visual.py`

**Interfaces:**
- Consumes: Task 1 的六个 `SUMMARY_*` 占位符与 `check_key_summary(html)`。
- Produces: 当前客户的六条摘要值，以及无外部资源依赖的本地分享 HTML。

- [ ] **Step 1: 将当前报告测试改为新合同并确认 RED**

  断言固定六格及当前客户六条摘要文本，断言右上角只有橙色分级文字、评分圆环和九章标题仍存在。运行 `python tests/test_f_kneifel_summary_visual.py`，预期旧报告因胶囊/三卡结构失败。

- [ ] **Step 2: 更新生成器和当前报告**

  为 F Kneifel 填入已确认的六条摘要，移除旧 `executive-strip` 与 `risk-dot`，保留 4.0 分圆环、六维表格和正文。

- [ ] **Step 3: 生成可分享本地版**

  让分享版脚本读取当前工作树报告和校验器，嵌入背景图并拒绝任何外部图片、脚本或样式依赖。

- [ ] **Step 4: 运行报告验证**

  Run: `python tests/test_f_kneifel_summary_visual.py`

  Expected: PASS。

  Run: `python agico-customer-inquiry-research/validate.py reports/F_Kneifel_个人买家_背调报告_v1_20260810.html`

  Expected: Exit Code 0。

  Run: `python agico-customer-inquiry-research/validate.py reports/F_Kneifel_个人买家_背调报告_v1_20260810_可分享本地版.html`

  Expected: Exit Code 0，且外部资源扫描为 0。

- [ ] **Step 5: 视觉抽查**

  用本地无头浏览器渲染桌面和移动端截图，确认六格顺序、分级文字对齐、圆环不变且无横向溢出。

