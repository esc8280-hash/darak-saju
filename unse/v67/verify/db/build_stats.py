# -*- coding: utf-8 -*-
"""ChatGPT 106,303명 DB(전원 분석 CSV 조각들)를 직접 세고, 다락 v66.1 엔진으로 명식을 재계산해 대조한다.

사용: python3 build_stats.py <html> <out.json> <csv...>
"""
import csv, glob, json, random, re, sys
from collections import Counter, defaultdict
import quickjs

HTML, OUT = sys.argv[1], sys.argv[2]
files = sys.argv[3:]

rows = []
per_file = []
for path in files:
    with open(path, encoding='utf-8-sig', newline='') as f:
        rd = list(csv.DictReader(f))
    per_file.append({'file': path.split('/')[-1], 'rows': len(rd)})
    rows.extend(rd)

cols = list(rows[0].keys())
n = len(rows)
ids = [r['id'] for r in rows]
idcnt = Counter(ids)
dup_ids = {k: v for k, v in idcnt.items() if v > 1}

def filled(c):
    return sum(1 for r in rows if (r.get(c) or '').strip())

stat = {
    'files': per_file,
    'rows_total': n,
    'columns': cols,
    'unique_ids': len(idcnt),
    'duplicate_id_count': len(dup_ids),
    'duplicate_rows_extra': sum(v - 1 for v in dup_ids.values()),
    'filled': {c: filled(c) for c in cols},
    'populations': dict(Counter(r['population'] for r in rows)),
    'chart_status': dict(Counter(r['chart_status'] for r in rows)),
    'birth_status': dict(Counter(r['birth_status'] for r in rows)),
    'evidence_level': dict(Counter(r['evidence_level'] for r in rows)),
    'occupation_stratum_top': Counter(r['occupation_stratum'] for r in rows).most_common(25),
    'occupation_stratum_kinds': len(set(r['occupation_stratum'] for r in rows)),
    'citizenship_top': Counter(r['citizenship'] for r in rows).most_common(20),
    'citizenship_kinds': len(set(r['citizenship'] for r in rows)),
}

yrs = []
for r in rows:
    b = (r.get('birth_date') or '')
    if len(b) >= 4 and b[:4].isdigit():
        yrs.append(int(b[:4]))
stat['birth_year'] = {'n': len(yrs), 'min': min(yrs), 'max': max(yrs),
                      'decades': dict(sorted(Counter([y // 10 * 10 for y in yrs]).items()))}
stat['athlete_rows'] = sum(1 for r in rows if (r.get('occupation_stratum') or '').strip() == '운동선수')
stat['athlete_share_pct'] = round(100 * stat['athlete_rows'] / n, 2)
stat['death_known'] = sum(1 for r in rows if (r.get('death_date') or '').strip())
stat['hour_pillar_filled'] = filled('hour_pillar')

# ── 엔진으로 명식 재계산 ───────────────────────────────────────────────
html = open(HTML, encoding='utf-8').read()
code = re.search(r'<script>\s*\n(.*?)</script>\s*</body>', html, re.S).group(1)
PRELUDE = r"""
var __cache = {};
function __el(id){
  var o = { id:id||'', _v:'', _h:'', _t:'', dataset:{}, style:{}, children:[], selected:false,
    classList:{ add:function(){}, remove:function(){}, toggle:function(){}, contains:function(){return false;} },
    appendChild:function(c){ this.children.push(c); }, addEventListener:function(){}, removeEventListener:function(){},
    querySelector:function(){ return null; }, querySelectorAll:function(){ return []; },
    scrollIntoView:function(){}, focus:function(){}, click:function(){}, setAttribute:function(){},
    getAttribute:function(){ return null; }, insertAdjacentHTML:function(){}, remove:function(){} };
  Object.defineProperty(o,'value',{get:function(){return this._v;},set:function(x){this._v=(x===null||x===undefined)?'':String(x);}});
  Object.defineProperty(o,'innerHTML',{get:function(){return this._h;},set:function(x){this._h=(x===null||x===undefined)?'':String(x);}});
  Object.defineProperty(o,'textContent',{get:function(){return this._t;},set:function(x){this._t=(x===null||x===undefined)?'':String(x);}});
  return o;
}
var __pills = { genderGroup:'M', calGroup:'solar', solarTimeGroup:'0', jasiRuleGroup:'yajasi' };
var document = {
  getElementById: function(id){ if(!__cache[id]) __cache[id]=__el(id); return __cache[id]; },
  querySelector: function(sel){ var m=/^#(\w+) \.pill-btn\.active$/.exec(sel); if(m) return {dataset:{val:__pills[m[1]]}}; return null; },
  querySelectorAll: function(){ return []; }, createElement: function(t){ var e=__el(''); e.tagName=t; return e; },
  addEventListener: function(){}, body: __el('body'), documentElement: __el('html')
};
var __store = {};
var localStorage = { getItem:function(k){ return (k in __store)?__store[k]:null; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var navigator = { userAgent:'harness', share:function(){}, clipboard:{ writeText:function(){} } };
var location = { href:'https://example.test/unse/', search:'' };
var window = this;
window.addEventListener = function(){}; window.matchMedia = function(){ return { matches:false, addEventListener:function(){} }; };
window.print = function(){}; alert = function(){}; var print = function(){};
var setTimeout = function(){ return 0; }; var clearTimeout = function(){};
var STEMM=['甲','乙','丙','丁','戊','己','庚','辛','壬','癸'];
var BRANCHH=['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥'];
"""
DRIVER = r"""
var __cases=__CASES__, __out=[];
for (var i=0;i<__cases.length;i++){
  var c=__cases[i], p=c.d.split('-');
  var y=parseInt(p[0],10), m=parseInt(p[1],10), d=parseInt(p[2],10), rec={k:c.k};
  try {
    var mp=getMonthPillarForDate(y,m,d,12,0), dp=getDayPillar(y,m,d);
    rec.y=STEMM[mp.yStem]+BRANCHH[((mp.sajuYear-4)%12+12)%12];
    rec.m=STEMM[mp.mStem]+BRANCHH[mp.mBranch];
    rec.d2=STEMM[dp.stem]+BRANCHH[dp.branch];
    rec.ok=true;
  } catch(e){ rec.ok=false; }
  __out.push(rec);
}
JSON.stringify(__out);
"""

cands = [r for r in rows if (r.get('birth_date') or '') and r['year_pillar'] and r['month_pillar'] and r['day_pillar']]
random.seed(20261208)
sample = random.sample(cands, min(15000, len(cands)))
ctx = quickjs.Context(); ctx.eval(PRELUDE); ctx.eval(code)
res = json.loads(ctx.eval(DRIVER.replace('__CASES__', json.dumps(
    [{'k': r['id'], 'd': r['birth_date']} for r in sample], ensure_ascii=False))))
eng = {x['k']: x for x in res}
okY = okM = okD = okAll = ok = 0
mismatch = []
bymonth = defaultdict(lambda: [0, 0])
for r in sample:
    e = eng.get(r['id'])
    if not e or not e.get('ok'):
        continue
    ok += 1
    mth = int(r['birth_date'][5:7]); bymonth[mth][0] += 1
    y = e['y'] == r['year_pillar']; m = e['m'] == r['month_pillar']; d = e['d2'] == r['day_pillar']
    okY += y; okM += m; okD += d
    bymonth[mth][1] += 1 if (y and m and d) else 0
    if y and m and d:
        okAll += 1
    elif len(mismatch) < 10:
        mismatch.append({'id': r['id'], 'birth': r['birth_date'], 'db': [r['year_pillar'], r['month_pillar'], r['day_pillar']],
                          'engine': [e['y'], e['m'], e['d2']]})
stat['pillar_check'] = {
    'candidates_with_three_pillars': len(cands),
    'sampled': len(sample), 'checked': ok,
    'year_match': okY, 'month_match': okM, 'day_match': okD, 'all_match': okAll,
    'year_pct': round(100 * okY / ok, 3) if ok else None,
    'month_pct': round(100 * okM / ok, 3) if ok else None,
    'day_pct': round(100 * okD / ok, 3) if ok else None,
    'all_pct': round(100 * okAll / ok, 3) if ok else None,
    'by_month': {str(k): {'n': v[0], 'all_pct': round(100 * v[1] / v[0], 2)} for k, v in sorted(bymonth.items())},
    'mismatch_examples': mismatch,
    'assumption': '출생 시각이 없어 월주·연주는 그날 12:00(정오) 기준으로 계산. 절입일 출생은 오전·오후에 따라 월주가 갈릴 수 있음.',
}
json.dump(stat, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: stat[k] for k in ['rows_total', 'unique_ids', 'duplicate_rows_extra', 'athlete_share_pct', 'hour_pillar_filled', 'pillar_check']}, ensure_ascii=False)[:1200])
