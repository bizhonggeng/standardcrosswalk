"""MVP 第一份可交付物：GB 18613-2020 vs IS 12615:2011 跨标准差异对照。

产出：
  1. standards/gb18613_2020.json   —— 中国标准结构化（表1，1/2/3级 × 2/4/6/8极）
  2. standards/is12615_2011.json   —— 印度标准结构化（表1/2/3，IE1/IE2/IE3 × 2/4/6极）
  3. standards/crosswalk.json      —— 逐功率档差异
  4. 控制台输出差异摘要

方法说明（对应 TheArtOfService 的做法）：
  · 原文逐条读出，不靠正则猜语义
  · 每格保留 source 位置（行号），可回溯
  · 覆盖范围差异单独记录（不是补零，是"该标准不管这一档"）
"""

import json
import re
import os
from collections import OrderedDict

OUT = "/home/wyw/.hermes/profiles/telegram-dev/cache/scratch/arena/standards"
os.makedirs(OUT, exist_ok=True)

# ============================================================
# 工具：全角 → 半角
# ============================================================
FW = str.maketrans(
    "０１２３４５６７８９．～％（）",
    "0123456789.~%()"
)

def norm(s: str) -> str:
    return s.translate(FW)

# ============================================================
# 1. 解析 GB 18613-2020 表 1
# ============================================================
gb_raw = open("/tmp/gb18613.txt", encoding="utf-8").read().splitlines()

# 表1 起始行（1-indexed 100）到表2 之前
start = next(i for i, l in enumerate(gb_raw) if "表 １ 三相异步电动机各能效等级" in l)
end = next(i for i, l in enumerate(gb_raw) if i > start and "表 ２ 电容起动异步电动机能效等级" in l)
gb_block = gb_raw[start:end]

print("=" * 78)
print("1. 解析 GB 18613-2020 表1")
print("=" * 78)
print(f"   表1 位于第 {start+1}–{end} 行（共 {len(gb_block)} 行）")

gb = OrderedDict()     # power -> {grade: {pole: value}}
gb_rows_meta = []

for lineno, line in enumerate(gb_block, start=start + 1):
    s = norm(line).strip()
    if not s:
        continue
    # 行形态：功率 然后 12 个数字（可能带空格分隔）
    # 功率可能是 0.12 / 3 / 4 / 315~1000
    m = re.match(r"^([0-9.~]+)\s+(.*)$", s)
    if not m:
        continue
    pwr_s, rest = m.group(1), m.group(2)
    nums = re.findall(r"\d+\.\d+", rest)
    if len(nums) != 12:
        # 315~1000 那行也是 12 个
        if len(nums) < 12:
            continue
        nums = nums[:12]

    vals = [float(x) for x in nums]
    if "~" in pwr_s:
        power = pwr_s            # 保留区间形态
    else:
        power = float(pwr_s)

    gb[power] = {
        "1级": {"2极": vals[0], "4极": vals[1], "6极": vals[2], "8极": vals[3]},
        "2级": {"2极": vals[4], "4极": vals[5], "6极": vals[6], "8极": vals[7]},
        "3级": {"2极": vals[8], "4极": vals[9], "6极": vals[10], "8极": vals[11]},
    }
    gb_rows_meta.append({"power": power, "source_line": lineno})

print(f"   解析到 {len(gb)} 个功率档")
print(f"   功率档: {list(gb.keys())[:8]} … {list(gb.keys())[-3:]}")

# ============================================================
# 2. 解析 IS 12615:2011 表 1/2/3
# ============================================================
is_raw = open("/tmp/is12615.txt", encoding="utf-8").read().splitlines()

print()
print("=" * 78)
print("2. 解析 IS 12615:2011 表1/2/3")
print("=" * 78)

# 表头位置
tbl_marks = []
for i, l in enumerate(is_raw):
    if re.search(r"Table [123] Values of Performance Characteristics", l):
        tbl_marks.append((i, l.strip()[:60]))
for i, t in tbl_marks:
    print(f"   第 {i+1} 行: {t}")

POLE_OF_TABLE = {0: 2, 1: 4, 2: 6}   # 表1=2极 表2=4极 表3=6极

is_data = {}   # power -> {pole: {IE1,IE2,IE3}}

for ti, (tstart, _) in enumerate(tbl_marks):
    tend = tbl_marks[ti + 1][0] if ti + 1 < len(tbl_marks) else len(is_raw)
    pole = POLE_OF_TABLE[ti]
    for lineno in range(tstart, tend):
        line = is_raw[lineno]
        # 行形态: i)  0.37  71  2 750  1.2  170  600  650  700  66.1  72.2  75.5
        m = re.match(
            r"^\s*\w+\)\s+([\d.]+)\s+(\S+)\s+([\d ]+?)\s+([\d.]+)\s+"
            r"(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$",
            line)
        if not m:
            continue
        pwr = float(m.group(1))
        ie1, ie2, ie3 = float(m.group(9)), float(m.group(10)), float(m.group(11))
        is_data.setdefault(pwr, {})[pole] = {
            "IE1": ie1, "IE2": ie2, "IE3": ie3,
            "source_line": lineno + 1,
        }

print(f"   解析到 {len(is_data)} 个功率档")
for p in sorted(is_data)[:6]:
    print(f"     {p}kW → {sorted(is_data[p].keys())} 极")

# ============================================================
# 3. 跨标准差异对照
# ============================================================
print()
print("=" * 78)
print("3. 跨标准差异对照")
print("=" * 78)

def gb_power_key(p):
    """GB 的 315~1000 区间特殊处理"""
    if isinstance(p, str):
        return None
    return p

gb_vals = {p: v for p, v in gb.items() if not isinstance(p, str)}
gb_range_note = {p: v for p, v in gb.items() if isinstance(p, str)}

crosswalk = {
    "meta": {
        "china": {
            "standard_no": "GB 18613-2020",
            "title": "电动机能效限定值及能效等级",
            "status": "现行",
            "publish": "2020-05-29",
            "implement": "2021-06-01",
            "grades": ["1级", "2级", "3级"],
            "note": "3级为能效限定值（最低准入）；1级最高",
            "poles": [2, 4, 6, 8],
            "power_range_kw": [0.12, "315~1000"],
        },
        "india": {
            "standard_no": "IS 12615:2011",
            "title": "Energy Efficient Induction Motors — Three Phase Squirrel Cage",
            "status": "已被 IS 12615:2018 / 2026 替代",
            "grades": ["IE1", "IE2", "IE3"],
            "note": "2011版对标 IEC 60034-30:2008；2026版对标 IEC 60034-30-1:2014",
            "poles": [2, 4, 6],
            "power_range_kw": [0.37, 375],
        },
        "comparison_basis": "GB 3级 ↔ IS IE3（均为能效限定值/最低准入）",
        "generated_from": "标准原文 PDF 逐表解析，每格带 source_line",
    },
    "by_power": [],
    "coverage_gaps": {},
    "differences": [],
}

common = sorted(set(gb_vals) & set(is_data))
only_gb = sorted(set(gb_vals) - set(is_data))
only_is = sorted(set(is_data) - set(gb_vals))

print(f"   共同功率档: {len(common)}")
print(f"   仅 GB 有:   {len(only_gb)} → {only_gb[:10]}")
print(f"   仅 IS 有:   {len(only_is)} → {only_is[:10]}")

# 共同档逐极比较
pole_diffs = []
for p in common:
    entry = {"power_kw": p, "poles": {}}
    for pole in (2, 4, 6):
        g = gb_vals[p]["3级"].get(f"{pole}极")
        i = is_data[p].get(pole, {}).get("IE3")
        if g is None or i is None:
            continue
        entry["poles"][pole] = {
            "cn_grade3": g, "in_ie3": i, "diff": round(g - i, 2),
        }
        if abs(g - i) > 0.001:
            pole_diffs.append((p, pole, g, i, round(g - i, 2)))
    crosswalk["by_power"].append(entry)

print()
print(f"   逐极比较命中 {len(common)*3} 格，其中数值不同 {len(pole_diffs)} 格")
if pole_diffs:
    for p, pole, g, i, d in pole_diffs[:15]:
        print(f"     ⚠ {p}kW {pole}极: 中国 {g} vs 印度 {i} ({d:+.2f})")
    crosswalk["differences"] = [
        {"power_kw": p, "pole": po, "cn": g, "in": i, "diff": d}
        for p, po, g, i, d in pole_diffs
    ]
else:
    print("     → 数值完全一致（两国对标同一 IEC 表）")

# 覆盖差异
crosswalk["coverage_gaps"] = {
    "only_china": only_gb,
    "only_india": only_is,
    "pole_coverage": {
        "china": [2, 4, 6, 8],
        "india": [2, 4, 6],
        "note": "中国含 8 极，印度只到 6 极",
    },
    "power_range": {
        "china_min": min(gb_vals),
        "china_max": "315~1000 (区间档)",
        "india_min": min(is_data),
        "india_max": max(is_data),
        "note": "中国从 0.12kW 起，印度从 0.37kW 起；印度多 125/355/375 档",
    },
}

# ============================================================
# 4. 标准级差异（非数值，来自条文）
# ============================================================
crosswalk["clause_differences"] = [
    {
        "topic": "变频器（VFD）场景",
        "china": "GB 18613-2020 未设降级条款",
        "india": "IS 12615:2011 第17.5条：IE2/IE3 电机配 VFD 时可降一级（IE3→IE2）",
        "impact": "同一台 IE3 电机，在印度配变频器可能只需满足 IE2；中国无此让步",
        "source": "IS 12615:2011 §17.5",
    },
    {
        "topic": "测试方法版本",
        "china": "GB/T 755-2019、GB/T 5171.1-2014 容差",
        "india": "IS 15999(Part 2/Sec 1):2023 → 2026版改为 IS/IEC 60034-2-1:2024",
        "impact": "同一台机的实测效率会因测试方法版本不同而不同",
        "source": "IS 12615:2026 前言",
    },
    {
        "topic": "标准版本有效期",
        "china": "2021-06-01 实施，现行",
        "india": "2011版已被 2018、2026 版替代；2026版对标 IEC 60034-30-1:2014",
        "impact": "按 2011 版做的认证，在印度市场可能已失效",
        "source": "BIS SOM_May2026.pdf",
    },
    {
        "topic": "8 极电机",
        "china": "覆盖 8 极（表1 第4组）",
        "india": "2011 版只到 6 极",
        "impact": "8 极电机在印度无对应能效要求",
        "source": "GB 18613 表1 / IS 12615 表1-3",
    },
]

# ============================================================
# 5. 落盘
# ============================================================
def dump(name, obj):
    p = os.path.join(OUT, name)
    json.dump(obj, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"   → {p}  ({os.path.getsize(p):,} 字节)")

print()
print("=" * 78)
print("4. 输出文件")
print("=" * 78)
dump("gb18613_2020.json", {
    "standard_no": "GB 18613-2020",
    "table": "表1 三相异步电动机各能效等级",
    "unit": "效率 %",
    "data": {str(k): v for k, v in gb.items()},
    "range_rows": gb_range_note,
    "rows_meta": gb_rows_meta,
})
dump("is12615_2011.json", {
    "standard_no": "IS 12615:2011",
    "tables": ["Table 1 (2 pole)", "Table 2 (4 pole)", "Table 3 (6 pole)"],
    "unit": "nominal efficiency %",
    "data": {str(k): v for k, v in is_data.items()},
})
dump("crosswalk.json", crosswalk)

print()
print("=" * 78)
print("MVP 完成")
print("=" * 78)
print(f"   GB 18613-2020: {len(gb)} 个功率档 × 4 极 × 3 等级 = {len(gb)*12} 个数值")
print(f"   IS 12615:2011: {len(is_data)} 个功率档 × 3 极 × 3 等级 = {len(is_data)*9} 个数值")
print(f"   跨标准差异: 数值 {len(pole_diffs)} 处 / 条文 {len(crosswalk['clause_differences'])} 条")
