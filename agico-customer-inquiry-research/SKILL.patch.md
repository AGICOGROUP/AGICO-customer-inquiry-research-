## Patch 2026-08-11 09:08

Step 7 (校验阶段)：`validate.py` 的 `check_header_fields` 正则需兼容带 style 属性的 header 标签（如 `<header class="report-header" style="...">`），原正则仅匹配无属性版本导致 H2 硬失败。同时，`ALLOWED_CSS_CLASSES` 白名单需同步新增模板类 `risk-status-light`、`risk-dot` 及颜色类 `orange/green/blue/red`，否则触发 H11 硬失败。
