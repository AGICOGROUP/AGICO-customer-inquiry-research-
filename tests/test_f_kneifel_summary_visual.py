from html.parser import HTMLParser
from pathlib import Path


REPORT = Path(r"D:\AGICO-Customer-Inquiry-Research\reports\F_Kneifel_个人买家_背调报告_v1_20260810.html")


class ReportParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.classes = []
        self.ids = []
        self.summary_items = 0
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
        if "data-summary-item" in attr_map:
            self.summary_items += 1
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
    assert "risk-status-text" in parser.classes, "右上角必须是纯彩色分级文字"
    assert "risk-status-pill" not in parser.ids, "不得保留半透明胶囊"
    assert "risk-dot" not in parser.classes, "不得保留信号灯圆点"
    assert "executive-strip" not in parser.ids, "旧三卡看板必须由固定六格摘要取代"
    assert parser.summary_items == 6, "关键信息摘要必须恰好六格"
    assert parser.score_grade_badges == 6, "六维评分必须全部使用彩色档位标签"
    expected_summary = [
        "客户类型", "个人买家｜公司主体待核实",
        "核心需求", "家禽与马匹用小型饲料颗粒机",
        "采购参数", "产能、电制、颗粒直径数据暂缺",
        "身份核验", "仅姓名与 Gmail，企业身份待核验",
        "付款建议", "首单预付，不提供开放账期",
        "下一动作", "补齐 KYC 与六项技术参数后报价",
    ]
    for value in expected_summary:
        assert value in parser.text, f"摘要缺少固定内容: {value}"
    assert html.index("关键信息摘要") < html.index("综合评分总览")
    assert parser.chapter_numbers == list("一二三四五六七八九"), "九章编号和顺序不得改变"

    print("PASS: summary visual structure is complete and report content is preserved")


if __name__ == "__main__":
    main()
