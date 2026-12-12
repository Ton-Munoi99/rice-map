#!/usr/bin/env python3
"""
Data freshness monitor — เช็คว่าไฟล์ใน data/ ถูก commit ล่าสุดเกินรอบ cron ไหม

ชั้นที่ 1 ครอบทุกไฟล์: อายุ commit ล่าสุด (git log) เทียบ threshold ต่อไฟล์ — บอกว่า cron ทำงานจริง
ชั้นที่ 2 (SOURCE_DATE_CHECKS): วันที่ของข้อมูลต้นทางในไฟล์ — สำหรับไฟล์ที่ commit ทุกรอบ
แม้ต้นทางค้าง (มีค่าที่เปลี่ยนทุกรอบ เช่น เวลาที่ดึง/อัตราแลกเปลี่ยน)

Exit 1 เมื่อมีไฟล์ stale → workflow แดง → GitHub ส่งอีเมลแจ้งเจ้าของอัตโนมัติ
(นี่คือช่องทางแจ้งเตือน — ไม่ต้องมีโค้ดจัดการ issue)
Run in CI with fetch-depth: 0 (ต้องมี git history)
"""
import json, subprocess, sys, time
from datetime import datetime, timedelta, timezone

# ponytail: threshold = ~3 เท่าของรอบ cron กันเตือนหลอกจาก run พลาดครั้งเดียว/วันหยุด
MAX_AGE_DAYS = {
    "water-level.json":      1,   # cron ทุก 3 ชม.
    "rain-stations.json":    1,   # ทุก 3 ชม.
    "flood-status.json":     1,   # ทุก 3 ชม. (ต่อท้าย water-level)
    "water-level-history.json": 1,   # เขียนพร้อม flood-status — ถ้าค้างแปลว่าตรวจน้ำขึ้นเร็วตาบอด
    "storm-alerts.json":     2,   # ทุก 6 ชม.
    "firms-hotspots.json":   3,   # รายวัน (NASA FIRMS)
    "rice-news.json":        2,   # 3 ครั้ง/วัน
    "dam-water.json":        3,   # รายวัน ×2
    "disease-risk.json":     3,   # รายวัน
    "rain-daily.json":       3,   # รายวัน
    "rain-forecast.json":    3,
    "rain-gsmap.json":       3,
    "agri-warnings.json":    3,
    "prices-live.json":      3,   # OAE รายวัน + โรงสี 3 ครั้ง/วัน
    "trea-fob.json":         7,   # จ-ศ ×3 (เผื่อวันหยุดยาว)
    "soil-moisture.json":    10,  # รายสัปดาห์ (จันทร์)
    "fertilizer-prices.json": 10,  # รายสัปดาห์ (จันทร์) — ต้องมี FIRECRAWL_API_KEY
    "mekong-level.json":      3,   # รายวัน (MRC telemetry)
    "rice-evi.json":         45,
    "rice-evi-district.json": 45,
    "weather-province.json": 45,  # รายเดือน (วันที่ 1)
    "weather-forecast.json": 45,
}
# ตั้งใจไม่เฝ้า (ระบุไว้เพื่อให้ audit แยกออกว่าไม่ใช่ของที่ลืม):
#   rice-mills, districts-geo, oae_extracted — สร้างด้วยมือ ไม่มี cron
#   rice-evi-validation      — เขียนพร้อม rice-evi.json ที่เฝ้าอยู่แล้ว
#   rice-news-archive        — โตเฉพาะตอนมีข่าวใหม่จริง เฝ้า rice-news.json แทน
#   biomass-plants           — ปีละครั้ง เกณฑ์อายุจะหลวมจนไม่มีประโยชน์
#
# เพิ่ม workflow ที่เขียนไฟล์ใหม่เมื่อไหร่ ให้เพิ่มไฟล์นั้นที่นี่ด้วย — fertilizer-prices
# เคยหลุดรายการนี้ ทำให้ FIRECRAWL_API_KEY หายไปเงียบๆ 2 สัปดาห์โดยไม่มีอะไรเตือน

# อายุ commit จับไม่ได้เมื่อไฟล์ถูกเขียนใหม่ทุกรอบทั้งที่ข้อมูลต้นทางค้าง
# (ค่าที่เปลี่ยนทุกรอบ เช่น เวลาที่ดึง หรืออัตราแลกเปลี่ยน ทำให้มี commit ทุกวัน)
# จึงอ่าน "วันที่ของข้อมูลจริง" ในไฟล์มาเทียบด้วย: (ป้าย, ไฟล์, ฟังก์ชันคืน epoch, วันสูงสุด)
BKK = timezone(timedelta(hours=7))


def _iso(ts):
    """ISO datetime/date → epoch · ไม่มี timezone = เวลาไทย"""
    dt = datetime.fromisoformat(ts)
    return (dt if dt.tzinfo else dt.replace(tzinfo=BKK)).timestamp()


def _median_station_dt(d):
    """เวลาวัดจริงของสถานีกลางๆ (median) — สถานีเดียวค้างไม่ทำให้เตือน แต่ทั้งระบบค้างจะเตือน"""
    ts = sorted(s["dt"] for s in d["stations"] if s.get("dt"))
    return _iso(ts[len(ts) // 2])


SOURCE_DATE_CHECKS = [
    # prices-live.json 2 งานเขียนร่วมกัน: ครึ่ง OAE commit ทุกวันจากเครื่องเจ้าของ (มี watchdog
    #   ของตัวเองใน update-oae-prices.yml) ครึ่งโรงสี PDF ออก จ/พ/ศ — 10 วันเผื่อวันหยุดยาว
    ("prices-live.json:provincial_prices", "prices-live.json",
     lambda d: _iso(d["provincial_prices"]["updated_at"]), 10),
    # usd_thb เปลี่ยนทุกวัน → commit ทุกวัน · TREA ออกราคาสัปดาห์ละครั้ง (พุธ) เผื่อหยุดยาว 1 รอบ
    ("trea-fob.json:date", "trea-fob.json",
     lambda d: datetime.strptime(d["date"], "%d %b %Y").replace(tzinfo=BKK).timestamp(), 16),
    # fetched_at เปลี่ยนทุกรอบ · updated = วันที่ของ RID API (ปกติช้า 1 วัน)
    ("dam-water.json:_meta.updated", "dam-water.json", lambda d: _iso(d["_meta"]["updated"]), 4),
    # updated_at = เวลาที่ดึง ไม่ใช่เวลาที่สถานีวัด · flood-status ใช้ข้อมูลชุดนี้ต่อ
    ("water-level.json:station dt", "water-level.json", _median_station_dt, 1),
    ("rain-stations.json:station dt", "rain-stations.json", _median_station_dt, 1),
    # updated = วันที่รันเสมอ · SMAP ช้า ~3-5 วัน + รันรายสัปดาห์
    ("soil-moisture.json:period_end", "soil-moisture.json",
     lambda d: _iso(d["_meta"]["period_end"]), 16),
    # MOD13Q1 ภาพล่าสุดตอนรัน (วันที่ 20) อายุ ~3-5 สัปดาห์ + รอรอบถัดไปอีกเดือน
    ("rice-evi.json:period_end", "rice-evi.json", lambda d: _iso(d["_meta"]["period_end"]), 75),
    ("rice-evi-district.json:period", "rice-evi-district.json",
     lambda d: _iso(d["_meta"]["period"].split(" to ")[1]), 75),
]


def source_age_days(path, getter, now):
    try:
        with open(path, encoding="utf-8") as f:
            return (now - getter(json.load(f))) / 86400
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return None


def last_commit_ts(path):
    out = subprocess.check_output(["git", "log", "-1", "--format=%ct", "--", path], text=True).strip()
    return int(out) if out else None


def _selftest():
    now = datetime(2026, 12, 12, 12, tzinfo=BKK).timestamp()
    g = dict((c[0], c[2]) for c in SOURCE_DATE_CHECKS)
    age = lambda label, d: round((now - g[label](d)) / 86400, 2)
    assert age("trea-fob.json:date", {"date": "9 Dec 2026"}) == 3.5
    assert age("dam-water.json:_meta.updated", {"_meta": {"updated": "2026-12-11"}}) == 1.5
    st = {"stations": [{"dt": "2026-12-01 06:00"}, {"dt": "2026-12-12 06:00"}, {"dt": "2026-12-12 06:00"}, {"dt": ""}]}
    assert age("water-level.json:station dt", st) == 0.25          # สถานีค้างตัวเดียวไม่ลาก median
    assert age("rice-evi-district.json:period", {"_meta": {"period": "2026-09-30 to 2026-10-31"}}) == 42.5
    assert age("prices-live.json:provincial_prices",
               {"provincial_prices": {"updated_at": "2026-12-09T05:00:00+00:00"}}) == 3.0
    # ไฟล์ไม่มีวันที่ / รูปแบบเปลี่ยน = ถือว่าค้าง (None)
    import tempfile, os
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({"date": "Dec 9"}, f)
    try:
        assert source_age_days(f.name, g["trea-fob.json:date"], now) is None
        assert source_age_days(f.name, g["dam-water.json:_meta.updated"], now) is None
    finally:
        os.unlink(f.name)
    print("selftest ok")


def main():
    if "--selftest" in sys.argv:
        _selftest()
        return
    now = time.time()
    stale, rows = [], []
    for name, max_days in sorted(MAX_AGE_DAYS.items()):
        ts = last_commit_ts(f"data/{name}")
        if ts is None:
            stale.append(name)
            rows.append((name, "NO COMMIT FOUND", max_days, "STALE"))
            continue
        age = (now - ts) / 86400
        ok = age <= max_days
        if not ok:
            stale.append(name)
        rows.append((name, f"{age:.1f}d", max_days, "ok" if ok else "STALE"))

    for label, name, getter, max_days in SOURCE_DATE_CHECKS:
        age = source_age_days(f"data/{name}", getter, now)
        if age is None:
            stale.append(label)
            rows.append((label, "NO DATE", max_days, "STALE"))
            continue
        ok = age <= max_days
        if not ok:
            stale.append(label)
        rows.append((label, f"{age:.1f}d", max_days, "ok" if ok else "STALE"))

    w = max(len(r[0]) for r in rows)
    for name, age, limit, status in rows:
        print(f"{name:<{w}}  age={age:>8}  limit={limit}d  {status}")

    if stale:
        print(f"\nSTALE ({len(stale)}): {', '.join(stale)}", file=sys.stderr)
        print("Check the matching update-*.yml workflow runs.", file=sys.stderr)
        sys.exit(1)
    print(f"\nAll {len(rows)} monitored files fresh.")


if __name__ == "__main__":
    main()
