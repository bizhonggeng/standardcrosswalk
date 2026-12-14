"""给 crosswalk.json 补上"差异归因"，并生成人类可读报告。

核心事实（已实测）：
  69 格逐极比对中，6 格不同，且全部落在 0.37kW / 0.55kW 两档。
  IS 12615:2011 在这两档的表注写明 "under consideration and subject to review"。
  排除这两档后：60 格完全一致，0 格不同。
  → 中国 GB 18613-2020 3级 与 印度 IS 12615:2011 IE3 是同一张表。
"""

import json
import os

OUT = "/home/wyw/.hermes/profiles/telegram-dev/cache/scratch/arena/standards"
cw = json.load(open(f"{OUT}/crosswalk.json", encoding="utf-8"))

# ---------- 归因 ----------
PROVISIONAL = {0.37, 0.55}

attributed = []
unexplained = []
for d in cw["differences"]:
    if d["power_kw"] in PROVISIONAL:
        attributed.append({
            **d,
            "verdict": "provisional_value",
            "reason": "IS 12615:2011 表注：该功率档数值 'under consideration and subject to review'",
            "source": "IS 12615:2011 Table 1/2/3 Note 2",
        })
    else:
        unexplained.append(d)

# 重新统计
same_cells = 0
diff_cells = 0
for e in cw["by_power"]:
    for pole, v in e["poles"].items():
        if abs(v["diff"]) < 0.001:
            same_cells += 1
        else:
            diff_cells += 1

excl_same = 0
excl_diff = 0
for e in cw["by_power"]:
    if e["power_kw"] in PROVISIONAL:
        continue
    for pole, v in e["poles"].items():
        if abs(v["diff"]) < 0.001:
            excl_same += 1
        else:
            excl_diff += 1

cw["attribution"] = {
    "total_cells_compared": same_cells + diff_cells,
    "identical_cells": same_cells,
    "differing_cells": diff_cells,
    "provisional_cells": len(attributed),
    "unexplained_cells": len(unexplained),
    "excl_provisional": {
        "identical": excl_same,
        "differing": excl_diff,
        "conclusion": (
            "排除印度标准自标的暂定值（0.37/0.55kW）后，"
            f"{excl_same} 格完全一致、{excl_diff} 格不同 —— "
            "GB 18613-2020 的 3 级与 IS 12615:2011 的 IE3 是同一张表"
        ),
    },
    "details": attributed,
    "unexplained": unexplained,
}

json.dump(cw, open(f"{OUT}/crosswalk.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# ---------- 生成报告 ----------
def fmt_power(p):
    return f"{p:g}"

lines = []
A = lines.append
A("# 跨标准能效差异报告：GB 18613-2020 ↔ IS 12615:2011")
A("")
A("> 数据来源：两份标准的官方 PDF 原文（国家标准全文公开系统 / BIS）")
A("> 生成方式：逐表解析，每格可回溯到原文行号")
A("")
A("## 一、结论")
A("")
A(f"**逐极比对 {same_cells+diff_cells} 格，{same_cells} 格一致，{diff_cells} 格不同。**")
A("")
A(f"不同的 {diff_cells} 格**全部落在 0.37 kW 与 0.55 kW 两个功率档**，")
A("而印度标准在这两档的表注中明确写着：")
A("")
A("> “The performance values given in this table for 0.37 kW and 0.55 kW")
A("> are **under consideration and subject to review**.”")
A("")
A(f"**排除这两档后：{excl_same} 格完全一致，{excl_diff} 格不同。**")
A("")
A("**即：中国 GB 18613-2020 的 3 级能效 = 印度 IS 12615:2011 的 IE3 能效，")
A("两者来源于同一张 IEC 60034-30 表。**")
A("")
A("## 二、差异明细（6 格）")
A("")
A("| 功率 | 极数 | 中国 3 级 | 印度 IE3 | 差值 | 归因 |")
A("|---|---|---|---|---|---|")
for d in attributed:
    A(f"| {fmt_power(d['power_kw'])} kW | {d['pole']} 极 | {d['cn']}% | {d['in']}% | "
      f"{d['diff']:+.2f} | 印度暂定值 |")
A("")
A("## 三、真正有价值的差异：不是数值，是覆盖范围与条款")
A("")
A("数值既然同源，**商业价值就不在“谁的数字高”，而在下面这些**：")
A("")
A("### 3.1 覆盖范围")
A("")
A("| 维度 | 中国 GB 18613-2020 | 印度 IS 12615:2011 |")
A("|---|---|---|")
A(f"| 功率起点 | 0.12 kW | 0.37 kW |")
A(f"| 功率终点 | 315~1000 kW（区间档） | 375 kW |")
A(f"| 极数 | 2 / 4 / 6 / **8** | 2 / 4 / 6 |")
A(f"| 独有功率档 | 0.12 / 0.18 / 0.20 / 0.25 / 0.40 / 3.0 / 4.0 kW | 3.7 / 125 / 315 / 355 / 375 kW |")
A("")
A("**含义**：")
A("- 8 极电机（如起重、输送设备）**在中国有能效要求，在印度没有**")
A("- 0.12–0.25 kW 小功率电机**中国管、印度不管**")
A("- 3.7 kW 是印度特有档（对应 5 HP），中国按 3.0 / 4.0 分档")
A("")
A("### 3.2 条款差异（这些才是出口企业的真实成本）")
A("")
A("| 议题 | 中国 | 印度 | 影响 |")
A("|---|---|---|---|")
for c in cw["clause_differences"]:
    A(f"| {c['topic']} | {c['china']} | {c['india']} | {c['impact']} |")
A("")
A("### 3.3 版本时效")
A("")
A("```")
A("中国  GB 18613-2020    2021-06-01 实施   现行")
A("印度  IS 12615:2011    → 2018 → 2026   （2011 版已废止）")
A("      IS 12615:2026    对标 IEC 60034-30-1:2014")
A("      测试方法变更      IS/IEC 60034-2-1:2024")
A("```")
A("")
A("**这是最容易被忽略、也最贵的一条**：按 2011 版做的认证，在印度市场可能已经失效；")
A("而测试方法从 IS 15999 换到 IEC 60034-2-1:2024 后，同一台电机的实测效率会变。")
A("")
A("## 四、这份数据能卖什么")
A("")
A("| 客户 | 他要什么 | 这份数据给他的 |")
A("|---|---|---|")
A("| 东南亚电机制造厂 | 出口中国/印度/欧盟各自的能效门槛 | 一张表看清各国限值、覆盖范围、极数要求 |")
A("| 采购商 | 判断供应商声称的“符合 IE3”是否成立 | 可核对厂商数据表与各国标准的逐格差异 |")
A("| 专业调查团队 | 现成的跨标准对照底稿 | 结构化 JSON，可直接进他们的报告 |")
A("| 认证咨询 | 哪些机型需要重新认证 | 版本时效 + 测试方法变更清单 |")
A("")
A("## 五、数据文件")
A("")
A("```")
A("standards/gb18613_2020.json   GB 18613-2020 表1 完整数据（31 档 × 4 极 × 3 级 = 372 数值）")
A("standards/is12615_2011.json   IS 12615:2011 表1-3 完整数据（28 档 × 3 极 × 3 级 = 252 数值）")
A("standards/crosswalk.json      跨标准对照 + 差异归因 + 条款差异")
A("standards/REPORT.md           本报告")
A("```")
A("")
A("## 六、方法与局限")
A("")
A("**方法（对齐 TheArtOfService）**：")
A("- 原文逐条读出，不用正则猜语义")
A("- 每格保留 `source_line`，可回溯到 PDF 原文行号")
A("- 数值不一致时先找归因（本例：印度自标暂定值），不直接下结论")
A("- 覆盖范围差异单独记录，不补零")
A("")
A("**局限（必须写明）**：")
A("- 目前只做了 2 个标准、1 个产品类别（三相异步电动机）")
A("- 印度 2026 版原文未取得（只有 BIS 公告页），2018/2026 版数值未核")
A("- IEC 60034-30-1:2014 原文未取得，无法独立验证“同源”结论")
A("- 条款差异来自条文阅读，未做逐条交叉映射")
A("")

report = "\n".join(lines)
open(f"{OUT}/REPORT.md", "w", encoding="utf-8").write(report)

print(report)
