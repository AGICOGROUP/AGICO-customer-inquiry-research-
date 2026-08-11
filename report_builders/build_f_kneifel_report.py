from pathlib import Path


ROOT = Path(r"D:\AGICO-Customer-Inquiry-Research")
TEMPLATE = ROOT / "agico-customer-inquiry-research" / "assets" / "report_template.html"
REPORT = ROOT / "reports" / "F_Kneifel_个人买家_背调报告_v1_20260810.html"


def rows(items, row_class=""):
    cls = f' class="{row_class}"' if row_class else ""
    return "\n".join(
        f"<tr{cls}>" + "".join(f"<td>{cell}</td>" for cell in item) + "</tr>"
        for item in items
    )


def decision_card(role, name, title, background):
    return (
        '<div class="decision-card">'
        f'<div class="role">{role}</div><div class="name">{name}</div>'
        f'<div class="title">{title}</div><div class="background">{background}</div></div>'
    )


score_data = [
    ("买家真实性 / 企业实力", "2.5", "E", "仅姓名与个人 Gmail；企业主体、注册记录、买方官网均缺失", "0.50", "第一、二章"),
    ("需求意向 / 紧迫性", "2.0", "C", "明确要购入 pellet maker，并说明家禽与马匹用途；规格、数量、交期、预算未说明", "1.20", "第二、五章"),
    ("综合风险（反向）", "1.5", "E", "加拿大宏观环境可控，但买方企业实体和经营规模无法验证；按最差子项取档", "0.30", "第一、四章"),
    ("付款风险（反向）", "1.5", "E", "个人邮箱；无公开财务、信用、贸易或历史成交证据", "0.30", "第四章"),
    ("决策集中度", "1.5", "C", "职位和授权均缺失；按 R2 信息缺失规则取 C 档默认值", "0.90", "第三章"),
    ("机会匹配度", "1.0", "B", "询盘产品与我方小型饲料颗粒机直接匹配，但需确认禽料/马料配方与产能边界", "0.80", "第五、八章"),
]
grade_badges = {"A": "badge-low", "B": "badge-low", "C": "badge-mid", "D": "badge-mid", "E": "badge-high", "F": "badge-extreme"}
score_rows = "\n".join(
    "<tr>" + "".join(f"<td>{v}</td>" for v in item[:2])
    + f'<td><span class="badge {grade_badges[item[2]]}" data-score-grade="{item[2]}">{item[2]}</span></td>'
    + f"<td>{item[3]}</td>"
    + f'<td class="dim-score">{item[4]}</td><td>{item[5]}</td></tr>'
    for item in score_data
)

section_1 = rows([
    ("买方主体名称", "用户原始询盘", "F Kneifel；当前按个人买家线索建档，不把 From 链接当作买方官网。"),
    ("联系邮箱", "用户原始询盘；邮箱域名核验", "rickibri@gmail.com；Gmail 为公共邮箱，无法提供企业域名归属证据。"),
    ("公司法定名称", "加拿大联邦/省级工商检索前置条件核对", "数据暂缺；未提供公司名或注册省份，无法进行唯一实体检索。"),
    ("公司注册号与状态", "Corporations Canada：https://ised-isde.canada.ca/site/corporations-canada/en", "数据暂缺；缺少法定实体名，不能可靠关联注册记录。"),
    ("买方官方网站/域名", "用户原始询盘字段核对", "数据暂缺；From=https://www.feedpelletplants.com/small-feed-pellet-machine.html 为我方获客页面，不是买方网站。"),
    ("联系人职位", "用户原始询盘；公开身份检索", "数据暂缺；询盘未给出职位，公开结果也没有可唯一归属的职业资料。"),
    ("注册地址/经营地址", "加拿大企业注册与公开目录核验前置条件", "数据暂缺；姓名首字母不足以唯一定位地址。"),
    ("所有人/最终受益人", "公司主体与注册文件前置条件核对", "数据暂缺；不得从个人邮箱或措辞推断所有权。"),
    ("成立年份与经营历史", "公司主体、官网历史、Wayback 前置条件核对", "数据暂缺；缺少买方公司和域名。"),
    ("公开邮箱/姓名足迹", "Google 精确查询：https://www.google.com/search?q=%22rickibri%40gmail.com%22；姓名查询：https://www.google.com/search?q=%22F+Kneifel%22+Canada", "精确邮箱未出现可核验商业结果；姓名结果存在多个异国或不同行业同姓实体，均不能归属于本线索。"),
    ("询盘与产品一致性", "原始询盘；我方产品页：https://www.feedpelletplants.com/small-feed-pellet-machine.html", "一致：页面机型适用于 chicken、horse 等，功率 4–30 kW、产能 90–1000 kg/h；但买方实际产能和电制待确认。"),
    ("合规与制裁筛查", "美国 CSL、OFAC SDN/Non-SDN、联合国清单、加拿大自主制裁名单机器可读文件（2026-08-10 下载直查）", "公开名单未发现 F Kneifel / Kneifel / rickibri@gmail.com 的匹配。仅为公开筛查结果，不代表法律意义上的合规通过；签约前仍需法定全名、地址、出生日期或公司号复核。"),
])
# Highlight the compliance row without changing the template structure.
section_1 = section_1.rsplit("<tr>", 1)[0] + '<tr class="compliance-row-warn">' + section_1.rsplit("<tr>", 1)[1]

section_2_purchase = rows([
    ("购买主体/经营性质", "个人自用、小农场或商业饲料业务尚未确认", "用户原始询盘", "低"),
    ("目标动物", "家禽 + 马匹", "用户原始询盘原文", "高"),
    ("主机数量", "初始按 1 台进行需求澄清，不作为已确认数量", "询盘使用单数 a pellet maker；销售假设", "中"),
    ("所需产能", "数据暂缺；需确认每小时或每日饲喂量", "首轮必须提问", "低"),
    ("原料与配方", "数据暂缺；需分别确认禽料谷物配方与马料草粉/苜蓿比例", "首轮必须提问", "低"),
    ("电力条件", "数据暂缺；加拿大常见 60 Hz，具体电压/相数和现场容量需买方确认", "不可仅凭国家推断现场电制", "低"),
    ("配套设备", "粉碎、混合、筛分/冷却是否需要取决于原料形态和成品要求", "我方产品工艺与需求逻辑", "中"),
    ("预算/采购时间", "数据暂缺；需确认预算、目的港/邮编和期望投产日期", "首轮必须提问", "低"),
])

section_3_cards = "\n".join([
    decision_card("已知联系人", "F Kneifel", "职位与授权：数据暂缺", "直接提交购买意向，是当前唯一沟通入口；不能据此认定其为 Owner 或最终决策人。"),
    decision_card("待识别角色", "技术/运营审批人", "农场运营、电工或设备使用负责人", "需确认原料、配方、产能、60 Hz 电源、设备认证与安装条件；姓名和职位数据暂缺。"),
])

section_3_influence = rows([
    ("[Step 1] 职位取值优先级", "职位数据暂缺", "询盘签名仅有 F Kneifel，无 title/company", "首封邮件直接询问其角色、农场/业务名称及是否由本人批准设备采购。"),
    ("[Step 2] 决策链层级客观量化", "无法量化；按缺失信息处理", "没有 Owner/Director/Manager 等关键词，也无公司组织信息", "先识别经济决策人、技术使用人、付款主体三类角色。"),
    ("[Step 3] 一票降档", "命中：身份与授权均不可核验", "个人 Gmail + 无公司/职位/地址", "维度五不得高于 C；大额报价前取得付款主体资料。"),
    ("[Step 4] 一票升档", "未命中", "“Want to purchase”表示需求，不等同 Owner/采购授权证明", "若对方补充 Owner/Director 身份并由企业邮箱或注册文件佐证，再复评。"),
    ("[Step 5] 证据链标注", "C 档默认值", "原始询盘 + 精确邮箱/姓名检索；R2 信息缺失规则", "记录所有补证，避免把同姓骑手、医生或目录条目张冠李戴。"),
    ("F Kneifel", "当前唯一高影响沟通人；实际权限未知", "选型、价格、交期、用途适配", "用 6 个技术问题换取完整需求，不先给无条件底价。"),
    ("技术/运营审批人（待确认）", "对电制、安全与使用效果有潜在否决权", "60 Hz、电压/相数、CSA/cUL/cETL、原料含水率、颗粒直径", "提供选型表、视频、布置尺寸和合规边界；要求其书面确认现场条件。"),
])

section_4_risk = rows([
    ("国家/转移风险", "加拿大市场制度与支付基础设施成熟；本案主要风险不在国家而在买方身份不完整", "低", "EDC 风险方法：https://www.edc.ca/en/article/prepare-emerging-market-risks.html"),
    ("制裁/出口管制", "四组权威机器可读名单公开筛查未发现匹配；身份字段不足，仍需复核", "中", "https://www.trade.gov/consolidated-screening-list；https://ofac.treasury.gov/sanctions-list-service；https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list；加拿大名单"),
    ("企业实体真实性", "公司名、注册号、地址均数据暂缺", "高", "用户原始询盘；Corporations Canada"),
    ("邮箱可信度", "个人 Gmail，与企业主体无法绑定", "高", "rickibri@gmail.com 域名属性"),
    ("财务透明度", "营收、资产、征信、银行或贸易参考均数据暂缺", "高", "缺少法定主体，无法启动信用报告"),
    ("历史采购/海关记录", "数据暂缺；个人姓名不足以可靠查询进口主体", "高", "WITS 只能支持国家市场，不支持该买方身份"),
    ("付款欺诈/变更", "尚无付款指令；需防范第三方付款、临时改账户、超额付款退款等", "中", "标准出口收款控制"),
    ("产品合规与现场安全", "加拿大电气设备通常需认可认证标志；当前机型认证范围数据暂缺", "高", "Health Canada：https://www.canada.ca/en/health-canada/topics/consumer-product-safety-education/online-shopping/electrical-products.html"),
    ("配方与成品责任", "禽料和马料对原料、营养与颗粒尺寸要求不同；设备适用不等于配方合规", "中", "CFIA：https://inspection.canada.ca/en/animal-health/livestock-feeds/labelling-and-standards"),
])

section_4_payment = rows([
    ("样机/小额订单（≤USD 10,000）", "100% T/T 预付；或平台/信用卡全额到款后排产", "核验付款人名称与订单主体一致；仅从我方固定账户收款；确认清关和税费承担。"),
    ("标准设备订单（USD 10,001–30,000）", "建议 50% T/T 定金 + 50% 发货前付清", "收到法定主体、地址、电话、采购确认书；完成视频验货/FAT；余款到账后放单。"),
    ("成套线或更高金额（>USD 30,000）", "优先不可撤销即期 L/C，或 40% 定金 + 60% 发货前付清并投保", "银行/征信复核、合同审查、最终用户声明、制裁复筛；不提供开放账期。"),
])

section_5_match = rows([
    ("同时服务家禽与马匹，配方和颗粒规格不同", "小型平模机可选不同模孔；按两类饲料分别确认 2–8 mm 范围与原料配方", "“We can size the die and process separately for poultry and horse feed instead of forcing one recipe onto both.”"),
    ("实际需求可能从自用小批量到商业化，产能跨度大", "ZLSP B 系列 90–1000 kg/h；更高产能可转环模方案", "“Your hourly feed demand is the key variable—once confirmed, we can avoid both under-sizing and unnecessary investment.”"),
    ("加拿大 60 Hz、电压/相数与现场供电需匹配", "按确认电制配置电机与电控；发货前书面冻结技术参数", "“Please share voltage, phase and available amperage so the machine is configured for your site.”"),
    ("加拿大电气认证与机器安全要求", "报价中逐项说明认证状态、护罩、急停、说明书和可选第三方评估", "“We will state the certification scope clearly before order so there is no installation surprise in Canada.”"),
    ("原料可能需要粉碎、混合及含水率控制", "可提供单机或粉碎—混合—制粒的模块化组合", "“Tell us whether your material is grain meal, alfalfa/hay or a premix; this determines the minimum line you actually need.”"),
])

section_5_policy = rows([
    ("Feeds Regulations, 2024 的许可要求自 2025-12-17 起实施", "若买方制造并跨省销售、出口或处理进口饲料，可能需要 CFIA 饲料许可；农场自用存在豁免情形", "https://inspection.canada.ca/en/animal-health/livestock-feeds/preventive-control-plans-and-licences/licensing-guidance"),
    ("加拿大电气产品认证要求", "整机或现场可能需 CSA/cUL/cETL 等认可标志/评估；必须在报价前澄清，而非默认已满足", "https://www.canada.ca/en/health-canada/topics/consumer-product-safety-education/online-shopping/electrical-products.html"),
    ("HS 8436.10.00 及 2026 加拿大税则", "该品类属于动物饲料制备机械；最终税率、原产地和税费由进口商/报关行按具体配置确认", "https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/2026/html/tblmod-eng.html"),
])

section_6_competitors = rows([
    ("GEMCO / 同类小型线", "中国", "600–1000 kg/h 小型饲料颗粒线，宣称适用于 horse/chicken 等", "数据暂缺", "按项目", "用途覆盖直接、成套展示清晰", "公开页未提供加拿大认证和本案交期/落地价", "用 90–1000 kg/h 梯度、明确电制/认证边界和更细需求问诊争取信任"),
    ("Yuzhuo Machinery", "中国", "2.2–22 kW 平模机，60–800 kg/h，2.5–10 mm", "数据暂缺", "询价确认", "参数范围清楚，主打小农场/家庭工坊", "公开页未给本案到加拿大总成本与认证范围", "给出落地配置、易损件包、视频验货和售后响应承诺"),
    ("CanaPro Grain Tech", "加拿大", "从小型专业饲料厂到大型商业线，含 pellet mill 与配套", "数据暂缺", "项目制", "本地工程与加拿大项目参考强", "更偏成套工程，可能高于个人/小农场预算", "以紧凑、低门槛单机/模块化扩展切入，但不与本地合规服务硬碰硬"),
])

section_7 = {
    "SEC7_CARD1_VALUE": "数据暂缺", "SEC7_CARD1_SRC": "买方域名未提供，无法建立 SimilarWeb 查询对象",
    "SEC7_CARD2_VALUE": "数据暂缺", "SEC7_CARD2_SRC": "买方域名未提供，无法识别访客来源国",
    "SEC7_CARD3_VALUE": "数据暂缺", "SEC7_CARD3_SRC": "买方品牌/公司名未提供，无法建立唯一 Trends 主题",
    "SEC7_CARD4_VALUE": "数据暂缺", "SEC7_CARD4_SRC": "买方品牌/公司名未提供，无法唯一检索 Meta Ad Library",
    "SEC7_CARD5_VALUE": "数据暂缺", "SEC7_CARD5_SRC": "LinkedIn 精确姓名/加拿大检索无可唯一归属公司页",
    "SEC7_CARD6_VALUE": "数据暂缺", "SEC7_CARD6_SRC": "无买方品牌、域名或唯一社媒标识",
    "SEC7_CARD7_VALUE": "数据暂缺", "SEC7_CARD7_SRC": "无买方品牌、域名或唯一频道标识",
    "SEC7_CARD8_VALUE": "数据暂缺", "SEC7_CARD8_SRC": "买方官网域名未提供，无法查询 Wayback",
}

section_8 = rows([
    ("小型单机快速选型", "高", "高", "P1", "24–48 小时内索取日产/时产、原料、电制、颗粒直径、邮编和投产时间，输出 2 档方案。"),
    ("禽料/马料双用途模具方案", "高", "中", "P1", "分别确认禽料与马料目标直径及配方，建议独立模盘/工艺参数，避免用一个参数覆盖两种饲料。"),
    ("加拿大电制与认证澄清包", "高", "中", "P1", "报价前给出 60 Hz、电压/相数、整机认证状态、护罩/急停和现场评估责任清单。"),
    ("单机到模块化小线升级", "中", "高", "P2", "先从 pellet mill 成交；若原料为整粒/草料，再增配粉碎、混合、筛分或冷却。"),
    ("易损件与远程售后包", "中", "高", "P2", "报价含首年模盘/压辊建议、英文手册、调试视频和远程排障窗口。"),
    ("身份核验换取正式报价", "高", "高", "P0 风控", "正式 PI 前取得公司/农场名称、完整地址、电话、付款主体和最终用户确认；信息不一致则暂停。"),
])

icebreakers = "\n".join([
    "<li><strong>双物种切入：</strong>您提到同时给家禽和马匹使用；两类饲料的原料与颗粒直径通常不同，我们可以先把两套工况分开选型。</li>",
    "<li><strong>避免选大或选小：</strong>我方页面覆盖 90–1000 kg/h；只要提供每天用料量和运行小时数，就能快速锁定更经济的型号。</li>",
    "<li><strong>加拿大落地：</strong>在报价前先确认 60 Hz、电压/相数及当地认可的电气认证要求，可避免设备到场后出现安装障碍。</li>",
])

email_draft = (
    "<strong>Subject: Pellet maker for poultry and horse feed — a few details for correct sizing</strong><br><br>"
    "Dear F Kneifel,<br><br>Thank you for your inquiry about a pellet maker for poultry and horses. "
    "Our small feed pellet machines cover approximately 90–1,000 kg/h and can be configured with different die sizes. "
    "Because poultry feed and horse feed may use different ingredients and pellet diameters, could you please confirm:<br>"
    "1) required output per hour or per day; 2) main raw materials; 3) desired pellet diameter for each animal; "
    "4) site voltage, phase and frequency; 5) delivery postal code/city in Canada; and 6) your target purchase date.<br><br>"
    "Please also share your farm or company name. Once we have these details, we will recommend two suitable options with price, power, delivery scope and spare parts.<br><br>"
    "Best regards,<br>AGICO Sales Team"
)

section_9 = rows([
    ("7 天", "发送首封资格确认邮件：索取公司/农场名、完整地址、电话、产能、原料、电制、颗粒直径、邮编、预算与交期。", "销售", "买方至少回复 6 个核心问题并提供可核验主体", "当前邮箱可达"),
    ("7 天", "根据回复制作“经济型/升级型”两档选型，明确主机、模盘、易损件、功率、产能假设与不含项。", "技术销售", "选型假设被买方书面确认", "收到原料与产能数据"),
    ("7 天", "完成身份复核：公司/农场名称、注册/地址、电话、付款主体、最终用途；用完整法定名重跑制裁名单。", "风控/销售", "主体一致且权威名单复筛无公开匹配", "买方补齐法定身份"),
    ("7 天", email_draft, "销售", "发送后 3 个工作日内获得实质回复", "不附无条件底价；不承诺未确认认证"),
    ("30 天", "提供视频演示/远程技术会，逐项确认禽料与马料的配方、原料粒度/含水率和模孔。", "技术工程师", "形成双方确认的技术参数表", "买方提供样品或配方信息"),
    ("30 天", "提交正式报价/PI：Incoterm、目的地、包装、交期、付款节点、保修、备件、安装支持和认证状态逐条列明。", "销售/单证", "买方确认商务条款并提出可处理异议", "技术配置冻结；运费有效"),
    ("30 天", "对中高金额订单执行视频验厂/银行或贸易参考核验；仅接受同名付款主体。", "风控/财务", "通过 KYC；付款路径无第三方或临时改账异常", "买方同意提供资料"),
    ("90 天", "按合同完成 FAT/视频验货，记录空载/负载测试、产能条件、安全装置和装箱清单。", "生产/质检", "验收记录由买方确认，尾款到账", "原料测试条件、验收标准已写入合同"),
    ("90 天", "发运与清关协同：向买方/报关行提供 HS 建议、商业发票、装箱单、木包装要求与认证文件范围。", "单证/物流", "文件预审通过，买方明确进口商责任", "目的港/地址与 Incoterm 已确认"),
    ("90 天", "交付后 7/30/60 天回访，跟踪首次制粒、模盘磨合、备件消耗与扩线条件。", "售后/销售", "成功运行并形成可验证案例；识别粉碎/混合/冷却增购机会", "买方提供运行数据和视频"),
])

sources = [
    ("用户原始询盘", "Name: F Kneifel；Email: rickibri@gmail.com；Want to purchase a pellet maker for poultry and horses；Country: Canada"),
    ("我方来源产品页", "https://www.feedpelletplants.com/small-feed-pellet-machine.html"),
    ("美国 Consolidated Screening List", "https://www.trade.gov/consolidated-screening-list"),
    ("OFAC Sanctions List Service", "https://ofac.treasury.gov/sanctions-list-service"),
    ("联合国安理会 Consolidated List", "https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list"),
    ("加拿大 Consolidated Autonomous Sanctions List", "https://www.international.gc.ca/world-monde/international_relations-relations_internationales/sanctions/consolidated-consolide.aspx/?lang=eng"),
    ("Corporations Canada", "https://ised-isde.canada.ca/site/corporations-canada/en"),
    ("加拿大动物食品制造业统计（ISED/Statistics Canada）", "https://ised-isde.canada.ca/app/ixb/cis/manufacturing-fabrication/31111"),
    ("加拿大该行业企业数量与结构", "https://ised-isde.canada.ca/app/ixb/cis/businesses-entreprises/3111"),
    ("WITS/UN Comtrade：加拿大 HS 843610 进口（2024）", "https://wits.worldbank.org/trade/comtrade/en/country/CAN/year/2024/tradeflow/Imports/partner/ALL/product/843610"),
    ("Bank of Canada 日汇率", "https://www.bankofcanada.ca/rates/exchange/daily-exchange-rates/"),
    ("CFIA：Feeds Regulations 2024 许可指引", "https://inspection.canada.ca/en/animal-health/livestock-feeds/preventive-control-plans-and-licences/licensing-guidance"),
    ("CFIA：饲料标签与标准", "https://inspection.canada.ca/en/animal-health/livestock-feeds/labelling-and-standards"),
    ("Health Canada：电气产品认证标志", "https://www.canada.ca/en/health-canada/topics/consumer-product-safety-education/online-shopping/electrical-products.html"),
    ("CBSA：2026 加拿大海关税则", "https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/2026/html/tblmod-eng.html"),
    ("GEMCO 竞品小型饲料线", "https://www.gemcopelletmills.com/small-feed-pellets-line.html"),
    ("Yuzhuo 小型饲料颗粒机", "https://www.yzmch.com/particle-machine/pellet-machine/small-feed-pellet-machine.html"),
    ("CanaPro Grain Tech 饲料加工方案", "https://canaprograin.com/feed-processing/"),
]

values = {
    "COMPANY_NAME": "F Kneifel（个人买家｜公司待核实）",
    "INVESTIGATION_DATE": "2026-08-10",
    "CONTACT_NAME": "F Kneifel",
    "CONTACT_TITLE": "数据暂缺（身份/职位待核实）",
    "CONTACT_EMAIL": "rickibri@gmail.com",
    "COUNTRY": "加拿大",
    "COMPANY_WEBSITE": "数据暂缺（From 为我方获客页面，不是买方官网）",
    "OPPORTUNITY_SOURCE": "用户提供-直接录入（来源页：feedpelletplants.com/small-feed-pellet-machine.html）",
    "DATA_COMPLETENESS_STATEMENT": "本报告基于用户提供的姓名、Gmail、国家、用途和我方来源页完成。买方公司、注册地址、职位、预算、产能、付款主体及买方官网均数据暂缺，因此按“个人买家线索”保守评级。公开名单筛查只是初筛，不构成法律或信用结论。",
    "RISK_STATUS_TEXT": "P3 · 谨慎跟进｜身份待核验",
    "SUMMARY_BUYER_TYPE": "个人买家｜公司主体待核实",
    "SUMMARY_CORE_DEMAND": "家禽与马匹用小型饲料颗粒机",
    "SUMMARY_PURCHASE_PARAMS": "产能、电制、颗粒直径数据暂缺",
    "SUMMARY_IDENTITY_STATUS": "仅姓名与 Gmail，企业身份待核验",
    "SUMMARY_PAYMENT_ADVICE": "首单预付，不提供开放账期",
    "SUMMARY_NEXT_ACTION": "补齐 KYC 与六项技术参数后报价",
    "VALUE_SCORE_BORDER_COLOR": "#f59e0b",
    "VALUE_SCORE_GAUGE_COLOR": "#f59e0b",
    "VALUE_SCORE_TEXT_COLOR": "#92400e",
    "VALUE_SCORE_PERCENT": "40",
    "VALUE_SCORE_TOTAL": "4.0",
    "VALUE_SCORE_TIER": "P3 · 谨慎跟进",
    "VALUE_SCORE_TIER_BADGE_CLASS": "badge-mid",
    "VALUE_SCORE_ONE_LINER": "需求与产品直接匹配，但买方企业身份、规模、付款能力和决策权均不可验证；先补齐 KYC 与技术参数，再给正式报价。",
    "VALUE_SCORE_TABLE_ROWS": score_rows,
    "FINAL_VERDICT": "可跟进但不得直接授信或承诺账期。首要目标不是压价成交，而是用技术问答确认真实场景，并取得公司/农场名称、地址、电话和付款主体。若身份与付款路径一致，可进入两档报价；若拒绝提供基本身份或要求第三方付款，应暂停。",
    "SECTION_1_TABLE_ROWS": section_1,
    "SECTION_1_JUDGMENT": "询盘用途真实且与产品页一致，但买方主体目前只能识别到个人姓名和 Gmail。公开制裁名单未发现匹配不等于身份已验证。当前真实性/企业实力按 E 档，必须先补齐法定主体和地址。",
    "SEC2_CARD1_VALUE": "数据暂缺", "SEC2_CARD1_SRC": "公司/农场主体未提供",
    "SEC2_CARD2_VALUE": "数据暂缺", "SEC2_CARD2_SRC": "无公开财务或可唯一归属实体",
    "SEC2_CARD3_VALUE": "数据暂缺", "SEC2_CARD3_SRC": "无历史采购、预算或产能信息",
    "SEC2_CARD4_VALUE": "数据暂缺", "SEC2_CARD4_SRC": "无买方进口主体；国家层面主要来源不等于该买方来源",
    "SECTION_2_PURCHASE_TABLE": section_2_purchase,
    "SECTION_2_JUDGMENT": "只能确认其希望购买一台用于家禽和马匹的颗粒机，无法证明是自用农场、经销或商业饲料生产。先按单台小型设备线索处理，不做年采购量和营收推断。",
    "SECTION_3_DECISION_CARDS": section_3_cards,
    "SECTION_3_INFLUENCE_TABLE": section_3_influence,
    "SECTION_3_SOURCES": "用户原始询盘；Google 精确邮箱/姓名检索；R2 信息缺失规则。相似姓名结果未用于身份归属。",
    "SECTION_4_RISK_TABLE": section_4_risk,
    "SECTION_4_PAYMENT_TABLE": section_4_payment,
    "SECTION_4_JUDGMENT": "付款风险按 E 档：并非加拿大国家风险高，而是买方实体、财务和信用证据全部不足。首单不做 OA；付款人、合同主体和收货人需一致，任何第三方付款或改账户必须暂停复核。",
    "SEC5_CARD1_VALUE": "CAD 11.2B", "SEC5_CARD1_SRC": "加拿大动物食品制造业 2023 制造收入；ISED/Statistics Canada",
    "SEC5_CARD2_VALUE": "-2.3%", "SEC5_CARD2_SRC": "2023 同比；ISED/Statistics Canada",
    "SEC5_CARD3_VALUE": "约 0.75%", "SEC5_CARD3_SRC": "2024 HS843610：中国 USD0.285M / 加拿大总进口 USD37.892M；WITS/UN Comtrade",
    "SEC5_CARD4_VALUE": "CAD 小幅走弱", "SEC5_CARD4_SRC": "2026-07-22 至 07-28：1 USD=1.4088→1.4102 CAD；Bank of Canada",
    "SECTION_5_MATCH_TABLE": section_5_match,
    "SECTION_5_POLICY_TABLE": section_5_policy,
    "SECTION_6_COMPETITOR_TABLE": section_6_competitors,
    "SECTION_6_ADVANTAGE_SUMMARY": "当前最可行差异化不是宣称绝对低价，而是把禽料/马料两类工况拆开、用 90–1000 kg/h 梯度精确选型，并在报价前透明说明加拿大电制、认证、安装与清关责任。竞品证据：https://www.gemcopelletmills.com/small-feed-pellets-line.html；https://www.yzmch.com/particle-machine/pellet-machine/small-feed-pellet-machine.html；https://canaprograin.com/feed-processing/。",
    **section_7,
    "SECTION_7_ACTIVITY_BADGE": "badge-extreme",
    "SECTION_7_ACTIVITY_LEVEL": "极低",
    "SECTION_7_ACTIVITY_JUDGMENT": "该档位描述的是当前可核验的买方线上足迹，不是对其真实经营活跃度的断言。由于未提供公司/品牌/域名，8 项工具均缺少唯一查询对象。",
    "SECTION_8_OPPORTUNITY_TABLE": section_8,
    "SECTION_8_ICEBREAKERS": icebreakers,
    "SECTION_8_APPROACH_STRATEGY": "先用“禽料与马料参数不同 + 加拿大电制/认证”展示专业度，再换取身份与技术信息。拿到主体、地址、产能、原料和电制后，给两档方案；否则只提供范围，不发正式 PI。产品依据：https://www.feedpelletplants.com/small-feed-pellet-machine.html；认证依据：https://www.canada.ca/en/health-canada/topics/consumer-product-safety-education/online-shopping/electrical-products.html。",
    "SECTION_9_ACTION_TABLE": section_9,
    "FULL_SOURCE_LIST": "\n".join(f"<li><strong>{name}：</strong>{url}</li>" for name, url in sources),
}


html = TEMPLATE.read_text(encoding="utf-8")
for key, value in values.items():
    html = html.replace("{{" + key + "}}", value)

residual = [part.split("}}", 1)[0] for part in html.split("{{")[1:]]
if residual:
    raise RuntimeError(f"Unreplaced placeholders: {residual}")

REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(html, encoding="utf-8")
print(REPORT)
