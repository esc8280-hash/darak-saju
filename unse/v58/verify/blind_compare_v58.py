"""v57 vs v58 블라인드 대조 — 같은 표본을 두 판에 그대로 넣고 영역별 일치율을 낸다.

- 표본 1: blind-ditiansui-150.json (v56에서 봉인한 《적천수천미》 150기)
- 표본 2: blind-ditianshui-new-119.json (v57에서 봉인한 119기)
- 표본 3: blind-special-new-23.json (v58에서 봉인한 특수격·화기격 23기, v58만)

두 판의 화면·엔진은 건드리지 않고, 각 페이지를 file://로 열어 내부 함수만 부른다.
"""
import json, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / 'results'
OUT.mkdir(exist_ok=True)

JS = r"""([set, tag]) => {
  const dom = {};
  const keys = ['gyeokguk','strength','tonggeun','yongsin','special','specialFam','haphwa'];
  keys.forEach(k => dom[k] = { tested:0, match:0, misses:[] });
  const fam = (s) => {
    if (!s) return '';
    if (s.indexOf('화기') >= 0) return '화기';
    if (s.indexOf('종관') >= 0 || s.indexOf('종살') >= 0) return '종관살';
    if (s.indexOf('종재') >= 0) return '종재';
    if (s.indexOf('종아') >= 0) return '종아';
    if (s.indexOf('전왕') >= 0 || /곡직|염상|가색|종혁|윤하/.test(s)) return '전왕';
    if (s.indexOf('양기') >= 0) return '양기';
    return s;
  };
  const rows = [];
  set.forEach(c => {
    const ps = DL1.fromChars(c.pillars);
    const L2 = ps ? DL2.analyze(DL1.seal(ps, { gender:'M', source:'pillars' })) : null;
    if (!L2 || !L2.ok) return;
    const L = c.labels || {};
    const app = {
      gyeok: L2.gyeok.name, status: L2.gyeok.status, strength: L2.strength.level, root: L2.rootLevel,
      yong: L2.yongsin.adopted, johu: L2.yongsin.johu.el,
      special: (L2.special.hwagi && L2.special.hwagi.grade === '성립' ? L2.special.hwagi.name : '') || L2.special.adopted || (L2.special.jong && L2.special.jong.name) || '',
      hwagi: L2.special.hwagi ? L2.special.hwagi.grade : '',
      jong: L2.special.jong ? [L2.special.jong.name, L2.special.jong.grade] : null,
      hap: (L2.hap || []).map(h => h.transformed)
    };
    const t = (k, ok) => { if (!L[k]) return; dom[k].tested++; if (ok) dom[k].match++; else if (dom[k].misses.length < 6) dom[k].misses.push({ pillars: c.pillars.join(' '), want: L[k].label, app }); };
    t('gyeokguk', (() => {
      const map = { '정관격':['정관'], '편관격':['편관'], '재격':['정재','편재'], '인격':['정인','편인'], '식신격':['식신'], '상관격':['상관'], '양인격':['양인'], '건록격':['건록','월겁'], '월겁격':['건록','월겁'] };
      return (map[L.gyeokguk && L.gyeokguk.label] || [(L.gyeokguk && L.gyeokguk.label || '').replace('격','')]).some(w => app.gyeok.indexOf(w) >= 0);
    })());
    t('strength', app.strength.indexOf(L.strength ? L.strength.label : '') >= 0);
    t('tonggeun', L.tonggeun ? (L.tonggeun.label === '무근' ? app.root === '무근' : app.root !== '무근') : false);
    t('yongsin', !!L.yongsin && app.yong === L.yongsin.label);
    t('special', (() => {
      const map = { '종재격':'종재', '종살격':'종살', '종아격':'종아', '전왕격':'전왕', '화기격':'화기', '종관격':'종관' };
      const nm = app.special || '';
      const lab = L.special ? L.special.label : '';
      return nm.indexOf((map[lab] || lab).replace('격','')) >= 0;
    })());
    t('specialFam', (() => {
      const lab = L.special ? L.special.label : '';
      return fam(app.special) === fam(lab) && !!fam(lab);
    })());
    t('haphwa', (() => {
      const hs = L2.hap || [];
      if (!L.haphwa) return false;
      if (!hs.length) return false;
      return L.haphwa.label === '성립' ? hs.some(h => h.transformed) : hs.every(h => !h.transformed);
    })());
    rows.push({ pillars: c.pillars.join(' '), app });
  });
  const summary = {};
  keys.forEach(k => { summary[k] = { tested: dom[k].tested, match: dom[k].match, rate: dom[k].tested ? Math.round(dom[k].match / dom[k].tested * 1000) / 10 : null }; });
  return { tag, n: set.length, summary, misses: dom, sample: rows.slice(0, 3) };
}"""

def run(page_path, data, tag):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(page_path))
        pg.wait_for_timeout(700)
        r = pg.evaluate(JS, [data, tag])
        r['pageErrors'] = errs[:3]
        b.close()
        return r

def main():
    sets = {
        'ditiansui-150': json.loads((HERE / 'blind-ditiansui-150.json').read_text(encoding='utf-8')),
        'ditianshui-new-119': json.loads((HERE / 'blind-ditianshui-new-119.json').read_text(encoding='utf-8')),
        'special-new-23': json.loads((HERE / 'blind-special-new-23.json').read_text(encoding='utf-8')),
    }
    out = {}
    for name, data in sets.items():
        out[name] = {}
        for ver in ['v57', 'v58']:
            r = run(ROOT / ver / 'index.html', data, ver)
            out[name][ver] = r
            print(name, ver, {k: (v['tested'], v['match'], v['rate']) for k, v in r['summary'].items() if v['tested']})
    (OUT / 'blind-v57-v58.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')

if __name__ == '__main__':
    main()
