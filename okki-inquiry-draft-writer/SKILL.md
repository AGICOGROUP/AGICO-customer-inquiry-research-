---
name: okki-inquiry-draft-writer
description: Use when approved inquiry reply bodies must be written into matching OKKI CRM “接收分发邮件” reply drafts, especially when multiple frozen emails require strict serial processing without sending.
---

# OKKI Inquiry Draft Writer

## Core contract

> **全局执行命令：本命令对主 Agent、执行 Agent 和所有子代理同样生效。被委派的 Agent 或子代理必须先完整读取本 Skill。CSS locator 是唯一定位依据，并且仅在 `count() === 1` 后执行；必须严格按照本 Skill 的顺序、步骤、校验和成功判据执行。不得自行试验、替换或发明其他点击方案，也不得跳过、合并或重排步骤。定位失败时不得切换方案：只按本 Skill 规定等待或记录当前邮件失败。**

Write approved `REPLY_EMAIL_BODY` values into OKKI reply drafts in the exact `frozen_list` order. This skill only performs CRM writeback; it does not research customers, generate reports, change recipients or send email.

**只能由一个 Agent 串行执行。** Never assign different emails to parallel agents or operate multiple reply pages at once.

Input item:

```text
{name, sender, subject, list_time, mail_id, REPLY_EMAIL_BODY}
```

Success result:

```text
{mail_id, subject, status: "draft_saved"}
```

Failure result:

```text
{mail_id, subject, status: "failed", failed_step, reason}
```

## Single allowed locating method

Use the authenticated Chrome/browser-plugin tab and its CSS locator API. Use DOM/SVG features only.

| Target | Context | Locator |
|---|---|---|
| Frozen email row | Main page DOM | `.mail-list-item-wrapper`, filtered by frozen subject plus name/sender/time |
| Subject inside row（打开邮件的唯一点击目标） | Main page DOM | `.subject`（JS click 已验证有效，见"点击执行规则"） |
| Detail mail ID | Main page DOM | `.mail-detail-fixed-header a[href*="mail_id"]` |
| Reply button | 主题行容器 `.mail-detail-fixed-header` 内 | 与主题（subject）**同一行**的 6 按钮行中**从左到右第 4 个**（固定/新窗口打开/AI总结/**回复**/回复全部/功能）；CSS：`.mail-detail-fixed-header button:has(svg[viewBox="0 0 48 48"] path[d*="M44 40.836"])`；count()===1 且确认非"功能"按钮 |
| Reply SVG signature | 主题行容器 `.mail-detail-fixed-header` 内 | `.mail-detail-fixed-header button svg[viewBox="0 0 48 48"] path[d*="M44 40.836"]` |
| Warning confirmation | Top-level visible dialog | dialog containing the phishing warning, then its button named `知道了` |
| Editor iframe | Main page DOM | `#mail_editor_ifr` |
| Writable reply body | iframe DOM | `frameLocator('#mail_editor_ifr').locator('.reply-body')` |
| Save draft | Main page DOM | `#report-stat-edit-toolbar-draft` |
| Send, forbidden | Main page DOM | `#report-stat-edit-toolbar-send` |

Before every click or fill, require `count() === 1`. A zero count means observe/wait for the same selector; a count above one means stop that email and record failure.

### ⚠️ 行勾选陷阱（2026-08-14 实测，必读）

OKKI 邮件列表行的 ARIA 树（snapshot）中，**唯一的可交互 ref 是行首 checkbox**；`.subject` 是 `<span>`，在 snapshot 中没有独立 ref。因此：

- **严禁**点击"行的 ref"来打开邮件——任何行 ref 点击都会变成勾选该邮件，而不是打开详情。
- **严禁**点击 `.mail-list-item-checkbox` / `input[type="checkbox"]` / 行选择器。
- 打开邮件 = 只点击行内 `.subject`（CSS 定位，与阶段0的进入流程完全一致）。

### ⚠️ 回复按钮位置陷阱（2026-08-18 用户确认截图，必读）

- 回复按钮**不在**邮件工具栏或其他区域，而是在邮件详情页**与主题（subject）同一行**的按钮行内。
- 该行共 **6 个按钮，从左到右：固定、新窗口打开、AI总结、回复、回复全部、功能**。
- **"功能"按钮是三个小点（⋯），不是回复按钮**——历史"JS click 无反应"的根因候选：选择器匹配/人工识别把"功能"按钮当成了回复按钮。
- 回复按钮 = **第 4 个** = "功能"前方第 2 个（AI总结之后、回复全部之前）。
- 定位必须限定在主题行容器（`.mail-detail-fixed-header`）内；若匹配 count>1、或确认元素 aria-label/title 含"功能/更多"而非"回复"，立即停止该封。

### 点击执行规则（按动作类型分流，2026-08-14 实测结论）

| 动作类型 | 有效点击方式 | 说明 |
|---|---|---|
| 打开邮件（列表→详情）、点击"下一封" | **CSS 定位 + JS `.click()` 直接可用** | SPA 内部状态切换，OKKI 接受 JS click；阶段0/6 多次验证有效 |
| 回复按钮、存草稿按钮 | **必须可信点击**；JS `.click()` 会被 OKKI 拒绝（实测：点击后编辑器不打开） | 见下方 aria-label 桥接法 |

**aria-label 桥接法（无 playwright 原生点击 API 环境下的标准可信点击方案）：**

1. 先用 CSS 定位目标按钮，验证 `count() === 1`。
2. 用 browser_console 给该按钮临时设置唯一标识：`el.setAttribute('aria-label','REPLY_BUTTON_TARGET')`（存草稿用 `DRAFT_SAVE_TARGET`）。
3. 立即执行最新一次 browser_snapshot，在该 snapshot 中查找 `aria-label` 文本对应的 ref（如 `button "REPLY_BUTTON_TARGET" [ref=e84]`）。
4. 对该 ref 执行一次 browser_click（可信点击）。点击后临时 aria-label 无功能影响，无需清理。
5. 严禁跨 snapshot 复用 ref；页面状态变化后必须重新 CSS 定位、重新桥接、重新取 ref。

**CSS→ref 映射一致性校验（必须执行）：** 若要用 ref 点击，先验证该 ref 对应元素的文本/类名/aria-label **就是** CSS 定位的那个目标元素；仅验证"行/元素唯一"不等于"ref 指向正确"。映射方向必须是"CSS 定位元素 → 找同一元素的 ref"，严禁"从 snapshot 挑一个看起来像目标的 ref 反推"。

点击执行顺序固定如下：

1. 打开邮件 / 下一封（SPA 状态切换）：CSS 定位 `.subject` / `.tool-bar-paging .right-btn button` → `count()===1` → JS `.click()`。
2. 回复按钮进入方式（2026-08-18 起）：**默认 URL 直达（步骤 4，主路径，已实测 3/3 稳定）**；CSS 定位 + 可信点击（步骤 4b）为备选，仅在平台快照恢复详情区覆盖或提供坐标鼠标原子时使用。存草稿按钮：CSS 定位 → `count()===1` → JS click（实测有效）。
3. 禁止用 JS `.click()` 或合成 pointer/mouse 事件点击回复按钮/存草稿按钮（OKKI 会拒绝）。
4. 禁止按按钮顺序猜 ref，禁止跨 snapshot 复用 ref；页面状态变化后必须重新观察、重新进行 CSS 唯一定位和映射。

不得使用坐标点击，不得按“第 N 个按钮”推断目标，不得切换到 Computer Use。

## Serial workflow

For each `frozen_list` item, finish all steps before starting the next item:

1. **默认新建专用 OKKI 标签执行（2026-08-14 起为默认方式）**：用浏览器工具**新建一个专用 OKKI 标签**（browser_open 新标签）并导航到 `https://crm.xiaoman.cn/pro/mail/tag?tag_id=2`，等 `.mail-list-item-wrapper` 出现。**不关闭、不操作任何用户已打开的标签**（用户标签可能正在编辑内容，误关有数据丢失风险）；权限被拒（user_denied）时同样只新建专用标签，不等待用户操作。全程使用该专用标签串行处理，不跨标签。
2. **打开邮件（复刻阶段0进入流程，两者完全一致）：** Filter rows using frozen `subject` plus available `name`/`sender`/`list_time`; CSS 定位行内 `.subject`（禁止点击行 checkbox/行选择器），`count()===1` 后 JS click `.subject` 打开详情。
3. Read the detail subject and extract `mail_id` from `.mail-detail-fixed-header a[href*="mail_id"]`. Both must match the frozen item. Otherwise stop this item.
4. **进入回复编辑器（主路径：URL 直达，2026-08-18 起为首选）**：直接导航到 `https://crm.xiaoman.cn/pro/mail/edit?type=reply&mail_id=<mail_id>`。前置校验：导航前必须已核对详情页 `mail_id` 与冻结项一致（步骤 3）；导航后必须核验：① URL 含 `type=reply&mail_id=<同一 mail_id>`，② 编辑器出现（`#mail_editor_ifr`），③ 收件人与主题与原邮件匹配。任一不符 → 停止该封记录 failed。该路径已实测 3/3 稳定；后续全部校验（弹窗/正文/保存/草稿箱终检）原样执行。
4b. **备选路径：CSS 定位回复按钮 + 可信点击（保留，平台修复快照 v2 后自动可用）**：回复按钮在主题行容器 `.mail-detail-fixed-header` 内，与主题同一行，6 按钮行从左到右第 4 个（固定/新窗口打开/AI总结/**回复**/回复全部/功能）；"功能"按钮是三个小点（⋯），不是回复按钮。CSS：`.mail-detail-fixed-header button:has(svg[viewBox="0 0 48 48"] path[d*="M44 40.836"])`，`count()===1` 且 aria-label/title 非"功能/更多"后，优先原生可信点击；无原生 API 则 aria-label 桥接 + snapshot ref 可信点击；禁止 JS click / 键盘合成 / 坐标猜测。仅当平台快照恢复详情区覆盖或提供坐标鼠标原子时使用本路径。
5. 点击回复（或 URL 直达回退）后核对：回复编辑器正常打开时 URL 应变为 `/pro/mail/edit?type=reply&mail_id=<mail_id>` 且编辑器出现，继续；若页面仍为详情页，立即重读 `mail_id`，变化即误点导航，停止该封。
6. **立即处理钓鱼弹窗（95% 出现，不等待观察窗口，2026-08-14 优化）**：点击回复按钮后**立刻**开始轮询弹窗"知道了"按钮——以短间隔（约 0.5–1 秒）重试定位 `[role="dialog"]` 内包含 `当前邮件中的收件人与原邮件的发件人不一致，谨防钓鱼邮件！` 的弹窗，出现即点击其中唯一 `知道了` 按钮（可信点击），弹窗消失后继续。**最多轮询约 8–10 秒**（网络慢时弹窗可能延迟，低于 8 秒易误判失败）；若弹窗一直未出现且 `.reply-body` 已就绪，视为无弹窗直接继续，不卡在此步。
7. Wait until `frameLocator('#mail_editor_ifr').locator('.reply-body')` is unique. 第一行写入测试标识，空一行后再写入 this item's `REPLY_EMAIL_BODY`；测试标识固定为“此为测试邮件，请删除”。Do not edit recipient or subject.
8. Return to the main page DOM. Require one `#report-stat-edit-toolbar-draft` and click it (可信点击). Never click `#report-stat-edit-toolbar-send`.
9. **保存成功判据（2026-08-14 优化，不再逐封查草稿箱）**：点击存草稿后，检测页面出现的 `邮件保存成功` 提示（OKKI 保存成功 toast/message），**检测到即判定 `draft_saved`**，立即返回接收分发邮件列表处理下一封。若未检测到该提示，以网络日志 `POST /api/mailWrite/save → 200` 作为补充判据（注意与自动保存请求区分）。
10. Navigate back to the tag URL and process the next frozen item.
11. **全部邮件写入完成后，统一做一次草稿箱终检**：跳转 `/pro/mail/draft`，一次性核对本轮全部 N 封草稿均存在（主题 `Re: <原主题>`、收件人匹配、首行含测试标识"此为测试邮件，请删除"），输出统一汇总。终检仅记录结果，不重写任何邮件。

## Async readiness rule

点击回复按钮后**立即**轮询弹窗（不等待固定 sleep、不等待完整观察窗口）。短间隔重试同一选择器，最多约 8–10 秒：

```javascript
var warning = tab.playwright.locator('[role="dialog"]')
  .filter({hasText: '当前邮件中的收件人与原邮件的发件人不一致'});
var replyBody = tab.playwright.frameLocator('#mail_editor_ifr').locator('.reply-body');

// Click Reply, then immediately poll: warning.count() === 1 → click 知道了;
// otherwise replyBody.count() === 1 → proceed. Never guess a ref while waiting.
```

If the warning appears, click `知道了` immediately, then wait for `.reply-body`. If neither target becomes unique within 10 seconds, record `failed_step: reply_page_ready` and continue to the next frozen item.

## Mandatory safeguards

- Preserve the original frozen order even if new email arrives.
- Keep one claimed tab and one active reply page.
- Never process two drafts concurrently.
- Never change recipients, subject, sender, tracking settings or signature.
- Never click Send.
- Never click the row checkbox / row selector to open a mail (ARIA ref of a row is the checkbox; it only selects the row).
- Never click a "row ref" from a snapshot without verifying the ref's element identity matches the CSS-located target.
- Never reuse a snapshot ref across observations.
- Never continue after a subject or `mail_id` mismatch.
- Never browse the draft folder per email — save success is confirmed by the `邮件保存成功` toast (or save API 200 as fallback); the draft-folder final check runs once after ALL emails are done.
- Never report success without the `邮件保存成功` toast or the save API 200 signal.

## Final summary

Report total frozen items, processed items, saved drafts, failures and each failure reason. The count by customer P0–P3 level may be included when supplied by the parent research workflow.
