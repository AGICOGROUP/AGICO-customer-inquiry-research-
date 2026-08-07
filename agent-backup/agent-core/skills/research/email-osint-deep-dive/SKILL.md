---
name: "[Harvest-SubAgent] 邮件前缀深度情报挖掘"
description: 针对仅有邮箱和姓名的有限线索客户，通过拆解邮箱前缀（人名+地区代码）、LinkedIn定向搜索及海关数据交叉验证，快速锁定真实身份与公司背景。适用于Gmail等免费邮箱但询盘参数具体的B2B场景。
created_by: sub_agent
main_agent_spawn_note: This skill SKILL.md can be injected into a new sub-agent by passing it in sessions_spawn.required_skills.
sub_agent_type: general
---
## Workflow
1. **邮箱前缀语义拆解**：将 `{email_prefix}` 按常见模式拆分，重点识别 {name_candidate}（如 rabib/ali）与 {region_code}（如 dxb=迪拜, ae=阿联酋）。若含数字或特殊字符，尝试去除后再次匹配人名库。
2. **组合关键词搜索**：执行 `web_search` 查询 "{name_candidate} {region_code} {industry_keyword}" 及精确匹配 "{email_address}"。优先关注 LinkedIn、Facebook 及企业目录结果。若直接搜索无果，尝试变体组合（如 "First Last" vs "Last First"）。
3. **社交媒体身份锚定**：在 LinkedIn/Facebook 搜索结果中，寻找与 {industry_keyword}（如 charcoal, pyrolysis）匹配的职位或个人主页。记录其当前任职公司 {company_name} 及职位 {job_title}。
4. **企业实体与贸易数据验证**：使用 `web_search` 查询 "{company_name} {country} trade data" 或访问海关数据平台（如 Trademo, ImportGenius）。核实该公司是否有 {product_related_hs_code}（如 HS 4402 木炭）的进出口记录，以验证业务真实性。
5. **多渠道痕迹交叉**：搜索 "{company_name} contact" 获取电话/地址，并与邮箱前缀中的地区线索比对。检查 Facebook/Instagram 是否有商业活动痕迹，确认其为活跃贸易商而非空壳。
6. **风险与价值评估**：综合贸易规模（如进口额 <$500K 为中小贸易商）、决策角色（Owner/Director 为高价值）及需求明确度，输出背调结论。

## Suggestions
- 邮箱后缀若为 gmail/yahoo，前缀中的地区缩写（如 dxb, ksa, uk）是定位国家的关键线索，务必优先解读。
- 在 LinkedIn 搜索时，若人名常见，必须加上行业关键词（如 "coal", "activated carbon"）过滤，避免无关结果。
- 海关数据中若发现单一品类（如 100% 木炭）的持续进口记录，可高度确信其询盘动机为产业链升级（从贸易转向生产）。

## Fallback / Edge Cases
- 若 LinkedIn 无结果，尝试 Facebook 搜索 "{name} {city}"，许多中东/东南亚中小贸易商更活跃于 Facebook。
- 若海关数据不可用，使用 `web_search` 查询 "{company_name} + scam" 或 "{company_name} + review" 进行负面信息排查。
- 若邮箱前缀无明显地区代码，扩大搜索范围至 {country} 全境，并结合询盘来源 IP 或网站访问路径辅助判断。

## Pitfalls
- 步骤 1：切勿将随机字符串误读为地区代码，需结合常见缩写表（如 DXB, LHR, JFK）验证。
- 步骤 4：海关数据可能存在滞后或名称拼写差异（如 LLC vs L.L.C.），需尝试多种公司名称变体搜索。
- 步骤 6：避免仅因使用免费邮箱就判定为低质量客户，若贸易数据真实且询盘参数具体，仍属高价值线索。
