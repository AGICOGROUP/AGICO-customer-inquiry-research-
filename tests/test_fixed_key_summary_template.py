from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "agico-customer-inquiry-research" / "assets" / "report_template.html"

EXPECTED_LABELS = ["客户类型", "核心需求", "采购参数", "身份核验", "付款建议", "下一动作"]
EXPECTED_VALUES = [
    "{{SUMMARY_BUYER_TYPE}}",
    "{{SUMMARY_CORE_DEMAND}}",
    "{{SUMMARY_PURCHASE_PARAMS}}",
    "{{SUMMARY_IDENTITY_STATUS}}",
    "{{SUMMARY_PAYMENT_ADVICE}}",
    "{{SUMMARY_NEXT_ACTION}}",
]


class SummaryParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items = 0
        self.labels = []
        self.values = []
        self.classes = set()
        self.ids = set()
        self.capture = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get("class", "").split())
        self.classes.update(classes)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if "data-summary-item" in attrs:
            self.items += 1
        if "key-summary-label" in classes:
            self.capture = "label"
        elif "key-summary-value" in classes:
            self.capture = "value"

    def handle_data(self, data):
        value = data.strip()
        if not value or not self.capture:
            return
        target = self.labels if self.capture == "label" else self.values
        target.append(value)

    def handle_endtag(self, tag):
        if tag == "div":
            self.capture = None


def main():
    html = TEMPLATE.read_text(encoding="utf-8")
    parser = SummaryParser()
    parser.feed(html)

    assert parser.items == 6, f"摘要卡片必须恰好 6 格，实际 {parser.items}"
    assert parser.labels == EXPECTED_LABELS, f"摘要标题或顺序错误: {parser.labels}"
    assert parser.values == EXPECTED_VALUES, f"摘要占位符或顺序错误: {parser.values}"
    assert "risk-status-text" in parser.classes, "客户分级必须使用纯文字结构"
    assert "risk-dot" not in parser.classes, "模板不得保留信号灯圆点"
    assert "risk-status-pill" not in parser.ids, "模板不得保留半透明胶囊"
    assert html.index("关键信息摘要") < html.index("综合评分总览"), "摘要必须位于评分总览上方"
    print("PASS: 固定六格摘要模板合同成立")


if __name__ == "__main__":
    main()
