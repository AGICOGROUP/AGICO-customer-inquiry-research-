---
name: "[Harvest-SubAgent] OKKI CRM 邮件标签结构探测"
description: 在 OKKI CRM (crm.xiaoman.cn) 中通过浏览器控制台执行 JS 脚本，调用内部 API
  获取邮件列表并解析标签字段（tag_list）的完整数据结构。适用于需要自动化处理邮件标签、筛选特定标签邮件或理解标签系统底层结构的场景。
created_by: sub_agent
main_agent_spawn_note: This skill SKILL.md can be injected into a new sub-agent by passing it in sessions_spawn.required_skills.
sub_agent_type: browser
---
## Workflow
1. **定位与聚焦**：使用 `browser_info` 查找包含 `crm.xiaoman.cn` 的标签页，并使用 `browser_focus` 聚焦到该标签页。确保页面已加载完成。
2. **执行探测脚本**：使用 `browser_act` (kind: evaluate) 或 `browser_console` 执行以下异步 JS 脚本。该脚本会调用 `/api/mailRead/list` 接口获取邮件列表，并提取首封带标签邮件的 `tag_list` 结构：
```javascript
(async () => {
  const r = await fetch('/api/mailRead/list?type=receive&page=1&tag_id=0&folder_id=0&todo_completed_flag=0&page_size=50&unread=0', {credentials:'include'});
  const d = await r.json();
  const list = d.data?.list || [];
  const taggedMail = list.find(m => m.tag_list && m.tag_list.length > 0);
  if (!taggedMail) return 'No tagged mail found';
  return JSON.stringify({
sampleTag: taggedMail.tag_list[0],
allKeys: Object.keys(taggedMail).filter(k => k.toLowerCase().includes('tag') || k.toLowerCase().includes('label'))
  }, null, 2);
})()
```
3. **解析结果**：分析返回的 JSON 数据。重点关注 `tag_list` 数组中的对象结构，通常包含 `tag_id`, `tag_name`, `system_flag`, `tag_color` 等字段。若存在 `capture_card` 字段，则说明该标签关联了特定的业务卡片（如个人询盘）。

## Suggestions
- 优先使用 `browser_act` 的 `evaluate` 模式，它比 `browser_console` 更稳定地返回复杂对象的字符串化结果。
- 若需获取所有可用标签而非仅邮件上的标签，可调用 `/api/mailSettingRead/mailFolderList` 或类似的设置接口。
- 注意区分系统标签 (`system_flag: "1"`) 和自定义标签 (`system_flag: "0"`)。

## Fallback / Edge Cases
- 若 API 返回空列表或无标签邮件，尝试修改 URL 参数 `type=unread` 或增加 `page_size`。
- 若 `fetch` 调用失败，检查是否处于登录状态，或尝试在控制台直接运行 `document.cookie` 确认会话有效性。

## Pitfalls
- 步骤 2：切勿使用 `curPage`/`pageSize` 参数，OKKI 实际使用的是 `page`/`page_size`。错误的参数会导致 API 返回空数据或默认首页。
- 步骤 2：避免在 `browser_console` 中直接返回复杂对象，可能导致输出被截断或显示为 `[object Object]`，务必使用 `JSON.stringify`。
