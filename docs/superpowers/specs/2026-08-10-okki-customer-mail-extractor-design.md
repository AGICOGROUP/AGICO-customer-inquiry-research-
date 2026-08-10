# OKKI 客户历史邮件提取技能设计

## 目标

创建独立技能 `okki-customer-mail-extractor`，在已登录 Chrome 中从 OKKI 客户历史动态提取最近 N 封往来邮件完整正文，并保存为 Markdown。正常情况下，30 封邮件在 3 分钟内完成。

## 边界

- 只处理指定客户的历史往来邮件正文。
- 不做询盘筛选、客户背调、回复草稿或邮件发送。
- 只读取 CRM；允许邮件因打开详情产生已读状态。

## 固定流程

1. 复用已登录的 OKKI Chrome 标签页，搜索并确认客户名称与编号。
2. 选择 `往来邮件(N)`，按时间从新到旧处理。
3. 打开第一封邮件；后续只点击详情抽屉顶部的“下一封”。
4. 每次翻页后等待邮件 ID 改变，且 iframe 正文非空并连续两次稳定。
5. 记录邮件 ID、主题、时间、发件信息、附件名称和完整正文。
6. 保存 Markdown，并用邮件 ID、正文哈希和章节数量逐封校验。

## 已验证页面契约

- 详情抽屉：`.mail-previewer-drawer`
- 下一封：`.mail-previewer-drawer-header .mail-paging-btn.right-btn`
- 详情链接：`a[href*="/pro/mail/detail"]`，从查询参数读取 `mail_id`
- 主题：详情抽屉内 `h1`
- 时间：`.value.time`
- 发件信息：`.mail-info--sender`
- 正文 iframe：`.mail-previewer-drawer iframe`
- 正文读取：`frameLocator(...).locator('body').innerText()`

页面契约失效时重新读取 DOM 快照，不猜测 API 或遍历大量选择器。

## 性能预算

- 浏览器连接与客户定位：不超过 60 秒。
- 30 封连续正文提取：不超过 90 秒。
- 文件写入与哈希校验：不超过 30 秒。
- 总目标：不超过 180 秒。

## 验收

使用 `Musram Props & Decor INC. (Ramazan)` 实测：提取该客户最近 30 封或全部可用邮件；邮件 ID 唯一、正文非空、文件正文哈希一致，并记录端到端耗时。
