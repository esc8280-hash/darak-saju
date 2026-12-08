# -*- coding: utf-8 -*-
"""ChatGPT 106,303명 DB(분석 표본 CSV)의 연/월/일주를 다락 v66.1 엔진과 대조한다.
사용: python3 probe_pillars.py <csv> <html> <out.json>
"""
import csv, json, re, sys
import quickjs

CSV, HTML, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
html = open(HTML, encoding='utf-8').read()
code = re.search(r'<script>\s*\n(.*?)</script>\s*</body>', html, re.S).group(1)
PRELUDE = r"""
var __cache = {};
function __el(id){
  var o = { id: id||'', _v:'', _h:'', _t:'', dataset:{}, style:{}, children:[], selected:false,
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
  querySelectorAll: function(){ return []; },
  createElement: function(t){ var e=__el(''); e.tagName=t; return e; },
  addEventListener: function(){}, body: __el('body'), documentElement: __el('html')
};
var __store = {};
var localStorage = { getItem:function(k){ return (k in __store)?__store[k]:null; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var navigator = { userAgent:'harness', share:function(){}, clipboard:{ writeText:function(){} } };
var location = { href:'https://example.test/unse/', search:'' };
var window = this;
window.addEventListener = function(){};
window.matchMedia = function(){ return { matches:false, addEventListener:function(){} }; };
window.print = function(){}; alert = function(){}; var print = function(){};
var setTimeout = function(){ return 0; }; var clearTimeout = function(){};
var STEMM = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸'];
var BRANCHH = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥'];
"""

rows = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
cases = [r for r in rows if r['birth_date']]
js_cases = json.dumps([{'k': r['id'], 'd': r['birth_date']} for r in cases], ensure_ascii=False)

DRIVER = r"""
var __cases = __CASES__;
var __out = [];
for (var i=0;i<__cases.length;i++){
  var c = __cases[i], p = c.d.split('-');
  var y = parseInt(p[0],10), m = parseInt(p[1],10), d = parseInt(p[2],10);
  var rec = { k:c.k, y:y, m:m, d:d };
  try {
    var mp = getMonthPillarForDate(y, m, d, 12, 0);
    var dp = getDayPillar(y, m, d);
    rec.ys = STEMM[mp.yStem]; rec.yb = BRANCHH[((mp.sajuYear-4)%12+12)%12];
    rec.ms = STEMM[mp.mStem]; rec.mb = BRANCHH[mp.mBranch];
    rec.ds = STEMM[dp.stem]; rec.db = BRANCHH[dp.branch];
    rec.ok = true;
  } catch(e) { rec.ok = false; rec.err = String(e).slice(0,120); }
  __out.push(rec);
}
JSON.stringify(__out);
"""

ctx = quickjs.Context()
ctx.eval(PRELUDE)
ctx.eval(code)
res = json.loads(ctx.eval(DRIVER.replace('__CASES__', js_cases)))
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
print('computed', len(res), 'errors', sum(1 for r in res if not r['ok']))
