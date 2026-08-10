# OKKI 客户往来邮件提取技能设计

## 目标

创建独立 Codex 技能 `okki-customer-mail-extractor`，用于在已登录的 Chrome 中，从 OKKI 客户详情页提取该客户历史动态中的全部或最近 N 封往来邮件正文，并保存为可核查的 Markdown。正常情况下 30 封邮件应在 3 分钟内完成。

## 边界

- 只负责客户定位、往来邮件正文提取、保存和完整性校验。
- 不筛选新询盘，不做客户背调，不生成回复，不修改 CRM 数据。
- 页面最多有多少封就提取多少封；不伪造或混入其他客户邮件补足数量。

## 文件结构

```text
okki-customer-mail-extractor/
├── SKILL.md
├── agents/openai.yaml
└── references/okki-customer-mail-workflow.md
```

`SKILL.md` 保存触发条件、核心流程、停止条件和交付要求。详细选择器、等待算法和示例代码放入单层 reference，避免主技能过长。

## 固定快速路径

1. 复用已连接且登录 OKKI 的 Chrome。
2. 搜索并确认客户标题和客户编号。
3. 点击 `往来邮件(N)` 标签页。
4. 打开最新一封邮件。
5. 从详情抽屉连续点击“下一封”，一次抓完目标数量。
6. 每封邮件记录邮件 ID、主题、时间、方向、附件和完整正文。
7. 保存 Markdown，逐封对比正文 SHA-256。

已验证页面结构：

- 详情抽屉：`.mail-previewer-drawer`
- 下一封：`.mail-previewer-drawer-header .mail-paging-btn.right-btn`
- 邮件 ID：详情链接 `a[href*="/pro/mail/detail"]` 中的 `mail_id`
- 主题：详情抽屉 `h1`
- 时间：`.value.time`
- 发件信息：`.mail-info--sender`
- 正文：`frameLocator('.mail-previewer-drawer iframe').locator('body').innerText()`

不要使用 `iframe.contentDocument` 作为主路径；在当前浏览器控制层中它可能返回不可用或空值。

## 加载判定

点击下一封后，只有同时满足以下条件才能记录并继续：

1. 新邮件 ID 与上一封不同；
2. iframe 标识变化或正文内容与上一封不同；
3. 主题非空；
4. 正文非空；
5. 正文连续两次读取一致。

单封等待上限 15 秒。超时后停止，保存已成功提取的数据并报告最后成功邮件 ID，不盲目继续翻页。

## 性能设计

- 客户定位和首封打开只做一次。
- 不逐封返回列表页。
- 不为每封邮件重新读取完整 DOM 快照。
- 正文循环在一次浏览器执行中完成，不按 5–6 封分批汇报。
- 过程只报告开始、数量确认、抓取完成和验证结果。

实测基线：30 封连续抓取 52.682 秒；23 封连续抓取 18.653 秒，从连接到保存 74.768 秒。

## 输出与校验

Markdown 按时间从新到旧排列，每封包含邮件 ID、主题、时间、方向、附件和完整正文。交付前必须验证：

- 记录数等于页面可用数或用户要求数；
- 邮件 ID 全部唯一；
- 正文全部非空；
- 文件中每封正文的 SHA-256 与浏览器内存结果一致；
- 无乱码标志和章节缺失。

## 验收标准

- Forest Links：30/30，正文哈希全部一致。
- Musram Props & Decor：23/23，正文哈希全部一致，总耗时 74.768 秒。
- 新技能通过 `quick_validate.py`。
- 最终技能安装到 Codex skills 目录，并提供 ZIP 包。
