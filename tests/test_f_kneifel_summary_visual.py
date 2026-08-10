from html.parser import HTMLParser
from pathlib import Path


REPORT = Path(r"D:\AGICO-Customer-Inquiry-Research\reports\F_Kneifel_个人买家_背调报告_v1_20260810.html")


class ReportParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.classes = []
        self.ids = []
        self.executive_items = 0
        self.score_grade_badges = 0
        self.text = []
        self._capture_num = False
        self.chapter_numbers = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        classes = attr_map.get("class", "").split()
        self.classes.extend(classes)
        if attr_map.get("id"):
            self.ids.append(attr_map["id"])
        if "data-executive-item" in attr_map:
            self.executive_items += 1
        if "data-score-grade" in attr_map:
            self.score_grade_badges += 1
        self._capture_num = tag == "span" and "num" in classes

    def handle_endtag(self, tag):
        if tag == "span":
            self._capture_num = False

    def handle_data(self, data):
        value = data.strip()
        if value:
            self.text.append(value)
            if self._capture_num and value in "一二三四五六七八九":
                self.chapter_numbers.append(value)


def main():
    html = REPORT.read_text(encoding="utf-8")
    parser = ReportParser()
    parser.feed(html)

    assert "value-score-gauge" in parser.classes, "左侧评分圆环必须保留"
    assert "4.0" in parser.text, "综合评分必须保持 4.0"
    assert "risk-status-pill" in parser.ids, "右上角风险提示必须升级为醒目胶囊"
    assert "executive-strip" in parser.ids, "综合评分右侧必须有三项决策看板"
    assert parser.executive_items == 3, "决策看板必须正好三张卡"
    assert parser.score_grade_badges == 6, "六维评分必须全部使用彩色档位标签"
    assert "关键机会" in parser.text
    assert "核心风险" in parser.text
    assert "下一动作" in parser.text
    assert parser.chapter_numbers == list("一二三四五六七八九"), "九章编号和顺序不得改变"

    print("PASS: summary visual structure is complete and report content is preserved")


if __name__ == "__main__":
    main()
