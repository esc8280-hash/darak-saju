"""독립 천문·역법 자료와 다락 v54 beta을 대조한다.

- 24절기: ephem(독립 천문계산) vs 앱의 SOLAR_TERMS_EXACT 표 (1899~2041)
- 음양력·간지: korean_lunar_calendar(KASI 기반 공개 데이터 패키지) vs 앱의 LUNAR_TABLE 변환·일진
"""
import json, math, pathlib, random, re
import ephem
from datetime import datetime, timedelta, timezone
from korean_lunar_calendar import KoreanLunarCalendar

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent / 'results'
KST = timezone(timedelta(hours=9))

def app_terms():
    html = (BASE / 'index.html').read_text(encoding='utf-8')
    m = re.search(r'const SOLAR_TERMS_EXACT = \{(.*?)\n    \};', html, re.S)
    body = m.group(1)
    rows = dict(re.findall(r'(\d{4}): \'([0-9]+)\'', body))
    out = {}
    for y, tok in rows.items():
        if len(tok) != 72:
            out[int(y)] = None
            continue
        out[int(y)] = [tok[i*6:(i+1)*6] for i in range(12)]
    return out

def sun_lon(t):
    # 태양의 겉보기 적경·적위(광행차·장동 포함)를 그날의 황도좌표로 바꾼 값.
    # ephem.Ecliptic(Sun(t), epoch=t)만 쓰면 광행차(약 20.5")가 빠져 절기 시각이 약 8분 늦게 나온다(실측).
    body = ephem.Sun(t)
    eq = ephem.Equatorial(body.ra, body.dec, epoch=t)
    ec = ephem.Ecliptic(eq)
    return math.degrees(ec.lon) % 360

def find_term(year, target):
    # 대략적 시작일: 태양황경 285°(소한) ~ 매월 15° 간격
    approx_month = ((target - 285) % 360) / 30 + 1
    month = int(approx_month)
    day = 5 + (month % 3) * 6
    t = ephem.Date(datetime(year, min(12, month), min(28, day), tzinfo=timezone.utc))
    for _ in range(60):
        lon = sun_lon(t)
        diff = ((target - lon + 180) % 360) - 180
        if abs(diff) < 1e-7:
            break
        t = ephem.Date(t + diff / 0.9856)
    return t

def main():
    app = app_terms()
    mism = []
    diffs = []
    total = 0
    for year in range(1899, 2042):
        row = app.get(year)
        if not row:
            continue
        for i, tok in enumerate(row):
            if len(tok) != 6:  # 6자리 토큰 아님
                continue
            d, hh, mm = int(tok[0:2]), int(tok[2:4]), int(tok[4:6])
            target = ((i * 30) + 285) % 360
            t = find_term(year, target)
            ref = ephem.Date(t).datetime().replace(tzinfo=timezone.utc).astimezone(KST)
            app_dt = datetime(year, i + 1, d, hh, mm, tzinfo=KST)
            delta = (app_dt - ref).total_seconds() / 60.0
            total += 1
            diffs.append(delta)
            if abs(delta) > 5:
                mism.append({'year': year, 'month': i + 1, 'app': app_dt.strftime('%Y-%m-%d %H:%M'), 'astro': ref.strftime('%Y-%m-%d %H:%M'), 'diffMin': round(delta, 2)})
    absd = [abs(x) for x in diffs]
    absd_sorted = sorted(absd)
    stats = {
        'termsCompared': total,
        'within1min': sum(1 for x in absd if x <= 1),
        'within1minPct': round(sum(1 for x in absd if x <= 1) / total * 100, 2),
        'within5min': sum(1 for x in absd if x <= 5),
        'meanAbsMin': round(sum(absd) / total, 3),
        'medianAbsMin': round(absd_sorted[len(absd_sorted)//2], 3),
        'maxAbsMin': round(max(absd), 3),
        'over5min': len(mism),
        'samplesOver5': mism[:10],
        'note': 'ephem은 독립 천문계산(태양 겉보기 황경 15° 교차)이며, KASI 공식 역서와의 직접 대조는 API 키가 없어 시행하지 못했다. 값은 분 단위 반올림 비교.'
    }

    # 음양력·간지 대조
    klc = KoreanLunarCalendar()
    random.seed(20261207)
    solar_dates = []
    while len(solar_dates) < 1000:
        y = random.randint(1910, 2040)
        m = random.randint(1, 12)
        d = random.randint(1, 28)
        solar_dates.append((y, m, d))
    # 일진 60갑자 대조는 5,000건(1910~2040 전 구간)으로 넓힌다.
    day_dates = []
    while len(day_dates) < 5000:
        y = random.randint(1910, 2040)
        m = random.randint(1, 12)
        d = random.randint(1, 28)
        day_dates.append((y, m, d))
    lunar_dates = []
    while len(lunar_dates) < 1000:
        y = random.randint(1910, 2040)
        m = random.randint(1, 12)
        d = random.randint(1, 28)
        lunar_dates.append((y, m, d, random.random() < 0.2))

    ref_solar = []
    for (y, m, d) in solar_dates:
        klc.setSolarDate(y, m, d)
        ref_solar.append({'iso': klc.LunarIsoFormat(), 'y': klc.lunarYear, 'm': klc.lunarMonth, 'd': klc.lunarDay, 'leap': klc.isIntercalation, 'ganji': klc.getChineseGapJaString()})
    ref_lunar = []
    for (y, m, d, leap) in lunar_dates:
        klc.setLunarDate(y, m, d, leap)
        rec = {'iso': klc.SolarIsoFormat(), 'y': klc.solarYear, 'm': klc.solarMonth, 'd': klc.solarDay, 'ok': False}
        # 음력에 없는 날(윤달 없음·그 달 29일까지 등)은 KLC가 조용히 다른 날로 넘기므로,
        # 그 해·달로 되돌아오는지 확인해 유효한 음력 날짜만 대조 대상으로 삼는다.
        try:
            klc2 = KoreanLunarCalendar()
            klc2.setSolarDate(rec['y'], rec['m'], rec['d'])
            rec['ok'] = (klc2.lunarYear == y and klc2.lunarMonth == m and klc2.lunarDay == d and bool(klc2.isIntercalation) == bool(leap))
        except Exception:
            rec['ok'] = False
        ref_lunar.append(rec)

    # 앱 결과는 브라우저에서 얻는다
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto('file://' + str(BASE / 'index.html'))
        pg.wait_for_timeout(600)
        app_solar = pg.evaluate("(list) => list.map(([y,m,d]) => { const r = solarToLunarDate(y,m,d); return r; })", [list(x) for x in solar_dates])
        app_lunar = pg.evaluate("(list) => list.map(([y,m,d,l]) => lunarToSolarDate(y,m,d,l))", [list(x) for x in lunar_dates])
        day_map = pg.evaluate("(list) => list.map(([y,m,d]) => getDayPillar(y,m,d))", [list(x) for x in day_dates])
        b.close()

    bad_solar = []
    for (src, ref, got) in zip(solar_dates, ref_solar, app_solar):
        if not got or got['year'] != ref['y'] or got['month'] != ref['m'] or got['day'] != ref['d'] or bool(got['leap']) != bool(ref['leap']):
            if len(bad_solar) < 10:
                bad_solar.append({'solar': src, 'ref': {k: ref[k] for k in ('iso', 'y', 'm', 'd', 'leap')}, 'app': got})
    bad_lunar = []
    valid_lunar = 0
    for (src, ref, got) in zip(lunar_dates, ref_lunar, app_lunar):
        if not ref['ok']:
            continue
        valid_lunar += 1
        if not got or got['year'] != ref['y'] or got['month'] != ref['m'] or got['day'] != ref['d']:
            if len(bad_lunar) < 10:
                bad_lunar.append({'lunar': src, 'ref': ref, 'app': got})

    ref_day = []
    for (y, m, d) in day_dates:
        klc.setSolarDate(y, m, d)
        ref_day.append(klc.getChineseGapJaString())
    STEMS = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
    BRANCHES = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
    bad_day = []
    day_checked = 0
    for (src, gj, got) in zip(day_dates, ref_day, day_map):
        g = gj.split()[-1].replace('日', '')
        if len(g) != 2:
            continue
        day_checked += 1
        si = STEMS.index(g[0]); bi = BRANCHES.index(g[1])
        if got['stem'] != si or got['branch'] != bi:
            if len(bad_day) < 10:
                bad_day.append({'date': src, 'ref': g, 'app': STEMS[got['stem']] + BRANCHES[got['branch']]})
    # 연주·월건 대조(월 중순 12:00 KST — 절입 경계에서 최소 10일 떨어진 날짜만)
    my_dates = []
    while len(my_dates) < 600:
        y = random.randint(1910, 2040)
        m = random.randint(1, 12)
        my_dates.append((y, m, 15))
    ref_my = []
    for (y, m, d) in my_dates:
        klc.setSolarDate(y, m, d)
        parts = klc.getChineseGapJaString().split()
        ref_my.append({'year': parts[0].replace('年', ''), 'month': parts[1].replace('月', '')})
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto('file://' + str(BASE / 'index.html'))
        pg.wait_for_timeout(500)
        app_my = pg.evaluate("(list) => list.map(([y,m,d]) => { const r = getMonthPillarForDate(y,m,d,12,0); return { ys: r.yStem, yb: ((r.sajuYear - 4) % 12 + 12) % 12, ms: r.mStem, mb: r.mBranch }; })", [list(x) for x in my_dates])
        b.close()
    bad_my = []
    my_checked = 0
    conventionDiff = 0
    for (src, ref, got) in zip(my_dates, ref_my, app_my):
        try:
            ys, yb = STEMS.index(ref['year'][0]), BRANCHES.index(ref['year'][1])
            ms, mb = STEMS.index(ref['month'][0]), BRANCHES.index(ref['month'][1])
        except ValueError:
            continue
        my_checked += 1
        # KLC의 월건은 음력 월 기준(절기 기준 아님)이라 월건 대조에는 쓰지 않는다.
        if got['ys'] != ys or got['yb'] != yb:
            # 1~2월은 '입춘 기준(사주)'과 '설날 기준(민간 달력)'이 갈리는 구간이다. 사주는 입춘 기준이 정법.
            if src[1] in (1, 2):
                conventionDiff += 1
            elif len(bad_my) < 10:
                bad_my.append({'date': src, 'ref': ref, 'app': got})

    result = {
        'solarTerms': stats,
        'lunar': {
            'solarToLunarChecked': len(solar_dates), 'solarToLunarMismatch': len(bad_solar), 'samples': bad_solar,
            'lunarToSolarChecked': valid_lunar, 'lunarToSolarMismatch': len(bad_lunar), 'lunarSamples': bad_lunar, 'lunarCasesSkippedInvalid': len(lunar_dates) - valid_lunar,
            'reference': 'korean_lunar_calendar 패키지(KASI 음양력 데이터 기반, 1391~2050)'
        },
        'dayPillar': {'checked': day_checked, 'mismatch': len(bad_day), 'samples': bad_day, 'reference': 'korean_lunar_calendar getChineseGapJaString()'},
        'yearPillar': {'checked': my_checked, 'mismatch': len(bad_my), 'conventionDiffJanFeb': conventionDiff, 'samples': bad_my, 'reference': 'korean_lunar_calendar (월 중순 12:00)', 'note': 'KLC의 월건은 음력 월 기준이어서 절기 월건 대조에는 부적합 — 월건은 앱 내부 절입 경계 시험으로 검증했다.'},
    }
    OUT.mkdir(exist_ok=True)
    (OUT / 'astronomy.json').write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({'solarTerms': result['solarTerms'], 'lunar': {k: v for k, v in result['lunar'].items() if k != 'samples' and k != 'lunarSamples'}, 'dayPillar': {k: v for k, v in result['dayPillar'].items() if k != 'samples'}, 'yearPillar': {k: v for k, v in result['yearPillar'].items() if k != 'samples'}}, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
