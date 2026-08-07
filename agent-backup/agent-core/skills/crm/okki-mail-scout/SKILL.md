---
name: "[Harvest-SubAgent] OKKI CRM 邮件列表侦察"
description: 在 OKKI CRM (crm.xiaoman.cn) 中定位并筛选满足特定视觉与标签条件的邮件。通过 JS 注入精准提取未读状态（蓝色小点）与自定义标签，避免 ARIA 快照缺失视觉信息的缺陷。
created_by: sub_agent
main_agent_spawn_note: This skill SKILL.md can be injected into a new sub-agent by passing it in sessions_spawn.required_skills.
sub_agent_type: browser
---
## Workflow
1. **定位与导航**：使用 `browser_info` 找到 `crm.xiaoman.cn` 标签页并聚焦。若当前不在邮件模块，点击左侧菜单「邮件」进入收件箱，并等待页面加载完成（建议等待 2-3 秒）。
2. **结构探测**：执行 `browser_snapshot` 获取页面基础结构，确认邮件列表容器存在。注意：ARIA 快照通常无法捕获“蓝色未读小点”等纯视觉元素。
3. **精准数据提取**：执行 `browser_console` 运行 JS 脚本，遍历 `.mail-item-container` 元素。检查每个条目是否包含 `unread` 类名（代表未读）以及包含特定文本（如 `{tag_text}`）的标签链接。返回发件人、主题、日期及匹配状态。
4. **深度过滤验证**：若初步扫描结果较多或不确定，可通过 JS 查找侧边栏「未读邮件」链接并模拟点击，或直接修改 URL 参数为 `/pro/mail/unread`，再次执行步骤 3 以缩小范围。
5. **结果汇总**：整理 JS 返回的数据，列出所有同时满足 `{condition_1}`（如未读）和 `{condition_2}`（如特定标签）的邮件详情。

## Suggestions
- 优先使用 JS 提取而非截图 OCR，因为 DOM 中的 class 名（如 `unread`）比视觉像素更可靠且处理速度更快。
- 若需翻页，直接通过 `browser_navigate` 修改 URL 中的 `page` 参数（如 `?page=2`），比点击分页按钮更稳定。
- 侧边栏的「未读邮件」菜单项通常带有实时计数，可作为快速判断是否存在目标邮件的预检手段。

## Fallback / Edge Cases
- 若 JS 选择器 `.mail-item-container` 失效，回退使用 `browser_screenshot` 结合 OCR 识别，但需注意 OCR 对微小蓝色圆点的识别率较低。
- 若页面加载缓慢导致 JS 返回空数组，增加 `browser_wait` 时间至 5000ms 后重试。

## Pitfalls
- 步骤 2：切勿依赖 `browser_snapshot` 的文本内容来判断“未读”状态，因为它不包含 CSS 样式信息。
- 步骤 3：OKKI 的标签可能以链接形式存在（`<a>`），确保 JS 脚本同时检查 `textContent` 和 `href` 属性以防匹配失败。
