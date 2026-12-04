#!/usr/bin/env python3
"""ขั้นสุดท้ายของ pipeline rice-data: เติมปี 2569 ที่ยังไม่มีข้อมูล OAE ด้วยแนวโน้ม (source = estimated_trend)

ต่อยอดจากปีล่าสุดที่เป็นข้อมูล OAE ด้วยอัตราเติบโตเฉลี่ย 2 ช่วงปีก่อนหน้า (จำกัด ±30%)
แถวที่เป็น estimated_trend อยู่แล้วคำนวณใหม่ทุกรอบ แถว OAE ไม่แตะ
ราคาของแถวประมาณการล้างทิ้ง — ราคาปัจจุบันมาจาก prices-live.json

Run from repo root:  python scripts/estimate_2569.py [--selftest]
"""
import math
import sys

from riceutils import write_rice_data
from update_rice_data import load_rows

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

YEAR = 2569
FIELDS = ("production", "yield", "area", "area_planted", "yield_planted")


def is_official(row):
    return bool(row) and row["source"] != "estimated_trend" and any(row[f] > 0 for f in FIELDS[:3])


def growth(values):
    """อัตราเติบโตเฉลี่ยต่อปี จากค่าเก่า→ใหม่ (None/0 = ไม่มีฐานให้เทียบ ข้ามช่วงนั้น)"""
    rates = [(b - a) / a for a, b in zip(values, values[1:]) if a and b is not None]
    return max(-0.3, min(0.3, sum(rates) / len(rates))) if rates else 0.0


def estimate(rows):
    by_key = {(r["province_en"], r["rice_type"], int(r["year"])): r for r in rows}
    done = 0
    for (prov, rice, year), row in by_key.items():
        if year != YEAR or is_official(row):
            continue
        get = lambda y: by_key.get((prov, rice, y))
        base = next((y for y in range(YEAR - 1, 2564, -1) if is_official(get(y))), None)
        if base is None:
            continue
        hist = [get(y) if is_official(get(y)) else None for y in (base - 2, base - 1, base)]
        steps = YEAR - base
        rate = {f: growth([h and h[f] for h in hist]) for f in FIELDS}
        est = {f: math.floor(hist[-1][f] * (1 + rate[f]) ** steps + 0.5) for f in FIELDS}
        if not est["production"] and not est["area"]:
            continue
        row.update(
            est, price=0, price_low="", price_high="",
            source="estimated_trend",
            source_title=f"ประมาณการแนวโน้มจากปี {base} (avg YoY {base - 2}–{base})",
            source_url="", source_date="",
            source_note=f"Trend estimation from {base}: " + ", ".join(
                f"{f}×(1+{rate[f]:.4f})^{steps}" for f in FIELDS[:3]),
        )
        done += 1
    return done


def _selftest():
    def row(year, v, source="oae"):
        return {"province_en": "A", "rice_type": "white", "year": str(year), "source": source,
                "price": 9, "price_low": 8, "price_high": 10, **dict.fromkeys(FIELDS, v)}
    rows = [row(2566, 100), row(2567, 110), row(2568, 121), row(2569, 0, "")]
    assert estimate(rows) == 1 and rows[3]["production"] == 133 and rows[3]["price"] == 0
    assert estimate(rows) == 1 and rows[3]["production"] == 133      # รันซ้ำได้ค่าเดิม
    assert rows[2]["production"] == 121 and rows[2]["price"] == 9    # แถว OAE ไม่ถูกแตะ
    assert estimate([row(2568, 5), row(2569, 7)]) == 0               # มีข้อมูลจริงแล้ว ไม่ประมาณทับ
    assert growth([100, 200]) == 0.3 and growth([None, None, 5]) == 0
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        rows = load_rows()
        print(f"ประมาณการปี {YEAR} แล้ว {estimate(rows)} แถว")
        write_rice_data(rows)
