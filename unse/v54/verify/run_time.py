import json, pathlib, datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent / 'results'
OUT.mkdir(exist_ok=True)
TZ = ZoneInfo('Asia/Seoul')


def std_branch(y, m, d, h, mi):
    """잰 시계(h:mi)를 아시아/서울 표준시로 되돌린 뒤 시지(0=자 … 11=해)를 구한다.
    서머타임 기간에는 시계를 1시간 앞당겼으므로 1시간을 뺀다.
    tzdata가 그 시각을 '없는 시각'으로 보는 경우(1988-05-08 02:00~02:59)는
    실제 앱과 같은 방식(1시간 뺀 값)으로 처리한다."""
    try:
        dt = datetime.datetime(y, m, d, h, mi, tzinfo=TZ)
        off = dt.utcoffset().total_seconds() / 3600
    except Exception:
        off = 9.0
    # 표준 오프셋: 1954-03-21~1961-08-09는 8.5, 1912-01-01~1954-03-20과 1961-08-10~는 9.0
    d0 = datetime.date(y, m, d)
    if d0 < datetime.date(1908, 4, 1):
        # 표준시가 없던 시기 — 시계 자체가 지방평균시(LMT)였으므로 서머타임 개념이 없다.
        return ((h + 1) % 24) // 2, False, off
    if datetime.date(1908, 4, 1) <= d0 < datetime.date(1912, 1, 1):
        std = 8.5
    elif datetime.date(1954, 3, 21) <= d0 < datetime.date(1961, 8, 10):
        std = 8.5
    else:
        std = 9.0
    dst = abs((off or 9.0) - std) > 0.4
    hh = h - (1 if dst else 0)
    if hh < 0:
        hh += 24
    return ((hh + 1) % 24) // 2, dst, off


def build_cases():
    cases = []
    # 서머타임 시작·해제일 전후와 각 시대 경계
    dates = []
    for y in (1948, 1949, 1950, 1951, 1955, 1956, 1957, 1958, 1959, 1960):
        dates += [(y, 5, 5), (y, 6, 1), (y, 8, 15), (y, 9, 9), (y, 9, 13)]
    for y in (1987, 1988):
        dates += [(y, 5, 8), (y, 5, 10), (y, 10, 9), (y, 10, 11), (y, 7, 1)]
    dates += [(1907, 12, 31), (1908, 4, 1), (1911, 12, 31), (1912, 1, 1),
              (1954, 3, 21), (1961, 8, 10), (1952, 5, 15), (2026, 12, 7)]
    for (y, m, d) in dates:
        for h in (0, 1, 2, 3, 4, 5, 12, 22, 23):
            for mi in (0, 30, 55):
                exp, dst, off = std_branch(y, m, d, h, mi)
                cases.append({'y': y, 'm': m, 'd': d, 'h': h, 'mi': mi, 'exp': exp, 'dst': dst, 'off': off})
    return cases


if __name__ == '__main__':
    cases = build_cases()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(BASE / 'index.html'))
        pg.wait_for_timeout(800)
        pg.evaluate('window.__TT = ' + (pathlib.Path(__file__).resolve().parent / 'tests_v54.js').read_text(encoding='utf-8'))
        res = pg.evaluate('(cs) => __TT.t3(cs)', cases)
        res['pageErrors'] = errs
        (OUT / 'time-boundaries-v54.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        print(json.dumps({k: v for k, v in res.items() if k != 'samples'}, ensure_ascii=False, indent=1)[:1500])
        b.close()
