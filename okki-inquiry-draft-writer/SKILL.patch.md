## Patch 2026-08-14 10:11

Step 5: 实测发现使用 `browser_click` 配合 snapshot ref（如 e55）极易误触相邻的导航按钮（如“下一封”），导致 mail_id 变更。必须严格禁止使用 snapshot ref 进行点击。应坚持使用 CSS locator `.mail-detail-component button:has(svg[viewBox="0 0 48 48"] path[d*="M44 40.836"])` 并通过可信的 DOM 点击方式执行，若环境限制需确保点击目标精确匹配 SVG 特征。

Step 6 (新增校验): 点击回复按钮后，必须立即重新读取详情页的 `mail_id` 并与冻结项比对。若 `mail_id` 发生变化，说明误点了导航按钮，应立即停止该邮件的处理并记录失败，防止在错误的邮件上下文中写入草稿。
## Patch 2026-08-18 12:08

Step 5 (回复按钮点击)：2026-08-18 实测证实，即使使用修正后的精准 CSS 选择器（`.mail-detail-fixed-header button:has(...)`）定位到正确的“回复”按钮，执行 JS `el.click()` 依然完全无反应（无弹窗、无路由变化、无 API 请求）。OKKI CRM 后端仅响应真实指针事件。

Step 5 (回退路径阻塞)：原定的 aria-label 桥接回退方案（设 label → snapshot 取 ref → browser_click）在当前浏览器工具环境下不可用。`browser_snapshot` 的 a11y walker 存在覆盖缺陷，多次尝试均无法捕获邮件详情区及按钮行元素，导致无法获取可信点击所需的 ref。因此，在当前工具链下，本技能无法完成草稿写入。
## Patch 2026-08-18 13:50

Step 5 (回复按钮点击)：2026-08-18 实测证实，在当前浏览器工具环境下，`browser_snapshot` 无法捕获邮件详情区元素，导致基于 aria-label 桥接的可信点击方案失效。同时 JS `el.click()` 对回复按钮完全无反应。

Step 5 (新增回退路径 4b)：当常规点击方案不可用时，采用 URL 直达方式进入回复编辑器。直接导航至 `https://crm.xiaoman.cn/pro/mail/edit?type=reply&mail_id={mail_id}`。导航后需核验：① URL 含 `type=reply&mail_id={mail_id}`；② `#mail_editor_ifr` 出现；③ 收件人与主题与原邮件匹配。此路径已实测 3/3 稳定，可绕过 DOM 交互限制。
