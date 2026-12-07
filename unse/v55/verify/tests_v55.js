(() => {
  /* 다락 운세감정 v55 beta — 자동 시험 (브라우저 내부 함수 직접 호출)
     실행: python run_tests.py all
     원칙: 실제로 실행한 것만 통과로 적는다. 실패는 실패로 남긴다. */
  const T = {};
  const errs = [];
  function setBirth(y, m, d, hour, gender, cal, leap) {
    document.getElementById('userName').value = '테스트';
    document.getElementById('birthYear').value = String(y);
    document.getElementById('birthMonth').value = String(m);
    document.getElementById('birthDay').value = String(d);
    document.getElementById('birthHour').value = String(hour);
    document.getElementById('exactTimeInput').value = '';
    document.querySelectorAll('#genderGroup .pill-btn').forEach(b => { if (b.dataset.val === gender) b.click(); });
    const calVal = cal || 'solar';
    document.querySelectorAll('#calGroup .pill-btn').forEach(b => { if (b.dataset.val === calVal) b.click(); });
    return runSajuDiagnosis({ quiet: true });
  }

  /* ── t1 오행 4방향 20개 + 방향 회귀 ───────────────────────────── */
  T.t1 = () => {
    const base = v55ElementTests();
    const cases = [];
    const chk = (name, got, want) => cases.push({ name, got: got, want: want, ok: got === want });
    chk('木 일간 식신 오행', sipsungElOf('wood', '식신'), 'fire');
    chk('木 일간 상관 오행', sipsungElOf('wood', '상관'), 'fire');
    chk('木 일간 정재 오행', sipsungElOf('wood', '정재'), 'earth');
    chk('木 일간 편관 오행', sipsungElOf('wood', '편관'), 'metal');
    chk('木 일간 정인 오행', sipsungElOf('wood', '정인'), 'water');
    /* 상신 = 용신을 생하는 오행, 기신 = 용신을 극하는 오행 */
    chk('상신(용신 木)', ELEM_GENERATED_BY['wood'], 'water');
    chk('기신(용신 木)', ELEM_CONTROLLED_BY['wood'], 'metal');
    /* 모델 A 트리가 쓰는 값이 실제로 그 방향인지 — 木 용신 명식으로 확인 */
    const fake = { dStem: 0, gyeokStem: 0, mBranch: 2, yBranch: 2, dBranch: 2, hBranch: -1, elCount: { water: 1 }, strengthScore100: 60, gyeokgukName: '비견격' };
    const A = modelATree(fake, 2026, 6, 1);
    chk('A 상신 = 용신을 생하는 오행', A.hui, ELEM_GENERATED_BY[A.yong]);
    chk('A 기신 = 용신을 극하는 오행', A.gi, ELEM_CONTROLLED_BY[A.yong]);
    const fails = cases.filter(c => !c.ok);
    return { elem: base, direction: { total: cases.length, pass: cases.length - fails.length, fails: fails }, pageErrors: errs.slice(-5) };
  };

  /* ── t2 단일 엔진 경로 ───────────────────────────────────────── */
  T.t2 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const key = 'a' + Math.random();
    window[key] = a;
    const before = { eng: V55_STATS.engineCalls, legacy: V55_STATS.legacyModelCalls };
    /* 화면 전체(제1부~제4부·달력·기록·공유·인쇄 텍스트)를 실제로 그린다 */
    renderAllSections();
    const after = { eng: V55_STATS.engineCalls, legacy: V55_STATS.legacyModelCalls };
    const ev1 = evaluateDayFortune(a, 2026, 12, 7);
    const ev2 = evaluateDayFortune(a, 2026, 12, 7);
    /* 소스에 구형 모델 함수를 직접 부르는 곳이 남아 있는지 (주석 제외) */
    const src = document.documentElement.innerHTML;
    const uiLegacy = /render[A-Za-z]*\([^)]*\)\s*{[^}]*evaluateDayModel\(/.test(src);
    const paths = {
      total: typeof buildFourPartDirectHTML === 'function',
      calendar: !!document.getElementById('calCard'),
      record: !!document.getElementById('recStats'),
      share: typeof renderCopySummary === 'function',
      print: !!document.querySelector('.no-print')
    };
    return {
      rendered: after.eng > before.eng,
      callsDuringRender: after.eng - before.eng,
      legacyCallsDuringRender: after.legacy - before.legacy,
      deterministic: ev1.score === ev2.score && ev1.engine.baseScore === ev2.engine.baseScore,
      engineAttached: !!ev1.engine && typeof ev1.engine.baseScore === 'number' && Array.isArray(ev1.engine.rules),
      uiCallsLegacy: uiLegacy,
      deltaBounded: Math.abs(ev1.engine.delta) <= 8,
      paths: paths,
      todayScore: ev1.score, baseScore: ev1.engine.baseScore, delta: ev1.engine.delta, rules: ev1.engine.rules
    };
  };

  /* ── t3 Path B + 고전 91기 격국 ──────────────────────────────── */
  const CLASSIC_MAP = {
    '正官格': ['정관격'], '雜氣正官': ['정관격'], '財格': ['정재격', '편재격'], '印格': ['정인격', '편인격'],
    '食神格': ['식신격'], '偏官格': ['편관격'], '傷官格': ['상관격'], '陽刃格': ['양인격'],
    '建祿格': ['건록격', '월겁격'],
    '雜格': ['특수'], '倒沖格': ['특수'], '朝陽格': ['특수'], '合祿格': ['특수'], '井欄格': ['특수'], '遙合格': ['특수'], '刑合格': ['특수']
  };
  T.t3 = (chartsIn) => {
    const out = {
      total: chartsIn.length, found: 0, notFound: [], ok: 0, miss: 0,
      byCat: {}, misses: [], special: { rows: 0, adopted: 0, byType: {} }, si두법Reject: null, pageErrors: []
    };
    chartsIn.forEach(c => {
      const f = v55PillarDate(c.pillars);
      if (!f || f.error) { out.notFound.push({ name: c.name, pillars: c.pillars, why: f && f.error }); return; }
      out.found++;
      initPathBSelects();
      for (let i = 0; i < 4; i++) {
        document.getElementById('pb' + i + 's').value = String(STEMS_CHARS.indexOf(c.pillars[i][0]));
        document.getElementById('pb' + i + 'b').value = String(BRANCHES_CHARS.indexOf(c.pillars[i][1]));
      }
      runPathBAnalysis();
      const a = currentAnalysis;
      const nm = String(a.gyeokgukName || '');
      const sp = a.specialGrid ? a.specialGrid.name : ((a.specialTree && a.specialTree.adopted) || '');
      const want = CLASSIC_MAP[c.cat] || [];
      const isSpecial = !!sp;
      const ok = want.some(w => w === '특수' ? isSpecial : nm.indexOf(w) >= 0);
      out.byCat[c.cat] = out.byCat[c.cat] || { n: 0, ok: 0 };
      out.byCat[c.cat].n++;
      if (ok) { out.ok++; out.byCat[c.cat].ok++; } else {
        out.miss++;
        out.misses.push({ name: c.name, cat: c.cat, app: nm, pillars: c.pillars.join(' '), special: sp, gyeokStemPos: a.gyeokHiddenPos, note: c.fix || '' });
      }
      if (a.specialTree) {
        out.special.rows += a.specialTree.rows.length;
        if (a.specialTree.adopted) {
          out.special.adopted++;
          out.special.byType[a.specialTree.adopted] = (out.special.byType[a.specialTree.adopted] || 0) + 1;
        }
      }
    });
    /* 시두법이 맞지 않는 시주는 받지 않는지 */
    const bad = v55PillarDate(['甲子', '丙寅', '甲子', '乙丑']);
    out.si두법Reject = !!(bad && bad.error);
    out.rate = out.found ? Math.round(out.ok / out.found * 1000) / 10 : null;
    out.pageErrors = errs.slice(-5);
    return out;
  };

  /* ── t4 4대 모델 독립성·불일치 원인·D 중복 금지 ───────────────── */
  T.t4 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const stat = { days: 0, sameYong: 0, agree: { '일치': 0, '부분 불일치': 0, '불일치': 0 }, causes: {}, dDouble: 0, maxDelta: 0 };
    let seed = 777; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    for (let i = 0; i < 320; i++) {
      const m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28);
      const M = dailyModelCompare(a, 2026, m, d);
      stat.days++;
      if (M.sameYong) stat.sameYong++;
      stat.agree[M.agreement]++;
      M.causes.forEach(c => { stat.causes[c.key] = (stat.causes[c.key] || 0) + 1; });
      /* D가 A·B·C와 똑같이 더해지지 않는지: 결합식은 A·B·C만 쓰고 D 항이 없다 */
      const src = v55BlendScore.toString();
      if (/M\.D|parts\.D/.test(src)) stat.dDouble++;
      const ev = evaluateDayFortune(a, 2026, m, d);
      stat.maxDelta = Math.max(stat.maxDelta, Math.abs(ev.engine.delta));
    }
    stat.blendUsesD = stat.dDouble > 0;
    stat.sameYongPct = Math.round(stat.sameYong / stat.days * 1000) / 10;
    return stat;
  };

  /* ── t5 기록: 비순환 혼동행렬·복합 키·엄격 사전 예측 ───────────── */
  T.t5 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const o = recLoad();
    const u = recUserOf(o, a);
    const res = {};
    /* 날짜 4개: 엄격 사전 2 · 당일 1 · 사후 1 */
    const mk = (date, cfg) => {
      const t = recParseDate(date);
      const targetStart = new Date(t.y, t.m - 1, t.d);
      const created = cfg.pre ? new Date(targetStart.getTime() - 86400000).toISOString() : new Date(targetStart.getTime() + 3600000).toISOString();
      u.first[date] = { userHash: u.hash, date: date, version: 'v55', score: cfg.score, status: cfg.status, label: '시험', createdAt: created,
        marks: { contract: cfg.mark, meeting: '○ 무난', health: '○ 무난', travel: '○ 무난' }, subs: { contract: 50, meeting: 50, health: 50, travel: 50 }, postHoc: !!cfg.postHoc };
      (cfg.logs || []).forEach(l => u.logs.push(Object.assign({ date: date, field: 'contract', createdAt: new Date().toISOString() }, l)));
    };
    u.logs = []; u.first = {};
    mk('2026-03-01', { pre: true, score: 70, status: 'good', mark: '◎ 최적', logs: [
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' },        /* TP */
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' },        /* 중복 → 제외 */
      { occurred: 'none', dir: 'pos', eventId: 'E2' }             /* FP (무사건) */
    ] });
    mk('2026-03-02', { pre: true, score: 35, status: 'warn', mark: '△ 보류', logs: [
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' },        /* FN */
      { occurred: 'none', dir: 'pos', eventId: 'E2' },            /* TN */
      { occurred: 'unknown', dir: 'pos', eventId: 'E3' }          /* 판단불가 */
    ] });
    mk('2026-03-03', { pre: false, score: 70, status: 'good', mark: '◎ 최적', logs: [
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' }         /* 당일 예측 → 제외 */
    ] });
    mk('2026-03-04', { pre: true, score: 70, status: 'good', mark: '◎ 최적', postHoc: true, logs: [
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' }         /* 사후 예측 → 제외 */
    ] });
    /* 구 스키마(순환 논리): outcome만 있는 기록은 채점에서 빠져야 한다 */
    u.first['2026-03-05'] = { userHash: u.hash, date: '2026-03-05', version: 'v54', score: 70, status: 'good', label: '시험', createdAt: new Date(2026, 2, 3).toISOString(),
      marks: { contract: '◎ 최적' }, subs: {} };
    u.logs.push({ date: '2026-03-05', field: 'contract', outcome: 'hit', createdAt: new Date().toISOString() });
    const cm = recConfusionOf(u);
    res.cm = cm;
    res.checks = {
      tp1fp1fn1tn1: cm.TP === 1 && cm.FP === 1 && cm.FN === 1 && cm.TN === 1,
      unknown1: cm.unknown === 1,
      dedup1: cm.dedup === 1,
      sameDayExcluded: cm.sameDay === 1,
      postHocExcluded: cm.postHoc === 1,
      legacyExcluded: cm.legacy === 1,
      strictPreCounted: cm.strictPre === 6,
      accuracy50: cm.accuracy === 50,
      balanced50: cm.balanced === 50
    };
    /* 순환 논리 회귀: '적중'만 고른 옛 기록이 통계에 들어오지 않는지 */
    const o2 = JSON.parse(JSON.stringify(o)); o2.users[u.id] = JSON.parse(JSON.stringify(u));
    res.circularRemoved = res.checks.legacyExcluded;
    recStore(o);
    return res;
  };

  /* ── t6 민감도: 동일 조건·난수 시드·변동폭 (두 방식) ─────────────
     방식①신호: 신호 가중치만 ±10/20/30% (점수 기본값·배율 고정)
     방식②전체: v53이 쓰던 방식대로 scoreBase·scoreScale까지 함께 흔든다 */
  T.t6 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const days = [];
    let seed = 20261207; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    for (let i = 0; i < 720; i++) days.push([2026, 1 + Math.floor(rnd() * 12), 1 + Math.floor(rnd() * 28)]);
    const statusOf = () => days.map(d => evaluateDayFortune(a, d[0], d[1], d[2]).status);
    const baseStatus = statusOf();
    const scale = (factor, all) => {
      const walk = (o) => Object.keys(o).forEach(k => {
        if (typeof o[k] === 'number') { if (all || (k !== 'scoreBase' && k !== 'scoreScale')) o[k] = Math.round(o[k] * factor * 10000) / 10000; }
        else if (o[k] && typeof o[k] === 'object') walk(o[k]);
      });
      walk(DAY_TUNE);
    };
    const runMode = (mode, factor) => {
      const snap = JSON.parse(JSON.stringify(DAY_TUNE));
      scale(factor, mode === 'all');
      const st = statusOf();
      const restore = (o, src) => Object.keys(src).forEach(k => { if (typeof src[k] === 'number') o[k] = src[k]; else if (src[k] && typeof src[k] === 'object') restore(o[k], src[k]); });
      restore(DAY_TUNE, snap);
      const flip = st.filter((s, i) => s !== baseStatus[i]).length;
      return { flipped: flip, pct: Math.round(flip / st.length * 1000) / 10 };
    };
    const out = { signal: {}, all: {}, boundaryPct: Math.round(days.filter(d => evaluateDayFortune(a, d[0], d[1], d[2]).boundary).length / days.length * 1000) / 10 };
    [0.9, 1.1, 0.8, 1.2, 0.7, 1.3].forEach(f => { out.signal['x' + f] = runMode('signal', f); out.all['x' + f] = runMode('all', f); });
    return out;
  };

  /* ── t7 70,000명 회귀 + 오류 분류 ────────────────────────────── */
  T.t7 = (count) => {
    count = count || 70000;
    const cls = { ok: 0, intendedBlock: 0, wrongBlock: 0, calendarError: 0, engineError: 0, uiError: 0, other: 0 };
    const samples = { intendedBlock: [], wrongBlock: [], calendarError: [], engineError: [], uiError: [] };
    let seed = 987654321; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const t0 = performance.now();
    for (let i = 0; i < count; i++) {
      /* 1%는 범위 밖(의도된 차단) 시험 */
      const outOfRange = (i % 100 === 0);
      const y = outOfRange ? (i % 200 === 0 ? 1899 : 2041) : 1900 + Math.floor(rnd() * 120);
      const m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28), h = Math.floor(rnd() * 24);
      const g = rnd() < 0.5 ? 'male' : 'female';
      let ok;
      try { ok = setBirth(y, m, d, h, g); } catch (e) { cls.engineError++; if (samples.engineError.length < 5) samples.engineError.push({ i, y, m, d, e: String(e).slice(0, 120) }); continue; }
      if (outOfRange) { if (ok === false) cls.intendedBlock++; else { cls.wrongBlock++; if (samples.wrongBlock.length < 5) samples.wrongBlock.push({ i, y, m, d, why: '범위 밖인데 통과' }); } continue; }
      if (!ok) { cls.wrongBlock++; if (samples.wrongBlock.length < 5) samples.wrongBlock.push({ i, y, m, d }); continue; }
      const a = currentAnalysis;
      if (!Array.isArray(a.pillars) || a.pillars.filter(p => p.stem >= 0).length < 3) { cls.calendarError++; continue; }
      const sum = Object.values(a.elCount).reduce((x, y2) => x + y2, 0);
      /* 오행 합계는 본기 개수(elRaw)로 검사한다 — elCount는 지장간 가중치라 소수다 */
      const rawSum = Object.values(a.elRaw).reduce((x, y2) => x + y2, 0);
      if (sum !== a.grandTotal || rawSum < 6 || rawSum > 8) { cls.calendarError++; if (samples.calendarError.length < 5) samples.calendarError.push({ i, rawSum, sum, g: a.grandTotal }); continue; }
      let ev;
      try { ev = evaluateDayFortune(a, 2026, 12, 7); } catch (e) { cls.engineError++; if (samples.engineError.length < 5) samples.engineError.push({ i, e: String(e).slice(0, 120) }); continue; }
      if (!ev || typeof ev.score !== 'number' || ev.score < 0 || ev.score > 100 || !ev.engine) { cls.engineError++; continue; }
      cls.ok++;
    }
    const sec = Math.round((performance.now() - t0) / 100) / 10;
    return { count: count, cls: cls, sec: sec, samples: samples, pageErrors: errs.slice(-5) };
  };

  /* ── t8 화면(UI) 오류: 200명 실제 렌더 ─────────────────────────── */
  T.t8 = () => {
    let seed = 13579; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const out = { render: 0, uiError: 0, samples: [] };
    for (let i = 0; i < 200; i++) {
      const y = 1920 + Math.floor(rnd() * 100), m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28);
      try {
        const ok = setBirth(y, m, d, Math.floor(rnd() * 24), rnd() < 0.5 ? 'male' : 'female');
        if (!ok) continue;
        renderAllSections();
        const txt = (document.getElementById('coreSummaryCard') || {}).textContent || '';
        if (!txt || txt.length < 20) throw new Error('핵심 요약이 비어 있음');
        out.render++;
      } catch (e) {
        out.uiError++;
        if (out.samples.length < 5) out.samples.push({ i, y, m, d, e: String(e).slice(0, 120) });
      }
    }
    out.pageErrors = errs.slice(-5);
    return out;
  };

  T.setBirth = setBirth;
  T.errs = errs;
  return T;
})()
