---
name: okki-email-change
description: >-
  OKKI CRM 邮件列表内连续切换/遍历邮件的标准方法（抽屉式布局：详情从右侧拉出、左侧列表常驻 DOM）。
  在邮件标签页（如 /pro/mail/tag?tag_id=2）中按 list_index 点击左侧列表行内 .subject 切换邮件，无需回列表重新导航、不依赖"下一封"按钮。
  2026-08-19 实测：双向切换 10 跳全部 mail_id 变化、闭环回到起点。
  触发词：切换邮件、下一封、遍历邮件、按顺序读邮件、连续读取邮件、逐封读取、邮件列表切换、okki 邮件切换、抽屉切换。
  任何在 OKKI 中需要逐封读取/遍历邮件列表的任务（询盘提取、邮件筛选、批量读邮件）都应使用本技能。
---

# OKKI 邮件切换（抽屉旁列表点击法，方案 C）

## 背景（为什么这样切换）

OKKI CRM 的邮件详情以**右侧抽屉**形式拉出，只占据右侧一部分，**左侧邮件列表常驻 DOM**。因此读完一封邮件后，可以直接在左侧列表点击范围内的下一封，无需：
- 返回列表页重新导航（慢，每次多一次页面往返）；
- 依赖"下一封"按钮（`.tool-bar-paging .right-btn button`，其顺序语义在列表动态变化时可能漂移）。

**2026-08-19 实测结论**：打开抽屉前后列表行数不变（20 项）、无遮罩拦截、每行 `.subject` count()===1；按 list_index 从第 1 封切到第 4 封再逐一切回，10 跳全部 mailId 变化、详情标题与列表枚举一一对应，闭环回到起点（起点与终点 mailId 相同）。

## 适用场景

- 阶段0 询盘提取：按冻结 list_index 顺序连续读取邮件（与 agico-customer-inquiry-research 主技能配合）
- 任意"按列表顺序读 N 封邮件"的任务（指定范围遍历、全量遍历）
- **不适用**：单封回写定位（如草稿回复时定位某一封，那是另一套"回列表重定位"流程）

## 环境前置

- 浏览器已登录 OKKI CRM（crm.xiaoman.cn），登录态有效
- 当前在邮件标签列表页（如 /pro/mail/tag?tag_id=2）
- **新建专用 OKKI 标签执行**（browser_open 新标签），不关闭、不操作任何用户已打开的标签

## 已验证选择器

| 元素 | 选择器 | 说明 |
|------|--------|------|
| 邮件行 | `.mail-list-item-wrapper` | 列表中的邮件行（抽屉打开后仍常驻 DOM） |
| 行内主题 | `.mail-list-item-wrapper .subject` | **点击切换目标**（唯一可点元素） |
| 详情区域 | `.mail-detail-component` | 邮件详情抽屉面板 |
| 详情主题 | `.mail-detail-fixed-header--title` | 校验切换后的邮件 |
| 邮件ID | `.mail-detail-fixed-header a[href*="mail_id"]` | 从 href 提取 mail_id 校验 |
| 正文iframe | `.mail-detail-component iframe` | 正文在同源 iframe 中 |
| 下一封按钮（回退） | `.tool-bar-paging .right-btn button` | 仅左侧列表定位失败时使用 |

## 切换脚本（核心动作）

抽屉打开后左侧列表常驻 DOM，按冻结 list_index 定位下一行 `.subject`：

```javascript
(() => {
  var targetIndex = <冻结 list_index 中的下一封序号>;
  var rows = document.querySelectorAll('.mail-list-item-wrapper');
  var row = rows[targetIndex];
  if (!row) return JSON.stringify({error: 'row not found', rows: rows.length});
  var s = row.querySelector('.subject');
  if (!s) return JSON.stringify({error: 'subject not found', index: targetIndex});
  s.click();
  return JSON.stringify({clicked: true, index: targetIndex, subject: s.innerText.trim().slice(0, 40)});
})()
```

## 执行规则

1. **定位**：`document.querySelectorAll('.mail-list-item-wrapper')` 按 targetIndex 取行；行内 `.subject` 必须 `count()===1` 校验后再执行 JS `.click()`（已验证 OKKI 接受 `.subject` 的合成点击，属 SPA 内部状态切换白名单）。
2. **等待**：点击后 `browser_wait 1.0` 秒，等详情 iframe 刷新。
3. **切换成功判据**：读取详情 mail_id 与主题——与上一封不同（mail_id 变化）且详情主题与列表枚举预期对应 = 刷新成功；若正文为空、主题不匹配或 mail_id 未变化，重试观察 1 次，仍失败则记录该封状态但不中断。
4. **边界判断**：按冻结 list_index 边界停止（处理完范围内最后一封即停），**不依赖时间判断**（邮件时间排序可能受列表动态变化影响，index 是唯一稳定锚点）。
5. **首封进入**：从列表页点击冻结范围内第一封的行内 `.subject`（同样 count()===1 校验）。

## 回退方案

仅当左侧列表定位失败时（`rows` 为 0、目标行缺失、或点击后 mail_id 未变化且重试无效）：

1. 改用"下一封"按钮：`.tool-bar-paging .right-btn button`（JS click 已验证），点击后 `browser_wait 1.5` 秒。
2. 回退仍失败 → 记录失败位置，向用户报告并请求指示，**不得自行发明替代流程**（如坐标点击、ref 猜测、checkbox）。

## 硬性纪律

- 全部 CSS 定位，`count()===1` 后才执行；禁止坐标、视觉猜测、按钮序号、JavaScript 合成点击以外的任何点击方式
- 打开/切换邮件**只点击行内 `.subject`**；严禁点击行 checkbox、行 ref、或详情内其他按钮
- 本技能只负责**切换与读取**：不写草稿、不回复、不发送、不修改任何邮件状态
- 列表行/详情 DOM 层级变化时，先回到本技能核对选择器，不猜测新结构

## 校验清单（每封切换后）

- [ ] 首封：mail_id 与冻结项一致；后续封：mail_id 与上一封不同
- [ ] 详情主题与列表枚举预期对应（或为合理变体）
- [ ] 正文 iframe 非空（`.mail-detail-component iframe` body innerText）
- [ ] 全程未点 checkbox / 未回列表重新导航 / 未点"下一封"按钮（默认路径下）

## 与主流程的配合

- 在 agico-customer-inquiry-research 阶段0 中，本技能即其"第二步：切换下一封"的落地实现
- 冻结列表时必须记录每封的 `list_index`（0-based），切换时以冻结快照的 index 为准，新到邮件不改变本轮顺序
