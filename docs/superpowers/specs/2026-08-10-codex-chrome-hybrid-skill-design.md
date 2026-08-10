# AGICO Codex Chrome 混合询盘技能设计

## 目标

将现有 Accio Work skill 移植为 Codex skill。Codex 控制用户已登录的 Google Chrome 进入 OKKI CRM；正常情况下在同源页面调用邮件接口快速读取，接口不可用或契约变化时回退到可见界面操作。

## 唯一业务规则

- 扫描收件箱最近 15 天邮件。
- 仅保留“接收分发邮件”标签且 `reply_flag=0`、主题非回复前缀的询盘。
- 过滤社媒通知、自动回复和已读回执；保留阿里询盘转发邮件。
- 每次最多处理 10 个询盘。
- 以邮件 ID 为主去重键；标准化邮箱和公司名仅作辅助匹配。
- 自动填写英文回复草稿，但永不点击发送。
- HTML 是标准报告；需要时由 Chrome 打印为 PDF。

## 架构

### 1. Chrome 控制层

- 使用 Codex Browser/Chrome 能力连接用户指定的 Google Chrome。
- 复用现有登录会话，不读取 Cookie、localStorage、密码或浏览器配置。
- 打开或复用 `https://crm.xiaoman.cn/` 标签页。
- 登录失效时停止并要求用户在 Chrome 中登录。

### 2. 快速 API 路径

- Chrome 完成页面导航后，在页面上下文发起同源、可等待的异步 `fetch`。
- 首先读取一页邮件并验证响应契约，再读取候选邮件正文。
- 契约要求：列表可解析、每条候选包含邮件 ID、标签、主题和回复状态；详情包含纯文本或 HTML 正文。
- 请求顺序执行，并发数为 1；最多读取 10 条。
- 403、429、登录重定向或契约不匹配立即停止 API 路径。
- 不使用同步 XHR，不使用规避检测措辞或随机化对抗策略。

### 3. Chrome UI 回退

- API 路径失败时，使用 Chrome 可见界面进入收件箱、按日期和标签筛选、逐封打开并读取正文。
- 优先使用角色、可见文字和稳定属性定位；CSS 类名仅作为最后回退。
- 回退最多处理 10 条，并记录触发原因。

### 4. 背调与报告

- 使用 Codex 网络检索查询权威公司注册、制裁、官网和可靠行业来源。
- 制裁结果表述为“公开名单初筛”，不得宣称法律意义上的合规通过。
- 每条事实保留 URL、访问日期和证据等级；推断标注置信度。
- 生成脱敏友好的九章节 HTML 报告和150–250词英文回复草稿。

### 5. 持久化

- SQLite 保存询盘处理记录，邮件 ID 唯一；客户历史以独立表保存，避免邮箱和公司匹配导致多行串改。
- 每次运行使用唯一 `run_id`；结束时只更新当前运行，不修改历史日志。
- 日志不保存完整邮件正文，仅保存邮件 ID、阶段、状态和错误摘要。

## 文件结构

```text
agico-customer-inquiry-research/
  SKILL.md
  agents/openai.yaml
  references/okki-chrome-workflow.md
  references/research-and-scoring.md
  references/report-schema.md
  assets/report-template.html
  scripts/customer_db.py
  scripts/run_log.py
  tests/test_customer_db.py
  tests/test_run_log.py
  tests/test_skill_contract.py
```

`SKILL.md` 只保留触发条件、主流程、分支条件和资源路由，目标不超过 500 行。API细节、背调框架和报告结构分别放入对应资源。

## 错误处理

- Chrome 扩展未连接：停止实机流程，提示在 Settings → Computer use 安装并连接。
- CRM 未登录：要求用户在指定 Chrome 中登录后继续。
- API 契约变化：记录差异并转 UI 回退，不猜测新字段含义。
- 身份匹配不唯一：暂停该客户，报告候选证据，不合并身份。
- 制裁疑似命中：停止该客户自动跟进并要求人工复核。
- CRM 草稿保存失败：保留本地草稿和报告，不重复提交。

## 测试与验收

- 单元测试覆盖邮件 ID 去重、邮箱/公司辅助匹配、跨客户不串改和单次运行日志结束逻辑。
- 静态契约测试检查 skill 名称、frontmatter、唯一业务规则、禁止发送、资源引用和示例脱敏。
- 使用固定响应样本测试 API 契约解析与失败回退判定。
- Chrome 扩展连接后执行实机冒烟测试：读取最多 1 封候选邮件、验证筛选与正文，不填写或发送邮件。
- 冒烟测试通过后再执行完整最多 10 条流程。

## 非目标

- 不破解或绕过 OKKI 的权限、风控或验证码。
- 不自动发送邮件。
- 不把普通网页搜索结果当作法律合规意见。
- v2 不同时维护 Accio Work 和 Codex 两套运行时。
