---
name: "[Harvest-SubAgent] OKKI CRM 邮件批量正文提取"
description: 在 OKKI CRM (crm.xiaoman.cn) 中通过 API 或点击回退方式批量提取带特定标签的未读邮件正文。适用于需要快速获取询盘内容而不逐封手动打开的场景。
created_by: sub_agent
main_agent_spawn_note: This skill SKILL.md can be injected into a new sub-agent by passing it in sessions_spawn.required_skills.
sub_agent_type: browser
---
## Workflow
1. **定位与导航**：使用 `browser_info` 找到 `crm.xiaoman.cn` 标签页并聚焦。直接导航至未读邮件页面 `https://crm.xiaoman.cn/pro/mail/unread` 并等待加载完成。
2. **尝试 API 批量提取**：执行 `browser_console` 运行 JS 脚本。遍历列表项（`.mail-item-container`），筛选含 `{tag_text}`（如“接收分发邮件”）的条目。尝试从 DOM 属性或链接中提取 `mail_id`，并调用 `/api/mailRead/info` 获取正文。若所有目标邮件均成功获取正文，则结束任务。
3. **检测失败并切换策略**：检查 API 返回结果。若 `mail_id` 无法从列表页 DOM 获取或 API 返回空/错误，判定为 API 模式不可用，转入点击回退模式。
4. **点击回退提取**：遍历目标邮件列表。对每封邮件：模拟点击邮件行进入详情页 → 等待 iframe 加载 → 执行 JS 从 `iframe.contentDocument` 提取正文 → 记录发件人、主题、日期及正文 → 导航回未读列表页处理下一封。
5. **结果汇总**：整理所有提取到的邮件数据，输出包含发件人、主题、日期、正文的完整 JSON 或表格。

## Suggestions
- 优先尝试 API 方式，速度极快；仅当 DOM 中缺失 `mail_id` 时再启用点击模式。
- 在点击模式中，直接修改 URL 参数返回 `/pro/mail/unread` 比点击浏览器后退按钮更稳定。
- 提取 iframe 正文时，注意处理跨域限制，通常同域下可直接访问 `contentDocument`。

## Fallback / Edge Cases
- 若列表页完全无法获取 `mail_id`（如混淆加密），必须使用点击模式。
- 若 iframe 加载超时，增加 `browser_wait` 时间至 5000ms 后重试。
- 若邮件内容为纯图片或附件，正文可能为空，需在结果中标注“无文本正文”。

## Pitfalls
- 步骤 2：切勿假设 `mail_id` 始终存在于 `data-mail-id` 属性中，需兼容 `href` 解析等多种方式。
- 步骤 4：点击邮件后务必等待 iframe 内容完全渲染，否则提取到的正文可能为空或不完整。
