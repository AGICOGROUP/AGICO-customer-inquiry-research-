from pathlib import Path

ROOT = Path(r"D:\AGICO-Customer-Inquiry-Research")
TEMPLATE = Path(r"C:\Users\Administrator\.codex\skills\agico-customer-inquiry-research\assets\report_template.html")
OUT = ROOT / "Adrian_Page_背调报告_v3_20260811.html"

def rows(items):
    return "\n".join("<tr>" + "".join(f"<td>{c}</td>" for c in item) + "</tr>" for item in items)

sources = {
    "csl": "https://data.trade.gov/downloadable_consolidated_screening_list/v1/consolidated.json",
    "ofac": "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.XML",
    "un": "https://scsanctions.un.org/resources/xml/en/consolidated.xml",
    "unpage": "https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list",
    "worksafe": "https://www.worksafe.govt.nz/topic-and-industry/electricity/appliances-and-fittings/product-information/",
    "bio": "https://www.bioenergy.org.nz/biomass-sources-availability",
    "suppliers": "https://www.bioenergy.org.nz/find-accredited-suppliers",
    "tariff": "https://www.customs.govt.nz/business/tariffs",
    "product": "https://www.gemco-energy.com/Charcoal-Pellet-Machine-Exporting-Around-the-World.html",
    "linkedin": "https://www.linkedin.com/pub/dir/Adrian/Page",
}

m = {
"COMPANY_NAME":"Adrian Page（个人买家）", "INVESTIGATION_DATE":"2026-08-11",
"CONTACT_NAME":"Adrian Page", "CONTACT_TITLE":"职位未确认", "CONTACT_EMAIL":"adrianshomes9@gmail.com",
"COUNTRY":"新西兰 (New Zealand)", "COMPANY_WEBSITE":"无官方网站",
"OPPORTUNITY_SOURCE":"OKKI CRM-接收分发邮件标签（mail_id=105682039443476）",
"RISK_STATUS_TEXT":"P3 · 谨慎跟进｜身份待核验",
"DATA_COMPLETENESS_STATEMENT":"本报告仅确认询盘表单中的姓名、Gmail 邮箱、国家及产品留言。买家未提供公司名、电话、地址、官网、数量、预算或交期。公开检索出现多名同名人士；LinkedIn 的 Complete Holdings 及法院中的 Adrian Neil Page 均缺少与询盘邮箱的直接连接，故不得归属于本客户。CSL、OFAC SDN 与 UN 官方名单数据集按姓名精确检索未发现匹配；这不等同于“合规通过”，成交前仍需 KYC。",
"SUMMARY_BUYER_TYPE":"个人买家｜企业主体数据暂缺", "SUMMARY_CORE_DEMAND":"小型电动木炭颗粒压机询价",
"SUMMARY_PURCHASE_PARAMS":"240V；产能、模孔与数量待补", "SUMMARY_IDENTITY_STATUS":"姓名与Gmail已知，主体待核验",
"SUMMARY_PAYMENT_ADVICE":"首单100%预付，不提供账期", "SUMMARY_NEXT_ACTION":"先补六项参数与KYC再正式报价",
"VALUE_SCORE_BORDER_COLOR":"#f59e0b", "VALUE_SCORE_GAUGE_COLOR":"#f59e0b", "VALUE_SCORE_TEXT_COLOR":"#92400e",
"VALUE_SCORE_PERCENT":"52", "VALUE_SCORE_TOTAL":"5.2", "VALUE_SCORE_TIER_BADGE_CLASS":"badge-mid", "VALUE_SCORE_TIER":"P3 · 谨慎跟进",
"VALUE_SCORE_ONE_LINER":"需求品类与电压明确，但主体、采购规模与付款能力均未核验；适合低成本回复并以 KYC、参数补全和全额预付控制风险。",
"VALUE_SCORE_TABLE_ROWS":"""
<tr><td>真实性 / 商业实力</td><td>2.5</td><td>D</td><td>仅姓名与 Gmail，无公司、官网及工商主体</td><td class="dim-score">1.00</td><td>一 + 二</td></tr>
<tr><td>采购意向与紧迫度</td><td>2.0</td><td>C</td><td>明确产品与240V，但无数量、预算、用途和交期</td><td class="dim-score">1.20</td><td>二 + 五</td></tr>
<tr><td>综合风险等级</td><td>1.5</td><td>C</td><td>新西兰交易环境较稳定，但客户身份数据不足，取默认C</td><td class="dim-score">0.90</td><td>一 + 四</td></tr>
<tr><td>付款风险等级</td><td>1.5</td><td>D</td><td>无企业与财务证据，仅免费邮箱</td><td class="dim-score">0.60</td><td>四</td></tr>
<tr><td>决策权集中度</td><td>1.5</td><td>C</td><td>五步法触发个人邮箱降档封顶C</td><td class="dim-score">0.90</td><td>三</td></tr>
<tr><td>机会点匹配度</td><td>1.0</td><td>C</td><td>产品完全匹配且有明确需求，但尚无可验证竞争优势</td><td class="dim-score">0.60</td><td>六 + 八</td></tr>""",
"FINAL_VERDICT":"谨慎跟进。先用一封简短英文邮件确认原料、目标产能、颗粒直径、用途、每日工时和收货邮编，同时要求公司/个人经营主体信息。参数与 KYC 未补齐前不承诺最终到岸价；首单采用 T/T 100% 预付，不提供开放账期。评分最接近 CASE-4（5.50），偏差 -0.30。",
}

m["SECTION_1_TABLE_ROWS"] = '<tr class="compliance-row-pass"><td>1. 合规与制裁筛查（一票否决项）</td><td>'+sources["csl"]+'；'+sources["ofac"]+'；'+sources["un"]+'</td><td><strong>公开官方名单直查未发现匹配</strong>：2026-08-11 下载的 CSL JSON、OFAC SDN XML 与 UN Consolidated XML 对 “Adrian Page / Adrian Neil Page” 精确检索为 0。仅表示公开名单未发现匹配，不代表合规通过。</td></tr>' + rows([
["2. 公司法律全称","询盘正文；NZ Companies Register 公开检索","<strong>数据暂缺</strong>。询盘未提供企业名称，无法锁定法律主体。"],
["3. 成立年份与经营年限","NZ Companies Register；公开网页检索","<strong>数据暂缺</strong>。无可与该 Gmail 建立直接联系的登记主体。"],
["4. 注册地址与办公地址","询盘正文；公开注册信息检索","<strong>数据暂缺</strong>。仅确认国家为新西兰。"],
["5. 官方网站与 WHOIS","询盘正文；ICANN Lookup","<strong>数据暂缺</strong>。From URL 为我方 GEMCO 来源页面，不是客户网站。"],
["6. 公司邮箱与联系电话","询盘表单 Email 字段","仅有个人 Gmail：adrianshomes9@gmail.com；电话数据暂缺。"],
["7. LinkedIn 公司页",sources["linkedin"],"检索到多个同名页面及一条 New Zealand / Complete Holdings 线索，但无邮箱、电话或公司信息可与询盘交叉验证，故不归属于客户。"],
["8. Facebook / Instagram 主页","Facebook、Instagram 站内与公开搜索","<strong>数据暂缺</strong>。同名结果无法排歧。"],
["9. 行业协会/商会会员",sources["suppliers"],"<strong>数据暂缺</strong>。新西兰认证木燃料供应商名单中无法以当前信息锁定客户。"],
["10. 公开负面舆情","Google/Bing 姓名+邮箱精确检索；Courts of New Zealand","公开存在 Adrian Neil Page 同名案件，但没有证据连接至询盘邮箱；按同名排歧规则不作为本客户负面记录。"],])
m["SECTION_1_JUDGMENT"]="身份透明度低。可确认事实仅限姓名、Gmail、国家和询盘需求。所有同名公司、社媒与法院记录均缺少与邮箱的直接连接，不应张冠李戴。建议在报价前索取经营主体名称、收货地址及电话，并做二次 KYC。"

for i in range(1,5): m[f"SEC2_CARD{i}_VALUE"]="数据暂缺"
m.update({"SEC2_CARD1_SRC":"LinkedIn / NZ Companies Register：主体未锁定","SEC2_CARD2_SRC":"Owler / 公开财务资料：主体未锁定","SEC2_CARD3_SRC":"Panjiva / ImportGenius 免费公开层：主体未锁定","SEC2_CARD4_SRC":"OEC / 海关记录：无客户主体可匹配"})
m["SECTION_2_PURCHASE_TABLE"]=rows([
["小型电动木炭颗粒压机","数据暂缺","询盘正文：small electric 240 volt charcoal pellet press","低"],
["木炭/生物质颗粒","数据暂缺","询盘仅说明 charcoal pellet，原料与成品规格待确认","低"],
["配套粉碎、混合或冷却设备","数据暂缺","询盘未提及；需根据原料状态确认","低"],])
m["SECTION_2_JUDGMENT"]="买家实力与采购规模数据暂缺。询盘比普通“发目录”更具体，但尚不足以估算设备型号、运输成本或成交概率。"

m["SECTION_3_DECISION_CARDS"]='<div class="decision-card"><div class="role">直接联系人</div><div class="name">Adrian Page</div><div class="title">职位未确认</div><div class="background">询盘表单唯一联系人；无企业域名、电话或可验证职位。影响力暂评中等，仅作为采购发起人处理。</div></div><div class="decision-card"><div class="role">CEO / Owner</div><div class="name">数据暂缺</div><div class="title">数据暂缺</div><div class="background">未提供企业主体，不能将同名 LinkedIn 页面中的 Owner 身份归给本客户。</div></div>'
m["SECTION_3_INFLUENCE_TABLE"]=rows([
["Adrian Page","中","设备价格、240V兼容、交付成本","先确认用途与参数，再给分级报价"],
["企业所有人/付款人（数据暂缺）","高","预算、付款方式、进口责任","要求付款主体与收货主体一致或提供授权"],
["技术使用人（数据暂缺）","中","原料、产能、颗粒规格与连续运行","发送六项技术参数表确认"],])
m["SECTION_3_SOURCES"]="询盘正文；LinkedIn 姓名目录（同名结果未归属）。五步法：[Step 1] 职位来源仅询盘表单，职位数据暂缺；[Step 2] 决策链层级无法量化；[Step 3] 个人 Gmail 触发降档封顶 C；[Step 4] 无 owner@/ceo@ 企业域名，不升档；[Step 5] 证据链仅姓名+邮箱+询盘，最终 C 档。"

m["SECTION_4_RISK_TABLE"]=rows([
["主体真实性","无公司名、注册号、地址或电话","高","询盘正文；NZ Companies Register"],
["邮箱可信度","Gmail 免费邮箱，无法验证企业归属","高","询盘 Email 字段"],
["国家与转账环境","新西兰；国家层面不是本案主要风险源","低","询盘国家字段；公开银行信息"],
["设备合规","客户写240V，但新西兰官方名义供电为230V/50Hz，需确认铭牌与合规","中",sources["worksafe"]],
["同名负面记录","存在同名法院记录但无法确认是询盘人，不作为定性证据","中","Courts of New Zealand；同名排歧"],
])
m["SECTION_4_PAYMENT_TABLE"]=rows([
["首选","T/T 100% 预付","小额首单；到账后排产","主体未核验，避免信用敞口"],
["备选","30%订金 + 70%发货前付清","仅在KYC、视频验厂/身份验证完成后","仍不提供提单后付款"],
["禁用","OA账期 / D/P / 货到付款","当前阶段不接受","无企业信用与采购记录"],])
m["SECTION_4_JUDGMENT"]="风险主要来自身份与付款能力数据缺失，而非已确认的违法或制裁事实。首单必须控制信用敞口；付款人、收货人与 KYC 主体不一致时暂停交易。"

for i in range(1,5): m[f"SEC5_CARD{i}_VALUE"]="数据暂缺"
m.update({"SEC5_CARD1_SRC":"Bioenergy Association：行业机会存在但非客户规模", "SEC5_CARD2_SRC":"公开行业资料无法映射到客户", "SEC5_CARD3_SRC":"OEC/Comtrade：缺准确HS编码", "SEC5_CARD4_SRC":"汇率会随报价日变化，正式报价时锁定"})
m["SECTION_5_MATCH_TABLE"]=rows([
["小型电动颗粒压机","询盘明确要求 small electric 240 volt","高","直接需求信号"],
["木炭原料预处理","原料粒径、含水率和粘结剂数据暂缺","中","需确认是否需要粉碎/混合"],
["230V/50Hz电气配置","新西兰官方名义供电230V/50Hz；客户写240V","高","报价前确认电机铭牌、电流及插头/接线方式"],])
m["SECTION_5_POLICY_TABLE"]=rows([
["电气安全与标识","设备应按新西兰名义230V/50Hz验证并提供英文标识",sources["worksafe"]],
["进口税则","所有货物须按NZ Tariff归类；多数商品可能免关税但GST仍可能应付",sources["tariff"]],
["生物质需求基础","新西兰木加工、农业及城市有机残余可作为生物质来源",sources["bio"]],])

m["SECTION_6_COMPETITOR_TABLE"]=rows([
["GEMCO / AGICO","中国","小型颗粒机与木炭颗粒方案","正式询价后提供","待确认","来源页面与产品高度匹配","需提供NZ电气合规与到岸成本","用参数表+视频+备件包降低不确定性"],
["新西兰本地设备经销商","新西兰","生物质/农业小型设备","数据暂缺","本地交付","售后与合规便利","可选机型可能较少","突出工厂直供与定制配置"],
["其他中国平台供应商","中国","小型颗粒压机","数据暂缺","数据暂缺","价格竞争强","质量、售后与电气适配差异大","提供出厂测试视频和英文手册"],])
m["SECTION_6_ADVANTAGE_SUMMARY"]="询盘来源页即我方 GEMCO 木炭颗粒机页面，品类匹配明确。当前尚无竞品报价，不能声称价格或交期优势；可验证优势应通过230V/50Hz配置确认、原料试料视频、易损件清单和售后响应承诺建立。"

for i in range(1,9): m[f"SEC7_CARD{i}_VALUE"]="数据暂缺"
m.update({
"SEC7_CARD1_SRC":"无客户官网，SimilarWeb不适用","SEC7_CARD2_SRC":"无客户官网，SimilarWeb不适用",
"SEC7_CARD3_SRC":"Google Trends：姓名无法排歧","SEC7_CARD4_SRC":"Meta Ad Library：无可锁定企业主体",
"SEC7_CARD5_SRC":"LinkedIn 姓名目录有同名结果，无法绑定邮箱","SEC7_CARD6_SRC":"Facebook/Instagram 同名结果无法排歧",
"SEC7_CARD7_SRC":"YouTube 姓名+产品检索无法锁定客户","SEC7_CARD8_SRC":"无客户域名，Wayback不适用",
"SECTION_7_ACTIVITY_BADGE":"badge-high","SECTION_7_ACTIVITY_LEVEL":"极低","SECTION_7_ACTIVITY_JUDGMENT":"可归属到该询盘人的商业数字足迹数据暂缺。这里的“极低”是证据可见度评级，不代表客户实际经营活动为零。"})

m["SECTION_8_OPPORTUNITY_TABLE"]=rows([
["小型电动木炭颗粒压机","高","中","P1","先确认六项参数，再推荐最小可用型号"],
["230V/50Hz新西兰配置","高","高","P1","书面确认电机、频率、接线和英文标识"],
["粉碎/混合/冷却配套","中","低","P3","仅在原料状态表明需要时追加"],])
m["SECTION_8_ICEBREAKERS"]='<li><strong>电压确认：</strong>您提到240V；新西兰官方名义供电为230V/50Hz，请确认现场单相/三相及可用电流。</li><li><strong>原料试机：</strong>木炭粉的粒径、含水率与粘结剂会影响成型，请提供原料照片或样品参数。</li><li><strong>用途与产能：</strong>请说明颗粒用于烧烤、供热还是其他用途，以及每小时目标产量。</li>'
m["SECTION_8_APPROACH_STRATEGY"]="首封邮件不做复杂推销，只确认原料、产能、颗粒直径、用途、每日工时、邮编及电源。收到回复后给出1—2个型号的FOB与可选运费，并同步收集KYC。依据："+sources["product"]+"；"+sources["worksafe"]

m["SECTION_9_ACTION_TABLE"]=rows([
["7 天内","发送英文参数确认邮件并要求公司/经营主体、电话、收货邮编","业务员","获得六项参数与KYC","48小时内发送；第3/7天各提醒一次"],
["7 天内","基于参数推荐1—2个型号，提供功率、产能、模具、尺寸和视频","技术+业务","形成可比报价","参数完整后24小时内"],
["7 天内","确认230V/50Hz、相数、电流、插头/硬接线和英文铭牌","技术","电气配置书面确认","报价前完成"],
["30 天内","提供FOB报价与运费估算，明确有效期和不含项目","业务员","客户确认预算区间","KYC通过后"],
["30 天内","视频通话核验使用场景与付款主体","业务员+主管","身份与用途一致","付款前完成"],
["30 天内","锁定100%预付或经批准的30/70付款条件","主管","无信用敞口","合同签署前"],
["90 天内","完成出厂测试、视频验收、备件清单和英文文件","工厂+业务","可发货","尾款到账后"],
["90 天内","交付后7/30天回访产量、成型率和易损件","售后","形成复购线索","设备签收后"],
["90 天内","若持续拒绝KYC、索要账期或付款主体异常，终止推进","业务员+主管","风险关闭","任一红旗触发"],])

m["FULL_SOURCE_LIST"]="\n".join(f'<li>{name}：<a href="{url}">{url}</a></li>' for name,url in [
("美国贸易部 CSL 官方 JSON",sources["csl"]),("OFAC SDN 官方 XML",sources["ofac"]),("UN Consolidated 官方 XML",sources["un"]),("UN 名单说明页",sources["unpage"]),("New Zealand WorkSafe 电气信息",sources["worksafe"]),("Bioenergy Association 生物质来源",sources["bio"]),("Bioenergy Association 认证供应商",sources["suppliers"]),("New Zealand Customs Tariff",sources["tariff"]),("询盘来源产品页（我方网站，非客户官网）",sources["product"]),("LinkedIn 姓名目录（同名线索未归属）",sources["linkedin"]),])

html=TEMPLATE.read_text(encoding="utf-8")
for k,v in m.items(): html=html.replace("{{"+k+"}}",v)
left=[x for x in html.split("{{")[1:] if "}}" in x]
if left: raise SystemExit("Unfilled placeholders: "+", ".join(x.split("}}")[0] for x in left))
OUT.write_text(html,encoding="utf-8")
print(OUT)
