#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
买家背调报告校验脚本 v1.0
用法: python validate.py <report.html>
返回: 0=通过, 1=硬失败(必须修复), 2=软警告(建议改进但可交付)
输出: JSON 格式的校验结果，供 Agent 解析并决定是否回补
"""
import sys, os, re, json, argparse
from html import unescape
from pathlib import Path

# ============ 校验规则配置 ============
REQUIRED_CHAPTERS = ["一", "二", "三", "四", "五", "六", "七", "八", "九"]
CHAPTER_NAMES = {
    "一": "买家身份档案",
    "二": "买家实力画像",
    "三": "关键决策人地图",
    "四": "财务与付款风控",
    "五": "行业需求信号",
    "六": "竞争对手情报",
    "七": "线上足迹与活跃度",
    "八": "机会点与切入路径",
    "九": "成交作战计划",
}
MIN_TABLE_ROWS = {
    "一": 10,   # 10 项必查
    "二": 3,    # 至少3行数据
    "三": 2,    # 至少2位决策人
    "四": 6,    # 6+项风险信号
    "五": 3,    # 3+行需求-供给对照
    "六": 3,    # 3+行竞品对标
    "七": 4,    # 4+张数据卡片
    "八": 3,    # 3+行机会点
    "九": 9,    # 3阶段各3+动作
}
UNKNOWN_THRESHOLD = 0.30    # 单章"未查到"占比超过30%即软警告
UNKNOWN_HARD_THRESHOLD = 0.60   # 超过60%即硬失败

REQUIRED_HEADER_FIELDS = [
    ("调查日期", r"调查日期[：:]"),
    ("联系人", r"联系人[：:]"),
    ("联系邮箱", r"联系邮箱[：:]"),
    ("国家", r"国家[/／]地区[：:]"),
    ("官方网站", r"官方网站[：:]"),
    ("商机来源", r"商机来源[：:]"),
]

# ============ 卡片强制规范配置（L1+L2+L4）============
# 每个数据卡片的固定标题清单。value 值必须完全匹配才算合规
# key = 章节号, value = { "expected_count": N, "required_titles": [str,...] }
REQUIRED_DATA_CARDS = {
    "二": {
        "expected_count": 4,
        "required_titles": ["员工数", "估算年营收", "估算年采购额", "主要采购来源国"],
    },
    "五": {
        "expected_count": 4,
        "required_titles": ["目标行业市场规模", "行业年增长率", "中国占该品类进口", "本地货币汇率走势"],
    },
    "七": {
        "expected_count": 8,
        "required_titles": [
            "SimilarWeb 月访问量",
            "SimilarWeb 访客来源国",
            "Google Trends 品牌热度",
            "Meta Ad Library 广告",
            "LinkedIn 公司页",
            "Facebook / Instagram 主页",
            "YouTube 频道",
            "官网更新频率（Wayback）",
        ],
    },
}

# 禁止使用的"未查到"变体（必须统一为"数据暂缺"）
FORBIDDEN_UNKNOWN_VARIANTS = ["未查到", "无（", "极低", "极少", "接近零", "少量", "较少"]
STANDARD_UNKNOWN = "数据暂缺"

# 第七章活跃度评估的合法档位（严格四选一）
ALLOWED_ACTIVITY_LEVELS = ["高", "中", "低", "极低"]
FORBIDDEN_ACTIVITY_LEVELS = ["中低", "中偏低", "低下", "较低", "偏低", "中等偏下"]

# 禁止 Agent 自造的 CSS 类前缀（除模板已有的）
ALLOWED_CSS_CLASSES = {
    "wrap", "report-header", "meta", "disclaimer", "card", "num", "biz-q",
    "source", "badge", "badge-low", "badge-mid", "badge-high", "badge-extreme",
    "badge-neutral", "warn-note", "info-note", "data-cards", "data-card",
    "label", "value", "src", "decision-cards", "decision-card", "role",
    "name", "title", "background", "icebreaker-list", "value-score-card",
    "value-score-gauge", "score-num", "score-total", "score-inner",
    "value-score-body", "value-score-tier", "value-score-summary",
    "weight-table", "dim-score", "methodology-note", "final-verdict",
    "section-divider", "sources-list", "report-footer",
    "compliance-row-pass", "compliance-row-warn", "compliance-row-fail",
    "subtitle", "risk-status-light", "risk-dot", "green", "blue", "orange", "red",
    "gauge-green", "gauge-blue", "gauge-orange", "gauge-red",
    "key-summary-card", "key-summary-grid", "key-summary-item", "key-summary-icon",
    "key-summary-label", "key-summary-value", "risk-status-text",
    "reply-strategy-grid", "reply-strategy-item", "reply-email-body", "reply-draft-status",
}

REQUIRED_SUMMARY_LABELS = ["客户类型", "核心需求", "采购参数", "身份核验", "付款建议", "下一动作"]
REQUIRED_REPLY_STRATEGY_LABELS = [
    "回复目标", "个性化依据", "沟通边界", "英文邮件正文", "草稿回填状态", "原始邮件 ID",
]
ALLOWED_REPLY_DRAFT_STATUSES = {"待回填", "已存草稿"}

# ============ 校验函数 ============

def load_report(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def check_placeholder_residue(html):
    """检查是否有 {{XXX}} 占位符未替换"""
    residues = re.findall(r"\{\{[A-Z_0-9]+\}\}", html)
    return list(set(residues))

def check_header_fields(html):
    """检查报告头部6字段是否非空"""
    # 提取 header 区域
    header_match = re.search(r'<header class="report-header"[^>]*>(.*?)</header>', html, re.DOTALL)
    if not header_match:
        return {"missing": ["整个 header 区域缺失"], "empty": []}
    header = header_match.group(1)

    missing, empty = [], []
    for name, pattern in REQUIRED_HEADER_FIELDS:
        m = re.search(pattern + r"([^<]*)", header)
        if not m:
            missing.append(name)
        else:
            val = m.group(1).strip()
            if not val or val in ["-", "—", "N/A", "待补充", "未提供"]:
                empty.append(name)
    return {"missing": missing, "empty": empty}

def check_chapters_present(html):
    """检查9章是否全部存在，编号是否连续，名称是否一致"""
    # 匹配 <span class="num">X</span>Y  这样的章节标题
    chapter_pattern = r'<span class="num"[^>]*>([一二三四五六七八九])</span>\s*([^<\s]+)'
    found = re.findall(chapter_pattern, html)
    found_nums = [n for n, _ in found]

    missing = [c for c in REQUIRED_CHAPTERS if c not in found_nums]
    order_ok = found_nums == REQUIRED_CHAPTERS

    name_mismatch = []
    for num, name in found:
        expected = CHAPTER_NAMES.get(num)
        # 允许名称包含额外前缀/emoji，只要包含核心关键字
        if expected and expected not in name and name not in expected:
            name_mismatch.append({"chapter": num, "expected": expected, "found": name})

    return {
        "missing_chapters": missing,
        "order_ok": order_ok,
        "found_order": found_nums,
        "name_mismatch": name_mismatch,
    }

def check_no_duplicate_score_section(html):
    """检查是否存在重复的"综合评分与决策"独立章节（v3.1.1 之后严禁）"""
    # 顶部卡片会有"综合评分总览"，但底部不应该有"综合评分与决策"独立章节
    count = html.count("综合评分与决策")
    return count > 0


def check_key_summary(html):
    """H15 - 固定六格摘要与纯文字客户分级。"""
    item_count = len(re.findall(r'\bdata-summary-item(?:\s*=|\s|>)', html))
    labels = [
        re.sub(r'<[^>]+>', '', value).strip()
        for value in re.findall(r'<div class="key-summary-label">(.*?)</div>', html, re.DOTALL)
    ]
    values = [
        re.sub(r'<[^>]+>', '', value).strip()
        for value in re.findall(r'<div class="key-summary-value">(.*?)</div>', html, re.DOTALL)
    ]
    empty_values = [index + 1 for index, value in enumerate(values) if not value]
    summary_pos = html.find("关键信息摘要")
    score_pos = html.find("综合评分总览")
    forbidden_visuals = [token for token in ["risk-dot", "risk-status-pill"] if token in html]
    return {
        "expected_count": 6,
        "actual_count": item_count,
        "expected_labels": REQUIRED_SUMMARY_LABELS,
        "found_labels": labels,
        "values": values,
        "empty_values": empty_values,
        "position_ok": 0 <= summary_pos < score_pos,
        "text_status_present": 'class="risk-status-text"' in html,
        "forbidden_visuals": forbidden_visuals,
        "passed": (
            item_count == 6
            and labels == REQUIRED_SUMMARY_LABELS
            and len(values) == 6
            and not empty_values
            and 0 <= summary_pos < score_pos
            and 'class="risk-status-text"' in html
            and not forbidden_visuals
        ),
    }


def check_reply_strategy(html):
    """检查第九章后的邮件回复策略是否完整。"""
    reply_pos = html.find("邮件回复策略")
    source_pos = html.find("完整信息来源清单", reply_pos + 1)
    chapter_nine_pos = html.find('<span class="num">九</span>')
    card_start = html.rfind('<div class="card', 0, reply_pos) if reply_pos >= 0 else -1
    card = html[card_start:source_pos] if card_start >= 0 and source_pos >= 0 else ""

    def field_value(label):
        match = re.search(
            rf'<div class="label">\s*{re.escape(label)}\s*</div>\s*'
            r'<div class="value">(.*?)</div>',
            card,
            re.DOTALL,
        )
        if not match:
            return ""
        value = re.sub(r'<br\s*/?>', '\n', match.group(1), flags=re.IGNORECASE)
        return unescape(re.sub(r'<[^>]+>', '', value)).strip()

    values = {label: field_value(label) for label in REQUIRED_REPLY_STRATEGY_LABELS}
    missing = [label for label, value in values.items() if not value]
    status = values["草稿回填状态"]
    status_ok = status in ALLOWED_REPLY_DRAFT_STATUSES or status.startswith("失败")
    position_ok = chapter_nine_pos >= 0 and chapter_nine_pos < reply_pos < source_pos
    return {
        "missing_fields": missing,
        "email_body": values["英文邮件正文"],
        "mail_id": values["原始邮件 ID"],
        "status": status,
        "status_ok": status_ok,
        "position_ok": position_ok,
        "passed": not missing and position_ok,
    }

def split_cards(html):
    """按章节号切分 card 内容。用 <span class="num">X</span> 作为章节起点标记，
    下一个章节起点或 <footer 作为结束标记。"""
    # 找到所有章节起点位置
    starts = []
    for m in re.finditer(r'<h2>\s*<span class="num"[^>]*>([一二三四五六七八九])</span>', html):
        starts.append((m.start(), m.group(1)))
    # 找 footer 或文档结尾作为最后一章的截止
    footer_match = re.search(r'<footer', html)
    end_pos = footer_match.start() if footer_match else len(html)
    starts.append((end_pos, None))  # 哨兵

    cards = {}
    for i in range(len(starts) - 1):
        pos, num = starts[i]
        next_pos, _ = starts[i+1]
        if num:
            cards[num] = html[pos:next_pos]
    return cards


def check_table_row_counts(html):
    """检查每章的表格最小行数"""
    cards_dict = split_cards(html)
    result = {}
    for num, card in cards_dict.items():
        tbody_matches = re.findall(r'<tbody>(.*?)</tbody>', card, re.DOTALL)
        total_rows = 0
        for tb in tbody_matches:
            total_rows += len(re.findall(r'<tr[^>]*>', tb))
        data_cards = len(re.findall(r'<div class="data-card">', card))
        decision_cards = len(re.findall(r'<div class="decision-card">', card))
        effective_units = total_rows + data_cards + decision_cards
        min_required = MIN_TABLE_ROWS.get(num, 3)
        result[num] = {
            "table_rows": total_rows,
            "data_cards": data_cards,
            "decision_cards": decision_cards,
            "effective": effective_units,
            "min_required": min_required,
            "passed": effective_units >= min_required,
        }
    return result

def check_unknown_ratio(html):
    """按章节统计"未查到"占比"""
    cards_dict = split_cards(html)
    result = {}
    for num, card in cards_dict.items():
        # 提取 tbody 内所有 td
        cells = re.findall(r'<td[^>]*>(.*?)</td>', card, re.DOTALL)
        total = len(cells)
        if total == 0:
            continue
        unknown_count = 0
        for c in cells:
            # 去掉 HTML 标签
            plain = re.sub(r'<[^>]+>', '', c).strip()
            if any(kw in plain for kw in ["未查到", "数据暂缺", "N/A", "暂缺", "待查"]):
                unknown_count += 1
        ratio = unknown_count / total if total else 0
        result[num] = {
            "total_cells": total,
            "unknown_cells": unknown_count,
            "ratio": round(ratio, 3),
            "soft_warn": ratio > UNKNOWN_THRESHOLD,
            "hard_fail": ratio > UNKNOWN_HARD_THRESHOLD,
        }
    return result

def check_score_arithmetic(html):
    """校验综合评分数字与六维加权和的一致性"""
    # 匹配显示的总分
    total_match = re.search(r'<div class="score-num"[^>]*>([\d.]+)</div>', html)
    if not total_match:
        return {"error": "找不到综合评分数字", "passed": False}
    displayed_total = float(total_match.group(1))

    # 匹配六维评分明细：<td>得分</td>
    # 从 weight-table 中提取所有得分
    weight_table_match = re.search(r'<table class="weight-table">(.*?)</table>', html, re.DOTALL)
    if not weight_table_match:
        return {"error": "找不到六维评分表", "passed": False}
    wt = weight_table_match.group(1)
    # 每行都有一个 dim-score
    scores = re.findall(r'<td class="dim-score"[^>]*>(?:<strong>)?([\d.]+)(?:\s*/\s*10)?(?:</strong>)?</td>', wt)
    if len(scores) < 7:  # 6 维度 + 1 合计
        return {"error": f"六维评分表只找到 {len(scores)} 个得分（预期至少 7）", "passed": False}
    # 前 6 个是维度得分，最后 1 个是合计
    dim_scores = [float(s) for s in scores[:6]]
    sum_calc = round(sum(dim_scores), 2)
    diff = abs(sum_calc - displayed_total)
    return {
        "displayed": displayed_total,
        "calculated": sum_calc,
        "dim_scores": dim_scores,
        "diff": round(diff, 3),
        "passed": diff < 0.05,   # 允许 0.05 精度误差
    }

def check_source_coverage(html):
    """检查是否每章至少有一条来源URL"""
    cards_dict = split_cards(html)
    result = {}
    for num, card in cards_dict.items():
        # 检查是否包含 http:// 或 https://
        url_count = len(re.findall(r'https?://', card))
        # 或者包含"来源"文字
        has_source_keyword = "来源" in card or "证据" in card or "渠道" in card
        result[num] = {
            "url_count": url_count,
            "has_source_keyword": has_source_keyword,
            "passed": url_count > 0 or has_source_keyword,
        }
    return result

def check_data_cards(html):
    """L4 - 校验固定卡片规范：卡片数量、标题、'数据暂缺'表述、活跃度档位"""
    cards_dict = split_cards(html)
    result = {}
    for num, spec in REQUIRED_DATA_CARDS.items():
        chapter_html = cards_dict.get(num, "")
        if not chapter_html:
            result[num] = {"error": f"第{num}章未找到章节内容", "passed": False}
            continue
        # 提取该章节所有 data-card 的标题（.label 内的文本）
        # 标准结构: <div class="data-card"><div class="label">标题</div><div class="value">...</div>...</div>
        card_blocks = re.findall(
            r'<div class="data-card">(.*?)</div>\s*(?=<div class="data-card"|</div>\s*(?:<h3|</div>))',
            chapter_html, re.DOTALL
        )
        # 备用：简单按 data-card 计数
        actual_count = len(re.findall(r'<div class="data-card">', chapter_html))
        # 提取所有 label 文本
        titles = []
        label_matches = re.finditer(r'<div class="label">(.*?)</div>', chapter_html, re.DOTALL)
        for m in label_matches:
            titles.append(re.sub(r'<[^>]+>', '', m.group(1)).strip())
        # 检查数量
        expected_count = spec["expected_count"]
        count_ok = actual_count == expected_count
        # 检查标题
        required_titles = spec["required_titles"]
        missing_titles = [t for t in required_titles if t not in titles]
        extra_titles = [t for t in titles if t not in required_titles]
        # 检查是否包含禁用的"未查到"变体
        forbidden_hits = []
        for variant in FORBIDDEN_UNKNOWN_VARIANTS:
            # 只在 data-card 的 value 区域检查
            value_matches = re.findall(r'<div class="value">(.*?)</div>', chapter_html, re.DOTALL)
            for v in value_matches:
                plain = re.sub(r'<[^>]+>', '', v).strip()
                if plain == variant or plain.startswith(variant):
                    forbidden_hits.append({"card_value": plain, "variant_matched": variant})
                    break
        # 汇总
        result[num] = {
            "expected_count": expected_count,
            "actual_count": actual_count,
            "count_ok": count_ok,
            "found_titles": titles,
            "required_titles": required_titles,
            "missing_titles": missing_titles,
            "extra_titles": extra_titles,
            "forbidden_variants": forbidden_hits,
            "passed": count_ok and not missing_titles and not extra_titles and not forbidden_hits,
        }
    return result

def check_css_integrity(html):
    """L4 - 校验 Agent 没有自造 CSS 类"""
    # 提取所有 class="..." 中的类名
    class_matches = re.findall(r'class="([^"]+)"', html)
    all_classes = set()
    for cm in class_matches:
        for c in cm.split():
            all_classes.add(c)
    # 找出不在白名单中的类
    unknown = sorted([c for c in all_classes if c not in ALLOWED_CSS_CLASSES])
    return {
        "found_classes": sorted(all_classes),
        "unknown_classes": unknown,
        "passed": len(unknown) == 0,
    }

def check_forbidden_labels(html):
    """L4 - 校验模板固定标题没有被修改（针对第二/五/七章的 data-card 标题）"""
    # 从 REQUIRED_DATA_CARDS 提取所有期望的标题
    expected_all = set()
    for spec in REQUIRED_DATA_CARDS.values():
        for t in spec["required_titles"]:
            expected_all.add(t)
    # 提取报告中所有 <div class="label">...</div> 的实际标题
    label_matches = re.findall(r'<div class="label">(.*?)</div>', html, re.DOTALL)
    actual_labels = set()
    for m in label_matches:
        plain = re.sub(r'<[^>]+>', '', m).strip()
        actual_labels.add(plain)
    # 找出"看起来像但不完全一致"的标题（可疑变体）
    suspicious = []
    for actual in actual_labels:
        if actual in expected_all:
            continue
        # 检查是否近似匹配任何期望标题
        for expected in expected_all:
            # 简单启发式：去掉空格后比较
            actual_normalized = actual.replace(" ", "").replace(" ", "")
            expected_normalized = expected.replace(" ", "").replace(" ", "")
            if actual_normalized == expected_normalized and actual != expected:
                suspicious.append({
                    "expected": expected,
                    "actual": actual,
                    "reason": "空格差异",
                })
                break
            # 检查是否是包含关系
            if len(actual) > 3 and len(expected) > 3:
                if actual in expected or expected in actual:
                    suspicious.append({
                        "expected": expected,
                        "actual": actual,
                        "reason": "包含关系（可能被截断或加前缀）",
                    })
                    break
    return {
        "actual_labels": sorted(actual_labels),
        "suspicious": suspicious,
        "passed": len(suspicious) == 0,
    }

def check_dim5_five_step_evidence(html):
    """H13 - 校验第三章是否包含维度五「联系人身份判定五步法」的 5 行证据。
    每行必须以 [Step N] 开头，N ∈ {1,2,3,4,5}。缺一即硬失败。"""
    cards_dict = split_cards(html)
    chapter_3 = cards_dict.get("三", "")
    if not chapter_3:
        return {"error": "第三章未找到", "passed": False}
    # 去除 HTML 标签后检查纯文本
    plain = re.sub(r'<[^>]+>', '\n', chapter_3)
    required_steps = ["Step 1", "Step 2", "Step 3", "Step 4", "Step 5"]
    missing = []
    for step in required_steps:
        # 匹配 [Step N] 格式，允许前后有空白/中英文标点
        pattern = rf'\[\s*{re.escape(step)}\s*\]'
        if not re.search(pattern, plain):
            missing.append(step)
    return {
        "required_steps": required_steps,
        "missing_steps": missing,
        "passed": len(missing) == 0,
    }


def check_compliance_row_style(html):
    """H14 - 校验第一章合规行是否使用了三态 CSS 类之一。
    合规行必须命中 compliance-row-pass / compliance-row-warn / compliance-row-fail 之一。"""
    cards_dict = split_cards(html)
    chapter_1 = cards_dict.get("一", "")
    if not chapter_1:
        return {"error": "第一章未找到", "passed": False}
    allowed_classes = ["compliance-row-pass", "compliance-row-warn", "compliance-row-fail"]
    found = None
    for cls in allowed_classes:
        if cls in chapter_1:
            found = cls
            break
    if not found:
        return {
            "allowed": allowed_classes,
            "passed": False,
            "reason": "第一章合规行未使用三态 CSS 类高亮（pass/warn/fail）"
        }
    return {"found_class": found, "passed": True}


def check_activity_level(html):
    """L4 - 校验第七章活跃度评估档位（严格四选一）"""
    cards_dict = split_cards(html)
    chapter_7 = cards_dict.get("七", "")
    if not chapter_7:
        return {"error": "第七章未找到", "passed": False}
    # 提取活跃度综合评估块内容
    # 结构: <span class="badge ...">档位</span>
    activity_match = re.search(
        r'活跃度综合评估[：:].*?<span class="badge[^"]*"[^>]*>(.*?)</span>',
        chapter_7, re.DOTALL
    )
    if not activity_match:
        return {"passed": False, "error": "未找到活跃度综合评估档位"}
    level_raw = re.sub(r'<[^>]+>', '', activity_match.group(1)).strip()
    # 检查是否命中禁用词
    for forbidden in FORBIDDEN_ACTIVITY_LEVELS:
        if forbidden in level_raw:
            return {
                "found_level": level_raw,
                "allowed": ALLOWED_ACTIVITY_LEVELS,
                "passed": False,
                "reason": f"档位 '{level_raw}' 命中禁用变体 '{forbidden}',必须改为高/中/低/极低之一",
            }
    # 检查是否属于合法档位
    if level_raw not in ALLOWED_ACTIVITY_LEVELS:
        return {
            "found_level": level_raw,
            "allowed": ALLOWED_ACTIVITY_LEVELS,
            "passed": False,
            "reason": f"档位 '{level_raw}' 不在合法档位 [高/中/低/极低] 中",
        }
    return {"found_level": level_raw, "passed": True}

# ============ 汇总与输出 ============

def run_validation(html_path):
    if not os.path.exists(html_path):
        return {"passed": False, "level": "hard", "error": f"文件不存在: {html_path}"}
    html = load_report(html_path)

    result = {
        "file": html_path,
        "size_bytes": len(html),
        "checks": {}
    }

    # 各项检查
    result["checks"]["placeholder_residue"] = check_placeholder_residue(html)
    result["checks"]["header_fields"] = check_header_fields(html)
    result["checks"]["chapters"] = check_chapters_present(html)
    result["checks"]["duplicate_score_section"] = check_no_duplicate_score_section(html)
    result["checks"]["table_rows"] = check_table_row_counts(html)
    result["checks"]["unknown_ratio"] = check_unknown_ratio(html)
    result["checks"]["score_arithmetic"] = check_score_arithmetic(html)
    result["checks"]["source_coverage"] = check_source_coverage(html)
    result["checks"]["data_cards"] = check_data_cards(html)
    result["checks"]["activity_level"] = check_activity_level(html)
    result["checks"]["css_integrity"] = check_css_integrity(html)
    result["checks"]["forbidden_labels"] = check_forbidden_labels(html)
    result["checks"]["dim5_five_step_evidence"] = check_dim5_five_step_evidence(html)
    result["checks"]["compliance_row_style"] = check_compliance_row_style(html)
    result["checks"]["key_summary"] = check_key_summary(html)
    result["checks"]["reply_strategy"] = check_reply_strategy(html)

    # ============ 硬失败判定 ============
    hard_failures = []
    soft_warnings = []

    # H1: 占位符残留
    if result["checks"]["placeholder_residue"]:
        hard_failures.append({
            "code": "H1",
            "msg": f"HTML 中残留未替换的占位符: {result['checks']['placeholder_residue']}"
        })

    # H2: 头部字段缺失
    hdr = result["checks"]["header_fields"]
    if hdr["missing"] or hdr["empty"]:
        hard_failures.append({
            "code": "H2",
            "msg": f"报告头部字段问题: 缺失={hdr['missing']} 空值={hdr['empty']}"
        })

    # H3: 章节缺失或顺序错乱
    ch = result["checks"]["chapters"]
    if ch["missing_chapters"]:
        hard_failures.append({
            "code": "H3",
            "msg": f"缺失章节: {ch['missing_chapters']}"
        })
    if not ch["order_ok"]:
        hard_failures.append({
            "code": "H3b",
            "msg": f"章节顺序错乱, 实际顺序: {ch['found_order']}"
        })
    if ch["name_mismatch"]:
        soft_warnings.append({
            "code": "S1",
            "msg": f"章节名与规范不完全一致: {ch['name_mismatch']}"
        })

    # H4: 存在独立的"综合评分与决策"章节
    if result["checks"]["duplicate_score_section"]:
        hard_failures.append({
            "code": "H4",
            "msg": "报告中存在'综合评分与决策'独立章节，与顶部评分总览卡片重复。请删除底部章节。"
        })

    # H5: 表格行数不足
    for num, info in result["checks"]["table_rows"].items():
        if not info["passed"]:
            hard_failures.append({
                "code": "H5",
                "msg": f"第{num}章内容单元数 {info['effective']} 低于最小值 {info['min_required']} (表格{info['table_rows']}+卡片{info['data_cards']+info['decision_cards']})"
            })

    # H6: 未查到比例硬失败
    for num, info in result["checks"]["unknown_ratio"].items():
        if info["hard_fail"]:
            hard_failures.append({
                "code": "H6",
                "msg": f"第{num}章'未查到'占比 {info['ratio']*100:.1f}% 超过硬阈值 {UNKNOWN_HARD_THRESHOLD*100}%, 需重新调研本章"
            })
        elif info["soft_warn"]:
            soft_warnings.append({
                "code": "S2",
                "msg": f"第{num}章'未查到'占比 {info['ratio']*100:.1f}% 高于软阈值 {UNKNOWN_THRESHOLD*100}%, 建议补齐"
            })

    # H7: 评分算术错误
    sc = result["checks"]["score_arithmetic"]
    if "error" in sc:
        hard_failures.append({"code": "H7", "msg": sc["error"]})
    elif not sc["passed"]:
        hard_failures.append({
            "code": "H7",
            "msg": f"综合评分算术错误: 显示 {sc['displayed']}, 六维加权和 {sc['calculated']}, 误差 {sc['diff']}"
        })

    # H8: 来源覆盖
    for num, info in result["checks"]["source_coverage"].items():
        if not info["passed"]:
            soft_warnings.append({
                "code": "S3",
                "msg": f"第{num}章缺少来源URL或证据说明"
            })

    # H9: 数据卡片规范（L4 - 卡片数量/标题/禁用变体）
    for num, info in result["checks"]["data_cards"].items():
        if "error" in info:
            hard_failures.append({"code": "H9", "msg": f"第{num}章卡片校验失败: {info['error']}"})
            continue
        if not info["count_ok"]:
            hard_failures.append({
                "code": "H9",
                "msg": f"第{num}章数据卡片数量错误: 期望 {info['expected_count']} 张, 实际 {info['actual_count']} 张"
            })
        if info["missing_titles"]:
            hard_failures.append({
                "code": "H9",
                "msg": f"第{num}章缺失必需卡片: {info['missing_titles']}"
            })
        if info["extra_titles"]:
            hard_failures.append({
                "code": "H9",
                "msg": f"第{num}章存在自选新增卡片(禁止): {info['extra_titles']}"
            })
        if info["forbidden_variants"]:
            hard_failures.append({
                "code": "H9",
                "msg": f"第{num}章存在'未查到'变体表述(须统一为'数据暂缺'): {info['forbidden_variants']}"
            })

    # H10: 第七章活跃度档位
    al = result["checks"]["activity_level"]
    if "error" in al:
        hard_failures.append({"code": "H10", "msg": f"第七章活跃度校验失败: {al['error']}"})
    elif not al["passed"]:
        hard_failures.append({
            "code": "H10",
            "msg": f"第七章活跃度档位不合规: {al.get('reason', 'unknown')}. 找到: '{al.get('found_level', '')}', 允许: {al.get('allowed', [])}"
        })

    # H11: CSS 完整性（Agent 不允许自造 CSS 类）
    css = result["checks"]["css_integrity"]
    if not css["passed"]:
        hard_failures.append({
            "code": "H11",
            "msg": f"发现 Agent 自造的 CSS 类（禁止修改模板样式）: {css['unknown_classes']}"
        })

    # H12: 卡片标题被修改（可疑变体）
    fl = result["checks"]["forbidden_labels"]
    if not fl["passed"]:
        for s in fl["suspicious"]:
            hard_failures.append({
                "code": "H12",
                "msg": f"卡片标题被修改: 期望 '{s['expected']}', 实际 '{s['actual']}' ({s['reason']})"
            })

    # H13: 维度五五步法证据缺失
    fs = result["checks"]["dim5_five_step_evidence"]
    if "error" in fs:
        hard_failures.append({"code": "H13", "msg": f"第三章五步法证据校验失败: {fs['error']}"})
    elif not fs["passed"]:
        hard_failures.append({
            "code": "H13",
            "msg": f"第三章缺失维度五「联系人身份判定五步法」证据行: {fs['missing_steps']}。必须补齐 [Step 1]~[Step 5] 五行"
        })

    # H14: 第一章合规行未使用三态 CSS 类
    cr = result["checks"]["compliance_row_style"]
    if "error" in cr:
        hard_failures.append({"code": "H14", "msg": f"第一章合规行校验失败: {cr['error']}"})
    elif not cr["passed"]:
        hard_failures.append({
            "code": "H14",
            "msg": f"第一章合规与制裁筛查行未使用高亮 CSS 类。允许: {cr.get('allowed', [])}"
        })

    # H15: 固定六格摘要或纯文字客户分级不合规
    ks = result["checks"]["key_summary"]
    if not ks["passed"]:
        hard_failures.append({
            "code": "H15",
            "msg": (
                "关键信息摘要结构不合规: "
                f"数量={ks['actual_count']}/6, 标题={ks['found_labels']}, "
                f"空值={ks['empty_values']}, 位置正确={ks['position_ok']}, "
                f"纯文字分级={ks['text_status_present']}, 禁用视觉={ks['forbidden_visuals']}"
            ),
        })

    # H16: 邮件回复策略必须完整且位于第九章之后。
    rs = result["checks"]["reply_strategy"]
    if not rs["passed"] or not rs["status_ok"]:
        hard_failures.append({
            "code": "H16",
            "msg": (
                "邮件回复策略不合规: "
                f"缺失字段={rs['missing_fields']}, 位置正确={rs['position_ok']}, "
                f"草稿状态='{rs['status']}'"
            ),
        })

    result["hard_failures"] = hard_failures
    result["soft_warnings"] = soft_warnings

    if hard_failures:
        result["passed"] = False
        result["level"] = "hard"
        # 提示需要重跑的章节
        chapters_to_rerun = set()
        for f in hard_failures:
            m = re.search(r'第([一二三四五六七八九])章', f["msg"])
            if m:
                chapters_to_rerun.add(m.group(1))
        result["chapters_to_rerun"] = sorted(chapters_to_rerun)
    elif soft_warnings:
        result["passed"] = True
        result["level"] = "soft"
    else:
        result["passed"] = True
        result["level"] = "pass"

    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="买家背调报告校验脚本")
    parser.add_argument("html_path", help="要校验的 HTML 报告路径")
    parser.add_argument("--json-only", action="store_true", help="仅输出 JSON,不输出摘要")
    args = parser.parse_args()

    result = run_validation(args.html_path)

    if args.json_only:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        # 人类可读摘要
        print("=" * 70)
        print(f"校验文件: {result.get('file', 'N/A')}")
        print(f"结果: {'通过' if result.get('passed') else '未通过'} (级别: {result.get('level', 'N/A')})")
        print(f"硬失败: {len(result.get('hard_failures', []))} 项")
        print(f"软警告: {len(result.get('soft_warnings', []))} 项")

        if result.get("hard_failures"):
            print("\n[硬失败明细]")
            for f in result["hard_failures"]:
                print(f"  [{f['code']}] {f['msg']}")

        if result.get("soft_warnings"):
            print("\n[软警告明细]")
            for w in result["soft_warnings"]:
                print(f"  [{w['code']}] {w['msg']}")

        if result.get("chapters_to_rerun"):
            print(f"\n[需重跑章节] 第 {'、'.join(result['chapters_to_rerun'])} 章")

        print("\n=== 完整 JSON 结果 ===")
        print(json.dumps(result, ensure_ascii=False, indent=2))

    # 退出码
    if not result.get("passed"):
        sys.exit(1)
    elif result.get("level") == "soft":
        sys.exit(2)
    else:
        sys.exit(0)
