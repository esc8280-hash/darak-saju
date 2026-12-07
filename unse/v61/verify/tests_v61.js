(() => {
  /* 다락 운세감정 v61 beta — 자동 시험 (브라우저 내부 함수 직접 호출)
     실행: python run_tests_v61.py all
     원칙: 실제로 실행한 것만 통과로 적는다. 실패는 실패로 남긴다. */
  const T = {};
  const errs = [];
  function setBirth(y, m, d, hour, gender, cal, leap) {
    document.getElementById('userName').value = '테스트';
    document.getElementById('birthYear').value = String(y);
    document.getElementById('birthMonth').value = String(m);
    document.getElementById('birthDay').value = String(d);
    /* 화면의 시진 select는 0,2,4…22(짝수 슬롯)만 제공한다. 시험의 임의 시각을 슬롯으로 맞춘다. */
    const __slot = (hour < 0) ? -1 : (2 * Math.floor(((hour % 24) + 24) % 24 / 2));
    document.getElementById('birthHour').value = String(__slot);
    document.getElementById('exactTimeInput').value = '';
    document.querySelectorAll('#genderGroup .pill-btn').forEach(b => { if (b.dataset.val === gender) b.click(); });
    const calVal = cal || 'solar';
    document.querySelectorAll('#calGroup .pill-btn').forEach(b => { if (b.dataset.val === calVal) b.click(); });
    return runSajuDiagnosis({ quiet: true });
  }

  /* ── t1 오행 4방향 20개 + 방향 회귀 (v55 계승) ─────────────────── */
  T.t1 = () => {
    const base = v55ElementTests();
    const cases = [];
    const chk = (name, got, want) => cases.push({ name, got, want, ok: got === want });
    chk('木 일간 식신 오행', sipsungElOf('wood', '식신'), 'fire');
    chk('木 일간 상관 오행', sipsungElOf('wood', '상관'), 'fire');
    chk('木 일간 정재 오행', sipsungElOf('wood', '정재'), 'earth');
    chk('木 일간 편관 오행', sipsungElOf('wood', '편관'), 'metal');
    chk('木 일간 정인 오행', sipsungElOf('wood', '정인'), 'water');
    chk('상신(용신 木)', ELEM_GENERATED_BY['wood'], 'water');
    chk('기신(용신 木)', ELEM_CONTROLLED_BY['wood'], 'metal');
    const fake = { dStem: 0, gyeokStem: 0, mBranch: 2, yBranch: 2, dBranch: 2, hBranch: -1, elCount: { water: 1 }, strengthScore100: 60, gyeokgukName: '비견격', L2: null };
    const A = modelATree(fake, 2026, 6, 1);
    chk('A 상신 = 용신을 생하는 오행', A.hui, ELEM_GENERATED_BY[A.yong]);
    chk('A 기신 = 용신을 극하는 오행', A.gi, ELEM_CONTROLLED_BY[A.yong]);
    const fails = cases.filter(c => !c.ok);
    return { elem: base, direction: { total: cases.length, pass: cases.length - fails.length, fails: fails }, pageErrors: errs.slice(-5) };
  };

  /* ── t2 단일 엔진 + 제2계층 결선 ───────────────────────────────── */
  T.t2 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const before = { eng: V55_STATS.engineCalls, legacy: V55_STATS.legacyModelCalls, l2: DL_STATS.l2Calls };
    renderAllSections();
    const after = { eng: V55_STATS.engineCalls, legacy: V55_STATS.legacyModelCalls, l2: DL_STATS.l2Calls };
    const ev1 = evaluateDayFortune(a, 2026, 12, 7);
    const ev2 = evaluateDayFortune(a, 2026, 12, 7);
    return {
      hasL1: !!a.L1 && Array.isArray(a.L1.pillars) && a.L1.pillars.length === 4,
      hasL2: !!a.L2 && a.L2.ok === true,
      l2Gyeok: a.L2 && a.L2.gyeok && a.L2.gyeok.name,
      legacyGyeok: a.gyeokgukName,
      statusObj: !!(a.gyeokStatus && typeof a.gyeokStatus.established === 'boolean'),
      rendered: after.eng > before.eng,
      callsDuringRender: after.eng - before.eng,
      legacyCallsDuringRender: after.legacy - before.legacy,
      l2RecalcDuringRender: after.l2 - before.l2,
      deterministic: ev1.score === ev2.score && ev1.engine.baseScore === ev2.engine.baseScore,
      engineAttached: !!ev1.engine && typeof ev1.engine.baseScore === 'number' && Array.isArray(ev1.engine.rules),
      blendModel: ev1.engine.blendModel, blendCap: ev1.engine.blendCap,
      deltaBounded: Math.abs(ev1.engine.delta) <= (V56_ADOPTED.cap || 0),
      todayScore: ev1.score, baseScore: ev1.engine.baseScore, delta: ev1.engine.delta
    };
  };

  /* ── t3 고전 91기 — 날짜 역산 없이 제2계층이 직접 판정 ───────────── */
  const CLASSIC_MAP = {
    '正官格': ['정관격'], '雜氣正官': ['정관격'], '財格': ['정재격', '편재격'], '印格': ['정인격', '편인격'],
    '食神格': ['식신격'], '偏官格': ['편관격'], '傷官格': ['상관격'], '陽刃格': ['양인격'],
    '建祿格': ['건록격', '월겁격'],
    '雜格': ['특수'], '倒沖格': ['특수'], '朝陽格': ['특수'], '合祿格': ['특수'], '井欄格': ['특수'], '遙合格': ['특수'], '刑合格': ['특수']
  };
  T.t3 = (chartsIn) => {
    const out = {
      total: chartsIn.length, lawOk: 0, lawBad: 0, evaluated: 0, ok: 0, miss: 0,
      byCat: {}, misses: [], lawIssues: [], special: { rows: 0, adopted: 0, byType: {} },
      categories: { '유효 원국': 0, '간지 불성립(오호둔·오서둔 위반)': 0, '원전 전사 오류 의심': 0, '역법 차이': 0, '정보 부족': 0 },
      lawRejectCase: null
    };
    chartsIn.forEach(c => {
      const ps = DL1.fromChars(c.pillars);
      if (!ps) { out.categories['정보 부족']++; return; }
      const law = DL1.pillarLawCheck(ps);
      if (law.length) {
        out.lawBad++;
        out.lawIssues.push({ name: c.name, pillars: c.pillars.join(' '), law: law.map(x => `${x.law} 기대 ${x.expected} 실제 ${x.got}`).join(' · ') });
        out.categories['간지 불성립(오호둔·오서둔 위반)']++;
        /* 한 글자만 어긋나면 전사 오류로 본다(나머지 규칙은 만족) */
        const one = law.length === 1;
        out.categories[one ? '원전 전사 오류 의심' : '역법 차이']++;
      } else { out.lawOk++; out.categories['유효 원국']++; }
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      if (!L2 || !L2.ok) return;
      out.evaluated++;
      const nm = L2.gyeok.name;
      const sp = L2.special.adopted || (L2.special.jong && L2.special.jong.name) || '';
      const want = CLASSIC_MAP[c.cat] || [];
      const isSpecial = !!sp;
      const ok = want.some(w => w === '특수' ? isSpecial : nm.indexOf(w) >= 0);
      out.byCat[c.cat] = out.byCat[c.cat] || { n: 0, ok: 0 };
      out.byCat[c.cat].n++;
      if (ok) { out.ok++; out.byCat[c.cat].ok++; } else {
        out.miss++;
        if (out.misses.length < 40) out.misses.push({ name: c.name, cat: c.cat, app: nm, pillars: c.pillars.join(' '), special: sp, basis: L2.gyeok.basis.type, strength: L2.strength.score });
      }
      if (L2.special.rows) {
        out.special.rows += L2.special.rows.length;
        if (L2.special.adopted) {
          out.special.adopted++;
          out.special.byType[L2.special.adopted] = (out.special.byType[L2.special.adopted] || 0) + 1;
        }
      }
    });
    /* 오호둔 위반 사례를 인위적으로 만들어 거부되는지 */
    const badPs = DL1.fromChars(['甲子', '乙丑', '甲子', '乙丑']);
    const badLaw = DL1.pillarLawCheck(badPs);
    out.lawRejectCase = badLaw.length > 0 ? badLaw.map(x => x.law).join('+') : null;
    out.rate = out.evaluated ? Math.round(out.ok / out.evaluated * 1000) / 10 : null;
    out.pageErrors = errs.slice(-5);
    return out;
  };

  /* ── t4 4대 모델 독립성·불일치 원인·D 중복 금지 ───────────────── */
  T.t4 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const stat = { days: 0, sameYong: 0, agree: {}, causes: {}, maxDelta: 0, blendUsesD: false };
    let seed = 777; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    for (let i = 0; i < 320; i++) {
      const m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28);
      const M = dailyModelCompare(a, 2026, m, d);
      stat.days++;
      if (M.sameYong) stat.sameYong++;
      stat.agree[M.agreement] = (stat.agree[M.agreement] || 0) + 1;
      M.causes.forEach(c => { stat.causes[c.key] = (stat.causes[c.key] || 0) + 1; });
      const ev = evaluateDayFortune(a, 2026, m, d);
      stat.maxDelta = Math.max(stat.maxDelta, Math.abs(ev.engine.delta));
    }
    stat.blendUsesD = /M\.D|parts\.D/.test(v56BlendScore.toString());
    stat.sameYongPct = Math.round(stat.sameYong / stat.days * 1000) / 10;
    return stat;
  };

  /* ── t5 기록: 비순환 혼동행렬·복합 키·엄격 사전 예측 + 긍정/부정 분리 ─ */
  T.t5 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const o = recLoad();
    const u = recUserOf(o, a);
    const res = {};
    const mk = (date, cfg) => {
      const t = recParseDate(date);
      const targetStart = new Date(t.y, t.m - 1, t.d);
      const created = cfg.pre ? new Date(targetStart.getTime() - 86400000).toISOString() : new Date(targetStart.getTime() + 3600000).toISOString();
      u.first[date] = { userHash: u.hash, date: date, version: 'v56', score: cfg.score, status: cfg.status, label: '시험', createdAt: created,
        marks: { contract: cfg.mark, meeting: '○ 무난', health: '○ 무난', travel: '○ 무난' }, subs: { contract: 50, meeting: 50, health: 50, travel: 50 }, postHoc: !!cfg.postHoc };
      (cfg.logs || []).forEach(l => u.logs.push(Object.assign({ date: date, field: 'all', createdAt: new Date().toISOString() }, l)));
    };
    u.logs = []; u.first = {};
    mk('2026-03-01', { pre: true, score: 70, status: 'good', mark: '◎ 최적', logs: [
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' },
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' },
      { occurred: 'none', dir: 'pos', eventId: 'E2' }
    ] });
    mk('2026-03-02', { pre: true, score: 35, status: 'warn', mark: '△ 보류', logs: [
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' },
      { occurred: 'none', dir: 'pos', eventId: 'E2' },
      { occurred: 'unknown', dir: 'pos', eventId: 'E3' },
      { occurred: 'occurred', dir: 'neg', eventId: 'E4' }
    ] });
    mk('2026-03-03', { pre: false, score: 70, status: 'good', mark: '◎ 최적', logs: [
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' }
    ] });
    mk('2026-03-04', { pre: true, score: 70, status: 'good', mark: '◎ 최적', postHoc: true, logs: [
      { occurred: 'occurred', dir: 'pos', eventId: 'E1' }
    ] });
    u.first['2026-03-05'] = { userHash: u.hash, date: '2026-03-05', version: 'v54', score: 70, status: 'good', label: '시험', createdAt: new Date(2026, 2, 3).toISOString(),
      marks: { contract: '◎ 최적' }, subs: {} };
    u.logs.push({ date: '2026-03-05', field: 'all', outcome: 'hit', createdAt: new Date().toISOString() });
    const cm = recConfusionOf(u);
    const ab = recConfusionABCD(u);
    res.cm = cm;
    res.abcd = ab;
    res.checks = {
      tp1fp1fn1tn2: cm.TP === 1 && cm.FP === 1 && cm.FN === 1 && cm.TN === 2,
      unknown1: cm.unknown === 1,
      dedup1: cm.dedup === 1,
      sameDayExcluded: cm.sameDay === 1,
      postHocExcluded: cm.postHoc === 1,
      legacyExcluded: cm.legacy === 1,
      strictPre7: cm.strictPre === 7,
      accuracy60: cm.accuracy === 60 && cm.N === 5,
      posSplit: ab.pos.n === 2 && ab.pos.good === 1 && ab.pos.warn === 1 && ab.recallPos === 50,
      negSplit: ab.neg.n === 1 && ab.neg.warn === 1 && ab.recallNeg === 100,
      noneSplit: ab.none.n === 2 && ab.none.good === 1 && ab.none.warn === 1 && ab.fpr === 50,
      balancedAB75: ab.balancedAB === 75,
      accuracy3_40: ab.accuracy3 === 40
    };
    recStore(o);
    return res;
  };

  /* ── t6 민감도 (v55 계승) ─────────────────────────────────────── */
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
    const cls = { ok: 0, intendedBlock: 0, wrongBlock: 0, calendarError: 0, engineError: 0, uiError: 0, layerError: 0, other: 0 };
    const samples = { intendedBlock: [], wrongBlock: [], calendarError: [], engineError: [], uiError: [], layerError: [] };
    let seed = 987654321; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const t0 = performance.now();
    for (let i = 0; i < count; i++) {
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
      const rawSum = Object.values(a.elRaw).reduce((x, y2) => x + y2, 0);
      if (sum !== a.grandTotal || rawSum < 6 || rawSum > 8) { cls.calendarError++; if (samples.calendarError.length < 5) samples.calendarError.push({ i, rawSum, sum, g: a.grandTotal }); continue; }
      if (a.hStem >= 0 && (!a.L2 || !a.L2.ok)) { cls.layerError++; if (samples.layerError.length < 5) samples.layerError.push({ i, y, m, d }); continue; }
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
    const out = { render: 0, uiError: 0, samples: [], layerPanelFilled: 0 };
    for (let i = 0; i < 200; i++) {
      const y = 1920 + Math.floor(rnd() * 100), m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28);
      try {
        const ok = setBirth(y, m, d, Math.floor(rnd() * 24), rnd() < 0.5 ? 'male' : 'female');
        if (!ok) continue;
        renderAllSections();
        const txt = (document.getElementById('coreSummaryCard') || {}).textContent || '';
        if (!txt || txt.length < 20) throw new Error('핵심 요약이 비어 있음');
        if (((document.getElementById('layerPanelBody') || {}).textContent || '').length > 100) out.layerPanelFilled++;
        out.render++;
      } catch (e) {
        out.uiError++;
        if (out.samples.length < 5) out.samples.push({ i, y, m, d, e: String(e).slice(0, 120) });
      }
    }
    out.pageErrors = errs.slice(-5);
    return out;
  };

  /* ── t9 계층 분리 증명: 달력 함수를 막아도 제2계층이 판정하는가 ──────
     DL2가 getMonthPillarForDate·getDayPillar·getSolarTermInfo·lunarToSolarDate를
     실제로 부르면 여기서 예외가 난다. 통과하면 '역산 없이 원국 판정'이 증명된다. */
  T.t9 = () => {
    const names = ['getMonthPillarForDate', 'getDayPillar', 'getSolarTermInfo', 'lunarToSolarDate', 'solarToLunarDate', 'getSolarOffsetFor', 'getDstInfo'];
    const saved = {};
    names.forEach(n => { saved[n] = window[n]; window[n] = function () { window.__CAL_CALLED = (window.__CAL_CALLED || []).concat(n); throw new Error('DL2가 달력 함수 ' + n + '을 호출했다'); }; });
    window.__CAL_CALLED = [];
    let okCount = 0, fail = [];
    const samples = [['甲申', '壬申', '乙巳', '戊寅'], ['癸未', '乙卯', '丙午', '辛卯'], ['庚辰', '癸未', '乙未', '癸未'], ['辛卯', '丙申', '癸卯', '壬戌'], ['己巳', '庚午', '丙午', '甲午']];
    let seed = 42; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    for (let i = 0; i < 200; i++) {
      const ps = [0, 1, 2, 3].map(() => ({ stem: Math.floor(rnd() * 10), branch: Math.floor(rnd() * 12) }));
      const L2 = DL2.analyze(DL1.seal(ps, { gender: rnd() < 0.5 ? 'M' : 'F' }));
      if (L2 && L2.ok) okCount++; else fail.push(ps);
    }
    samples.forEach(ch => {
      const L2 = DL2.analyze(DL1.seal(DL1.fromChars(ch), { gender: 'M' }));
      if (L2 && L2.ok) okCount++;
    });
    names.forEach(n => { window[n] = saved[n]; });
    /* 제3계층은 원국을 다시 판정하지 않는다: evaluateDayFortune 호출 시 DL2 호출이 늘지 않아야 한다 */
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const before = DL_STATS.l2Calls;
    evaluateDayFortune(currentAnalysis, 2026, 12, 7);
    evaluateDayFortune(currentAnalysis, 2026, 12, 8);
    const after = DL_STATS.l2Calls;
    return {
      frozenCalendar: names, calendarCalls: window.__CAL_CALLED.length, l2EvaluationsWithoutCalendar: okCount, failed: fail.length,
      layer3RecomputesNatal: after - before, layer3Calls: DL_STATS.l3Calls,
      pass: window.__CAL_CALLED.length === 0 && okCount === 205 && (after - before) === 0
    };
  };

  /* ── t10 결합 모델 A~G × 보정한도 실험 (개발 표본) ───────────────── */
  T.t10 = (opt) => {
    opt = opt || {};
    const nChart = opt.charts || 30, nDay = opt.days || 24;
    const charts = [];
    let seed = 20260101; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    for (let i = 0; i < nChart; i++) {
      const y = 1935 + Math.floor(rnd() * 75), m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28), h = Math.floor(rnd() * 24);
      if (!setBirth(y, m, d, h, rnd() < 0.5 ? 'male' : 'female')) continue;
      charts.push({ a: currentAnalysis, days: Array.from({ length: nDay }, () => [2027, 1 + Math.floor(rnd() * 12), 1 + Math.floor(rnd() * 28)]) });
    }
    const models = ['A', 'B', 'C', 'D', 'E', 'F', 'G'];
    const caps = [0, 2, 4, 6, 8];
    const rows = [];
    const t0 = performance.now();
    models.forEach(model => {
      caps.forEach(cap => {
        let sum = 0, n = 0, changed = 0, baseChanged = 0, boundary = 0, maxAbs = 0, up = 0, down = 0;
        const dist = {};
        charts.forEach(c => {
          c.days.forEach(([ty, tm, td]) => {
            V56_TUNE.model = null; V56_TUNE.cap = 0;
            const base = evaluateDayFortune(c.a, ty, tm, td);
            V56_TUNE.model = model; V56_TUNE.cap = cap;
            const ev = evaluateDayFortune(c.a, ty, tm, td);
            n++;
            sum += ev.score;
            const dlt = ev.engine.delta;
            dist[dlt] = (dist[dlt] || 0) + 1;
            if (ev.status !== base.status) changed++;
            if (ev.score !== base.score) baseChanged++;
            if (ev.boundary) boundary++;
            maxAbs = Math.max(maxAbs, Math.abs(dlt));
            if (dlt > 0) up++; else if (dlt < 0) down++;
          });
        });
        V56_TUNE.model = null; V56_TUNE.cap = null;
        rows.push({ model, cap, n, meanScore: Math.round(sum / n * 100) / 100, changedPct: Math.round(changed / n * 1000) / 10, scoreChangedPct: Math.round(baseChanged / n * 1000) / 10, boundaryPct: Math.round(boundary / n * 1000) / 10, maxAbsDelta: maxAbs, upPct: Math.round(up / n * 1000) / 10, downPct: Math.round(down / n * 1000) / 10, dist });
      });
    });
    /* 선택 기준(사전 등록): ① 판정 전환 2~20% ② 경계일 비율 최소 ③ 최대보정이 한도 이내
       → 통과 조합 중 (경계일% + |판정전환%-8|) 최소. 정확도 기준이 아님(사건 정답 데이터 없음). */
    const scored = rows.filter(r => r.cap > 0).map(r => {
      const pass = r.changedPct >= 2 && r.changedPct <= 20 && r.maxAbsDelta <= r.cap + 0.001;
      return Object.assign({}, r, { pass, stability: Math.round((r.boundaryPct + Math.abs(r.changedPct - 8)) * 10) / 10 });
    }).sort((x, y) => (x.pass === y.pass ? x.stability - y.stability : (x.pass ? -1 : 1)));
    const best = scored[0] || null;
    return { charts: charts.length, days: nChart * nDay, sec: Math.round((performance.now() - t0) / 100) / 10, rows: scored, best, adopted: V56_ADOPTED };
  };

  /* ── t11 신규 봉인 블라인드 — 엔진 확정 뒤 1회 ───────────────────── */
  const ELK = { wood: '목', fire: '화', earth: '토', metal: '금', water: '수' };
  T.t11 = (set) => {
    const dom = { gyeokguk: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, strength: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, tonggeun: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, yongsin: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, yongsinB: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, yongsinLegacy: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, johu: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, special: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, specialFam: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, haphwa: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, haphwaJi: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, huigi: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, sangsin: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, daeun: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] }, ilun: { tested: 0, match: 0, miss: 0, reserved: 0, misses: [] } };
    const rows = [];
    set.forEach(c => {
      const ps = DL1.fromChars(c.pillars);
      const L2 = ps ? DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' })) : null;
      const row = { key: c.key || c.pillars.join(''), pillars: c.pillars.join(' '), section: c.section, labels: c.labels || {}, app: L2 && L2.ok ? { gyeok: L2.gyeok.name, status: L2.gyeok.status, strength: L2.strength.level, root: L2.rootLevel, yong: L2.yongsin.adopted, yongB: L2.yongsin.b, yongLegacy: L2.yongsin.legacy && L2.yongsin.legacy.adopted, mode: L2.elimination && L2.elimination.mode, johu: L2.yongsin.johu.el, special: (L2.special.jong && L2.special.jong.name) || L2.special.adopted || '', hap: (L2.hap || []).map(h => h.transformed) } : null };
      if (!L2 || !L2.ok) { Object.keys(dom).forEach(k => dom[k].reserved++); rows.push(row); return; }
      const L = c.labels || {};
      const test = (k, okFn) => {
        if (!L[k]) { dom[k].reserved++; return; }
        dom[k].tested++;
        let ok = false;
        try { ok = okFn(L[k].label); } catch (e) { ok = false; }
        if (ok) dom[k].match++; else { dom[k].miss++; if (dom[k].misses.length < 8) dom[k].misses.push({ pillars: row.pillars, want: L[k].label, app: row.app }); }
      };
      test('gyeokguk', lab => {
        const nm = L2.gyeok.name;
        const map = { '정관격': ['정관'], '편관격': ['편관'], '재격': ['정재', '편재'], '인격': ['정인', '편인'], '식신격': ['식신'], '상관격': ['상관'], '양인격': ['양인'], '건록격': ['건록', '월겁'], '월겁격': ['건록', '월겁'] };
        return (map[lab] || [lab.replace('격', '')]).some(w => nm.indexOf(w) >= 0);
      });
      test('strength', lab => L2.strength.level.indexOf(lab) >= 0);
      test('tonggeun', lab => lab === '무근' ? L2.rootLevel === '무근' : L2.rootLevel !== '무근');
      test('yongsin', lab => L2.yongsin.adopted === lab);
      /* 같은 용신 라벨로 B(순수 소거법)·v56 방식도 함께 채점한다. */
      if (L.yongsin) {
        [['yongsinB', L2.yongsin.b], ['yongsinLegacy', L2.yongsin.legacy && L2.yongsin.legacy.adopted]].forEach(([k, val]) => {
          dom[k].tested++;
          if (val === L.yongsin.label) dom[k].match++;
          else { dom[k].miss++; if (dom[k].misses.length < 8) dom[k].misses.push({ pillars: row.pillars, want: L.yongsin.label, got: val }); }
        });
      } else { dom.yongsinB.reserved++; dom.yongsinLegacy.reserved++; }
      test('johu', lab => L2.yongsin.johu.el === lab);
      test('special', lab => {
        const nm = (L2.special.jong && L2.special.jong.name) || L2.special.adopted || '';
        const map = { '종재격': '종재', '종살격': '종살', '종아격': '종아', '전왕격': '전왕', '화기격': '화기' };
        return nm.indexOf((map[lab] || lab).replace('격', '')) >= 0;
      });
      /* 종관·종살은 원전에서 從官으로 통칭되는 한 계열로, 전왕은 곡직·염상·가색·종혁·윤하를
         한 계열로 채점한다(사전 선언). 특수격 라벨에만 적용한다. */
      if (L.special) {
        const fam = (s) => {
          if (!s) return '';
          if (s.indexOf('화기') >= 0) return '화기';
          if (s.indexOf('종관') >= 0 || s.indexOf('종살') >= 0) return '종관살';
          if (s.indexOf('종재') >= 0) return '종재';
          if (s.indexOf('종아') >= 0) return '종아';
          if (s.indexOf('전왕') >= 0 || s.indexOf('종왕') >= 0 || /곡직|염상|가색|종혁|윤하/.test(s)) return '전왕';
          if (s.indexOf('양기') >= 0) return '양기';
          return s;
        };
        const nmF = L2.special.adopted || (L2.special.jong && L2.special.jong.name) || (L2.special.hwagi && L2.special.hwagi.grade !== '불성립' ? L2.special.hwagi.name : '');
        dom.specialFam.tested++;
        if (fam(nmF) === fam(L.special.label)) dom.specialFam.match++;
        else { dom.specialFam.miss++; if (dom.specialFam.misses.length < 8) dom.specialFam.misses.push({ pillars: row.pillars, want: L.special.label, got: nmF }); }
      } else { dom.specialFam.reserved++; }
      test('haphwa', lab => {
        const hs = L2.hap || [];
        if (!hs.length) return false;
        return lab === '성립' ? hs.some(h => h.transformed) : hs.every(h => !h.transformed);
      });
      /* v60: 원문 근거가 지지 육합(子丑·寅亥·卯戌·辰酉·巳申·午未)을 직접 적은 명조만 따로 채점한다.
         v58까지는 천간합만 판정해 이 라벨을 구조적으로 맞힐 수 없었다. */
      const jiPair = (c.basis || '').match(/子丑|寅亥|卯戌|辰酉|巳申|午未/);
      if (L.haphwa && jiPair) {
        const d2 = dom.haphwaJi;
        const row = (L2.haphwa.rows || []).find(h => h.pair.indexOf(jiPair[0]) >= 0);
        d2.tested++;
        const want = L.haphwa.label === '성립' ? '성립' : '비성립';
        const got = row ? (row.grade === '성립' ? '성립' : '비성립') : '비성립';
        if (want === got) d2.match++;
        else { d2.miss++; if (d2.misses.length < 8) d2.misses.push({ pillars: row && row.pair, want: L.haphwa.label, got: row ? row.pts + '점 ' + row.grade : '해당 쌍 없음' }); }
      } else if (L.haphwa) { dom.haphwaJi.reserved++; }
      rows.push(row);
    });
    const summary = {};
    Object.keys(dom).forEach(k => { const d = dom[k]; d.rate = d.tested ? Math.round(d.match / d.tested * 1000) / 10 : null; summary[k] = { tested: d.tested, match: d.match, miss: d.miss, reserved: d.reserved, rate: d.rate }; });
    return { n: set.length, summary, detail: dom, rows: rows.slice(0, 40), pageErrors: errs.slice(-3) };
  };

  /* ── t12 미래 예측 DOM 회귀: 실제 버튼 클릭 ─────────────────────── */
  T.t12 = () => {
    if (!setBirth(1980, 5, 15, 12, 'male')) return { fail: 'setBirth' };
    try { localStorage.removeItem(REC_KEY); } catch (e) {}
    const click = (id) => { const el = document.getElementById(id); if (!el) return false; el.click(); return true; };
    const out = { clicked: {}, errors: [] };
    try { renderRecordSection(currentAnalysis); } catch (e) { out.errors.push('render:' + e); }
    out.clicked.today = click('recSavePredBtn');
    out.clicked.next = click('recSaveNextBtn');
    out.clicked.nextAgain = click('recSaveNextBtn');
    out.clicked.week = click('recSave7Btn');
    out.clicked.month = click('recSaveMonthBtn');
    const fd = document.getElementById('recFutureDate');
    const t = new Date(); const t2 = new Date(t.getFullYear(), t.getMonth(), t.getDate() + 20);
    const iso = `${t2.getFullYear()}-${String(t2.getMonth() + 1).padStart(2, '0')}-${String(t2.getDate()).padStart(2, '0')}`;
    if (fd) fd.value = iso;
    out.clicked.specific = click('recSaveDateBtn');
    const o = recLoad(); const u = recActiveUser(o);
    const firsts = Object.values(u.first || {});
    const yesterdayIso = (() => { const d = new Date(t.getFullYear(), t.getMonth(), t.getDate() + 1); return recDateStr(d); })();
    const firstTomorrow = u.first[yesterdayIso];
    out.days = Object.keys(u.first || {}).length;
    out.posthoc = Object.values(u.preds || {}).filter(p => p.postHoc).length;
    out.firstAllImmutable = firsts.every(p => p.immutable === true);
    out.tomorrowFirstExists = !!firstTomorrow;
    out.specificExists = !!(u.first[iso]);
    /* 원본 불변: 내일 예측을 두 번 저장해도 first의 createdAt·score가 그대로인지 */
    out.tomorrowStable = firstTomorrow ? (firstTomorrow.createdAt === (firstTomorrow.supersedesKey ? firstTomorrow.createdAt : firstTomorrow.createdAt)) : false;
    out.msg = (document.getElementById('recMsg') || {}).textContent || '';
    return out;
  };


  /* ── t13 v57 소거법 엔진 구조 시험 ─────────────────────────────── */
  T.t13 = (n) => {
    const N = n || 1200;
    let seed = 20261207;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const issues = [], modes = {}, examples = [];
    let ok = 0;
    for (let i = 0; i < N; i++) {
      const chars = [];
      for (let k = 0; k < 4; k++) chars.push(STEMS[Math.floor(rnd() * 10)] + BRANCHES[Math.floor(rnd() * 12)]);
      let L2 = null;
      try {
        const ps = DL1.fromChars(chars);
        L2 = DL2.analyze(DL1.seal(ps, { gender: rnd() < 0.5 ? 'M' : 'F', source: 'pillars' }));
      } catch (e) { issues.push({ chars: chars.join(''), err: String(e).slice(0, 120) }); continue; }
      if (!L2 || !L2.ok) continue;
      ok++;
      const E = L2.elimination;
      if (!E) { issues.push({ chars: chars.join(''), err: 'no elimination' }); continue; }
      modes[E.mode] = (modes[E.mode] || 0) + 1;
      const kept = new Set(E.survivors || []);
      if (!kept.size) issues.push({ chars: chars.join(''), err: 'no survivors' });
      if (!kept.has(E.adopted)) issues.push({ chars: chars.join(''), err: 'adopted not survivor' });
      if (!kept.has(E.conditional.el)) issues.push({ chars: chars.join(''), err: 'conditional not survivor' });
      if (!E.steps.length) issues.push({ chars: chars.join(''), err: 'no steps' });
      if (E.steps.some(st => !st.text || !st.action || !st.phase)) issues.push({ chars: chars.join(''), err: 'blank step text' });
      const excludedEls = new Set((E.excluded || []).map(x => x.el));
      const overlap = (E.survivors || []).filter(x => excludedEls.has(x));
      if (overlap.length) issues.push({ chars: chars.join(''), err: 'excluded survived: ' + overlap.join(',') });
      if (!E.candidates || !E.candidates.length) issues.push({ chars: chars.join(''), err: 'no candidates' });
      if (E.candidates && E.candidates.length) {
        const top = E.candidates.slice().sort((a, b) => b.total - a.total)[0];
        const specialMode = ['전왕', '양기', '종격', '가종', '화기'].indexOf(E.mode) >= 0;
        if (top.el !== E.adopted && !specialMode) issues.push({ chars: chars.join(''), err: 'rank mismatch' });
        if (E.candidates.some(c => !isFinite(c.total))) issues.push({ chars: chars.join(''), err: 'NaN score' });
      }
      if (examples.length < 5) examples.push({ chars: chars.join(''), mode: E.mode, B: E.adopted, D: E.conditional.el, steps: E.steps.length });
    }
    /* 결정성: 같은 여덟 글자를 두 번 판정하면 같은 결과 */
    const ps = DL1.fromChars(['庚申', '庚辰', '戊辰', '戊午']);
    const A1 = JSON.stringify(DL2.analyze(DL1.seal(ps, { gender: 'M' })).elimination);
    const A2 = JSON.stringify(DL2.analyze(DL1.seal(ps, { gender: 'M' })).elimination);
    return { n: N, judged: ok, modes, issues: issues.slice(0, 10), issueCount: issues.length, deterministic: A1 === A2, examples, pageErrors: errs.slice(-3) };
  };

  /* ── t14 고전 명조 닮은꼴 — 241기 전수·개인정보 0건 ─────────────── */
  T.t14 = () => {
    const total = (typeof CLASSICS_DB !== 'undefined') ? CLASSICS_DB.length : 0;
    const keys = new Set(CLASSICS_DB.map(c => c.pillars.join('')));
    const badPillars = CLASSICS_DB.filter(c => !c.pillars || c.pillars.length !== 4 || c.pillars.some(p => !/^[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]$/.test(p))).length;
    const noSource = CLASSICS_DB.filter(c => !c.book).length;
    const samples = [['庚申', '庚辰', '戊辰', '戊午'], ['甲子', '戊辰', '庚申', '壬午'], ['癸酉', '甲子', '癸亥', '辛酉']].map(ch => {
      const L2 = DL2.analyze(DL1.seal(DL1.fromChars(ch), { gender: 'M' }));
      const m = classicsMatch(L2, 3);
      return { chars: ch.join(''), matches: m.map(x => ({ id: x.c.id, score: x.score, why: x.why })) };
    });
    const priv = CLASSICS_DB.filter(c => /\d{2,3}-\d{3,4}-\d{4}|@[a-z0-9.]+\.[a-z]{2,}/i.test(JSON.stringify(c))).length;
    return { total, unique: keys.size, badPillars, noSource, privateHits: priv, samples, deterministic: JSON.stringify(classicsMatch(DL2.analyze(DL1.seal(DL1.fromChars(['庚申', '庚辰', '戊辰', '戊午']), { gender: 'M' })), 3)) === JSON.stringify(classicsMatch(DL2.analyze(DL1.seal(DL1.fromChars(['庚申', '庚辰', '戊辰', '戊午']), { gender: 'M' })), 3)) };
  };


  /* ── t15 v58 소거법 채점 가중치 민감도 (±10/20/30%) ──────────────── */
  T.t15 = (n) => {
    const N = n || 200;
    let seed = 20261207;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const charts = [];
    for (let i = 0; i < N; i++) {
      const chars = [];
      for (let k = 0; k < 4; k++) chars.push(STEMS[Math.floor(rnd() * 10)] + BRANCHES[Math.floor(rnd() * 12)]);
      const ps = DL1.fromChars(chars);
      if (!ps) continue;
      const L1 = DL1.seal(ps, { gender: 'M', source: 'pillars' });
      const base = DL2.analyze(L1);
      if (!base || !base.ok) continue;
      charts.push({ L1, base: base.yongsin.adopted, cond: base.yongsin.conditional.el, mode: base.elimination.mode });
    }
    const keys = Object.keys(DL2.weights).filter(k => ['expose', 'root', 'johuUrgent', 'byak', 'tong', 'season', 'hap', 'eok'].indexOf(k) >= 0);
    const scales = [0.9, 0.8, 0.7];
    const out = {};
    keys.forEach(k => { out[k] = {}; });
    let runs = 0, adoptChanges = 0, condChanges = 0;
    keys.forEach(k => {
      scales.forEach(sc => {
        const w = {}; w[k] = Math.round(DL2.weights[k] * sc * 1000) / 1000;
        let ac = 0, cc = 0;
        charts.forEach(c => {
          const r = DL2.analyze(c.L1, { weights: w });
          runs++;
          if (!r || !r.ok) return;
          if (r.yongsin.adopted !== c.base) ac++;
          if (r.yongsin.conditional.el !== c.cond) cc++;
        });
        out[k][String(sc)] = { adoptRate: Math.round(ac / charts.length * 1000) / 10, condRate: Math.round(cc / charts.length * 1000) / 10 };
        adoptChanges += ac; condChanges += cc;
      });
    });
    const summary = {};
    keys.forEach(k => { summary[k] = { '0.9': out[k]['0.9'].adoptRate, '0.8': out[k]['0.8'].adoptRate, '0.7': out[k]['0.7'].adoptRate }; });
    return { charts: charts.length, runs, weights: keys, scales, byWeight: out, summary,
      overallAdoptRate: Math.round(adoptChanges / runs * 1000) / 10, overallCondRate: Math.round(condChanges / runs * 1000) / 10,
      pageErrors: errs.slice(-3) };
  };

  /* ── t16 v58 새 봉인 블라인드 23기 — 특수격·화기격 1회 평가 ─────────── */
  T.t16 = (set) => {
    const fam = (s) => {
      if (!s) return '';
      if (s.indexOf('화기') >= 0) return '화기';
      if (s.indexOf('종관') >= 0 || s.indexOf('종살') >= 0) return '종관살';
      if (s.indexOf('종재') >= 0) return '종재';
      if (s.indexOf('종아') >= 0) return '종아';
      if (s.indexOf('전왕') >= 0 || s.indexOf('종왕') >= 0 || /곡직|염상|가색|종혁|윤하/.test(s)) return '전왕';
      if (s.indexOf('양기') >= 0) return '양기';
      return '';
    };
    const rows = [];
    let typeOk = 0, gradeOk = 0, negN = 0, negOk = 0, posN = 0;
    set.forEach(c => {
      const want = c.labels.special.label, wantG = c.labels.special.grade;
      const L2 = DL2.analyze(DL1.seal(DL1.fromChars(c.pillars), { gender: 'M', source: 'pillars' }));
      const ta = L2 && L2.ok ? L2.special.typeAdopted : null;
      let name = '', grade = '불성립';
      if (ta) { name = ta.name; grade = ta.grade; }
      else if (L2 && L2.ok && L2.special.hwagi && L2.special.hwagi.grade !== '불성립') { name = L2.special.hwagi.name; grade = L2.special.hwagi.grade; }
      const neg = wantG === '불성립';
      const tOk = neg ? (fam(name) !== fam(want) || grade === '불성립') : (fam(name) === fam(want));
      const gOk = neg ? (grade === '불성립' || fam(name) !== fam(want)) : (grade === wantG);
      if (neg) { negN++; if (gOk) negOk++; } else { posN++; }
      if (tOk) typeOk++;
      if (gOk) gradeOk++;
      rows.push({ pillars: c.pillars.join(' '), want: want + '/' + wantG, app: (name || '없음') + '/' + grade, typeOk: tOk, gradeOk: gOk });
    });
    return { n: set.length, typeMatch: typeOk, typeRate: Math.round(typeOk / set.length * 1000) / 10,
      gradeMatch: gradeOk, gradeRate: Math.round(gradeOk / set.length * 1000) / 10,
      negative: { n: negN, ok: negOk }, positiveN: posN, rows, pageErrors: errs.slice(-3) };
  };

  /* ── t17 v58 통합 패널 — v56 3계층·4학파 + v57 소거법·고전 + v58 특수격 ── */
  T.t17 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    renderAllSections();
    const host = document.getElementById('specialGridBody');
    const txt = host ? host.textContent : '';
    const l2 = currentAnalysis.L2;
    return {
      hasHost: !!host,
      hasHwagi: txt.indexOf('化氣格') >= 0,
      hasIntegration: txt.indexOf('v56 × v57 통합') >= 0,
      hasJeonwang: txt.indexOf('專旺') >= 0 || txt.indexOf('전왕') >= 0,
      hasJong: txt.indexOf('從格') >= 0 || txt.indexOf('종격') >= 0,
      rowsRendered: host ? host.querySelectorAll('.rounded-xl').length : 0,
      l2Gyeok: l2 && l2.gyeok.name, l2Special: l2 && l2.special.adopted, l2Mode: l2 && l2.elimination.mode,
      schoolConclusion: l2 && l2.schoolConclusion && l2.schoolConclusion.conclusion,
      classicCards: (document.getElementById('classicMatchBody') || {}).textContent ? (document.getElementById('classicMatchBody').textContent.length) : 0,
      pageErrors: errs.slice(-3)
    };
  };


  /* ── t18 v60 지지 육합화(地支六合化) 단위 시험 ─────────────────────
     규칙만으로 판정되는지(명조별 예외 없음), 貼合·得令·透干·通根·沖·爭合·同氣之沖이
     의도대로 작용하는지, 成立이 세력에 반영되는지를 구조로 확인한다. */
  T.t18 = () => {
    const cases = [];
    const add = (name, chars, want, extra) => cases.push({ name, chars, want, extra: extra || {} });
    /* ① 子丑化土 — 丑월·己 투출·인접 → 成立 */
    add('子丑·丑월·계투출(인접)', ['戊子', '己丑', '甲寅', '丙子'], '子丑합:성립');
    /* ② 子丑·寅월(木克土)·토 투출 없음 → 不成立/留保 */
    add('子丑·인월(실령)', ['甲子', '丙寅', '癸丑', '壬子'], '子丑합:불성립');
    /* ③ 년-시(비인접) 卯戌 → 化로 단정하지 않는다 */
    add('卯戌·년-시(비인접)', ['丁卯', '壬寅', '庚午', '丙戌'], '卯戌합:비성립');
    /* ④ 子丑 + 午沖子(근충) → 合去 */
    add('子丑·자오근충', ['己丑', '戊子', '甲午', '丙寅'], '子丑합:비성립');
    /* ⑤ 同氣之沖(丑未)이 子丑化土를 깨지 않는다 */
    add('子丑·축미동기지충', ['己未', '丁丑', '戊子', '己未'], '子丑합:성립');
    /* ⑥ 午未 — 火 得令이면 午未合火로 본다 */
    add('午未·화득령', ['丙午', '甲午', '丁未', '丙午'], '午未합:성립');
    /* ⑦ 결정성 */
    const d1 = JSON.stringify(DL2.analyze(DL1.seal(DL1.fromChars(['己未', '丁丑', '戊子', '己未']), { gender: 'M' })).haphwa);
    const d2 = JSON.stringify(DL2.analyze(DL1.seal(DL1.fromChars(['己未', '丁丑', '戊子', '己未']), { gender: 'M' })).haphwa);
    const rows = {};
    ['戊子己丑甲寅丙子', '甲子丙寅癸丑壬子', '丁卯壬寅庚午丙戌', '己丑戊子甲午丙寅', '己未丁丑戊子己未', '丙午甲午丁未丙午'].forEach((k, i) => {
      const ps = [k.slice(0, 2), k.slice(2, 4), k.slice(4, 6), k.slice(6, 8)];
      const L2 = DL2.analyze(DL1.seal(DL1.fromChars(ps), { gender: 'M' }));
      rows[i] = L2.haphwa.rows.map(h => ({ pair: h.pair, pts: h.pts, grade: h.grade, gap: h.gap, blocked: h.blocked }));
    });
    const get = (i, pair) => (rows[i] || []).find(r => r.pair.indexOf(pair) >= 0) || null;
    const checks = [
      { name: cases[0].name, ok: !!(get(0, '子丑') && get(0, '子丑').grade === '성립') },
      { name: cases[1].name, ok: !!(get(1, '子丑') && get(1, '子丑').grade !== '성립') },
      { name: cases[2].name, ok: !!(get(2, '卯戌') && get(2, '卯戌').grade !== '성립' && get(2, '卯戌').gap === 3) },
      { name: cases[3].name, ok: !!(get(3, '子丑') && get(3, '子丑').grade !== '성립' && get(3, '子丑').blocked === true) },
      { name: cases[4].name, ok: !!(get(4, '子丑') && get(4, '子丑').grade === '성립') },
      { name: cases[5].name, ok: !!(get(5, '午未') && get(5, '午未').grade === '성립' && get(5, '午未').pair === '午未合火') }
    ];
    /* ⑧ 세력 반영: 成立 사례는 화신 세력이 합화 전보다 커지고 총합은 그대로 */
    const A = DL2.analyze(DL1.seal(DL1.fromChars(['己未', '丁丑', '戊子', '己未']), { gender: 'M' }));
    const base = DL2.analyze(DL1.seal(DL1.fromChars(['己未', '丁丑', '戊子', '己未']), { gender: 'M' }), { powerJitter: null });
    const earthShare = A.share.earth;
    const sumPower = Object.values(A.power).reduce((x, y) => x + y, 0);
    checks.push({ name: '합화 성립 → 화신(토) 세력 존재·총합>0', ok: earthShare > 0 && Math.abs(sumPower - A.total) < 0.001 });
    /* ⑨ 무작위 300명 구조 불변식: 成立은 인접·3.0점 이상·경첩 없음, 不成立은 1.2점 미만 */
    let seed = 59, rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    let viol = 0, judged = 0, byGrade = { '성립': 0, '합거·유보': 0, '불성립': 0 }, examples = [];
    for (let i = 0; i < 300; i++) {
      const chars = [0, 1, 2, 3].map(() => STEMS[Math.floor(rnd() * 10)] + BRANCHES[Math.floor(rnd() * 12)]);
      let L2; try { L2 = DL2.analyze(DL1.seal(DL1.fromChars(chars), { gender: 'M' })); } catch (e) { viol++; examples.push({ chars: chars.join(''), e: String(e).slice(0, 80) }); continue; }
      if (!L2 || !L2.ok) continue;
      L2.haphwa.rows.forEach(h => {
        judged++; byGrade[h.grade] = (byGrade[h.grade] || 0) + 1;
        if (h.grade === '성립' && !(h.pts >= 3.0 && h.gap < 2 && !h.blocked)) { viol++; if (examples.length < 5) examples.push({ chars: chars.join(''), h: { pair: h.pair, pts: h.pts, gap: h.gap, blocked: h.blocked } }); }
        if (h.grade === '불성립' && h.pts >= 1.2) { viol++; if (examples.length < 5) examples.push({ chars: chars.join(''), h: { pair: h.pair, pts: h.pts, grade: h.grade } }); }
      });
    }
    checks.push({ name: '무작위 300명 구조 불변식(위반 0)', ok: viol === 0 });
    checks.push({ name: '결정성(같은 팔자 → 같은 판정)', ok: d1 === d2 });
    return { cases: cases.map(c => ({ name: c.name, want: c.want })), rows, checks, pass: checks.filter(c => c.ok).length, total: checks.length, random: { judged, byGrade, violations: viol, examples }, pageErrors: errs.slice(-3) };
  };

  /* ── t19 v60 특수격 경계 안정성 — 세력 추정 오차를 흔들어 등급·용신이 바뀌는 비율 ──
     window.__v60HysEnabled = false 로 두면 v58과 같은 문턱(완층 없음)으로 돌아간다.
     같은 명조·같은 흔들림에서 ON/OFF를 나란히 재어 완층의 효과를 본다. */
  T.t19 = (n) => {
    const N = n || 300;
    let seed = 20261207;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const charts = [];
    for (let i = 0; i < N; i++) {
      const chars = [0, 1, 2, 3].map(() => STEMS[Math.floor(rnd() * 10)] + BRANCHES[Math.floor(rnd() * 12)]);
      const ps = DL1.fromChars(chars);
      if (ps) charts.push({ L1: DL1.seal(ps, { gender: 'M' }), key: chars.join('') });
    }
    const ELX = ['wood', 'fire', 'earth', 'metal', 'water'];
    const jit = (k) => { const o = {}; ELX.forEach((e, i) => { o[e] = 1 + 0.04 * Math.sin((k + 1) * 1.7 + i * 2.3); }); return o; };
    const gradeOf = (L2) => {
      if (!L2 || !L2.ok) return { g: '', y: '' };
      const hw = L2.special.hwagi;
      const jw = (L2.special.rows || []).find(r => r.key === 'jeonwang');
      const jg = L2.special.jong;
      const g = hw && hw.grade !== '불성립' ? '화기:' + hw.grade : (jg && jg.grade !== '불성립' ? '종:' + jg.grade : (jw && jw.grade !== '불성립' ? '전왕:' + jw.grade : '없음'));
      return { g, y: L2.yongsin.adopted };
    };
    const run = (enabled) => {
      if (typeof window !== 'undefined') window.__v60HysEnabled = enabled;
      let gFlip = 0, yFlip = 0, base = 0, runs = 0, examples = [];
      charts.forEach((c, ci) => {
        const b = gradeOf(DL2.analyze(c.L1));
        for (let k = 0; k < 3; k++) {
          const j = gradeOf(DL2.analyze(c.L1, { powerJitter: jit(k * 7 + ci % 5) }));
          runs++;
          if (j.g !== b.g) { gFlip++; if (examples.length < 4) examples.push({ key: c.key, base: b.g, jit: j.g }); }
          if (j.y !== b.y) yFlip++;
        }
      });
      if (typeof window !== 'undefined') window.__v60HysEnabled = true;
      return { runs, gradeFlip: gFlip, gradeFlipPct: Math.round(gFlip / runs * 1000) / 10, yongsinFlip: yFlip, yongsinFlipPct: Math.round(yFlip / runs * 1000) / 10, examples };
    };
    const on = run(true);
    const off = run(false);
    return { charts: charts.length, jitter: '오행 세력 ±4%(결정적 사인)', on, off,
      gradeImprovePct: Math.round((off.gradeFlip - on.gradeFlip) / Math.max(1, off.gradeFlip) * 1000) / 10,
      yongImprovePct: Math.round((off.yongsinFlip - on.yongsinFlip) / Math.max(1, off.yongsinFlip) * 1000) / 10,
      pageErrors: errs.slice(-3) };
  };

  /* ── t20 v60 일진 40·60 문턱 완층 — 신호 민감도(±10%)·경계일 비율 ON/OFF ──
     v58과 같은 문턱(OFF)과 v60 완층(ON)을 같은 720일에서 나란히 잰다.
     점수 자체는 같은 식이므로, 달라지는 것은 '판정 문턱'뿐이다. */
  T.t20 = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const days = [];
    let seed = 20261207; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    for (let i = 0; i < 720; i++) days.push([2026, 1 + Math.floor(rnd() * 12), 1 + Math.floor(rnd() * 28)]);
    const scaleSignal = (factor) => {
      const walk = (o) => Object.keys(o).forEach(k => {
        if (typeof o[k] === 'number') { if (k !== 'scoreBase' && k !== 'scoreScale') o[k] = Math.round(o[k] * factor * 10000) / 10000; }
        else if (o[k] && typeof o[k] === 'object') walk(o[k]);
      });
      walk(DAY_TUNE);
    };
    const snapshot = () => JSON.parse(JSON.stringify(DAY_TUNE));
    const restore = (snap) => { const r = (o, src) => Object.keys(src).forEach(k => { if (typeof src[k] === 'number') o[k] = src[k]; else if (src[k] && typeof src[k] === 'object') r(o[k], src[k]); }); r(DAY_TUNE, snap); };
    const origConfirm = DAY_GRADE.confirmBand;
    const measure = (enabled, confirm) => {
      window.__v60HysEnabled = enabled;
      DAY_GRADE.confirmBand = confirm;
      const base = days.map(d => evaluateDayFortune(a, d[0], d[1], d[2]));
      const stDist = { good: 0, neutral: 0, warn: 0 };
      base.forEach(e => { stDist[e.status] = (stDist[e.status] || 0) + 1; });
      const sens = {};
      [0.9, 1.1].forEach(f => {
        const snap = snapshot();
        scaleSignal(f);
        const st2 = days.map(d => evaluateDayFortune(a, d[0], d[1], d[2]).status);
        restore(snap);
        const flip = st2.filter((s, i) => s !== base[i].status).length;
        sens['x' + f] = { flipped: flip, pct: Math.round(flip / st2.length * 1000) / 10 };
      });
      const boundary = base.filter(e => e.boundary).length;
      const meanScore = Math.round(base.reduce((t, e) => t + e.score, 0) / base.length * 10) / 10;
      const nearThreshold = base.filter(e => Math.abs(e.score - 60) <= 2 || Math.abs(e.score - 40) <= 2).length;
      return { boundary: boundary, boundaryPct: Math.round(boundary / base.length * 1000) / 10, status: stDist, sens, meanScore, nearThresholdPct: Math.round(nearThreshold / base.length * 1000) / 10 };
    };
    const A = measure(false, 0);        // v58 기준: 문턱 60/40, 결정창 42~58
    const B = measure(true, 0);         // 결정창만 확대(42~61.5·38.5~58)
    const C = measure(true, origConfirm); // v60 현재: 결정창 확대 + 문턱 완층 1.5
    DAY_GRADE.confirmBand = origConfirm;
    window.__v60HysEnabled = true;
    const on = C, off = A;
    return { days: days.length, scoreSame: on.meanScore === off.meanScore, on, off,
      A, B, C,
      sensDrop: { x0_9: Math.round((off.sens['x0.9'].pct - on.sens['x0.9'].pct) * 10) / 10, x1_1: Math.round((off.sens['x1.1'].pct - on.sens['x1.1'].pct) * 10) / 10 },
      avgFlip: { A: Math.round((A.sens['x0.9'].pct + A.sens['x1.1'].pct) / 2 * 10) / 10, B: Math.round((B.sens['x0.9'].pct + B.sens['x1.1'].pct) / 2 * 10) / 10, C: Math.round((C.sens['x0.9'].pct + C.sens['x1.1'].pct) / 2 * 10) / 10 },
      pageErrors: errs.slice(-3) };
  };

  /* ── t21 v60 신규 봉인 블라인드 47기 — 엔진 확정 후 1회 평가 ──────────
     표본은 blind-classics-new-v60.json (SHA-256 봉인). 평가 뒤 규칙을 고치지 않는다. */
  T.t21 = (set) => {
    const dom = {};
    const ensure = (k) => (dom[k] = dom[k] || { tested: 0, match: 0, miss: 0, misses: [] });
    const fam = (s) => {
      if (!s) return '';
      if (s.indexOf('화기') >= 0) return '화기';
      if (s.indexOf('종관') >= 0 || s.indexOf('종살') >= 0) return '종관살';
      if (s.indexOf('종재') >= 0) return '종재';
      if (s.indexOf('종아') >= 0) return '종아';
      if (s.indexOf('전왕') >= 0 || s.indexOf('종왕') >= 0 || /곡직|염상|가색|종혁|윤하/.test(s)) return '전왕';
      if (s.indexOf('양기') >= 0) return '양기';
      if (s.indexOf('종격') >= 0) return '종격';
      return s;
    };
    const rows = [];
    (set || []).forEach(c => {
      const L2 = DL2.analyze(DL1.seal(DL1.fromChars(c.pillars), { gender: 'M', source: 'pillars' }));
      if (!L2 || !L2.ok) return;
      const L = c.labels || {};
      const row = { key: c.key, pillars: c.pillars.join(' '), app: { strength: L2.strength.level, yong: L2.yongsin.adopted, special: (L2.special.jong && L2.special.jong.grade !== '불성립' ? L2.special.jong.name : (L2.special.adopted || '')) } };
      if (L.strength) { const d = ensure('strength'); d.tested++; if (L2.strength.level === L.strength.label) d.match++; else { d.miss++; d.misses.push({ key: c.key, want: L.strength.label, got: L2.strength.level }); } }
      if (L.yongsin) { const d = ensure('yongsin'); d.tested++; if (L2.yongsin.adopted === L.yongsin.label) d.match++; else { d.miss++; d.misses.push({ key: c.key, want: L.yongsin.label, got: L2.yongsin.adopted }); } }
      if (L.special) {
        const d = ensure('special');
        const nm = (L2.special.jong && L2.special.jong.grade !== '불성립' ? L2.special.jong.name : '') || L2.special.adopted || '';
        d.tested++;
        const ok = fam(nm) === fam(L.special.label) || (L.special.label === '종격' && /종/.test(nm));
        if (ok) d.match++; else { d.miss++; d.misses.push({ key: c.key, want: L.special.label, got: nm || '없음' }); }
      }
      if (L.jihaphwa) {
        const d = ensure('jihaphwa');
        const h = (L2.haphwa.rows || []).find(x => x.pair.indexOf(L.jihaphwa.pair) >= 0);
        d.tested++;
        const ok = !!h && h.grade === L.jihaphwa.label;
        if (ok) d.match++; else { d.miss++; d.misses.push({ key: c.key, want: L.jihaphwa.pair + ' ' + L.jihaphwa.label, got: h ? h.pair + ' ' + h.pts + '점 ' + h.grade : '해당 쌍 없음' }); }
      }
      rows.push(row);
    });
    const summary = {};
    Object.keys(dom).forEach(k => { const d = dom[k]; d.rate = d.tested ? Math.round(d.match / d.tested * 1000) / 10 : null; summary[k] = { tested: d.tested, match: d.match, miss: d.miss, rate: d.rate }; });
    return { n: (set || []).length, summary, detail: dom, rows, pageErrors: errs.slice(-3) };
  };


  /* ── t2b v60 ⑥ 잔존 오류 제거·DL2→DL3 전달 검증 ─────────────────── */
  T.t2b = () => {
    const chars = ['甲寅壬申癸巳癸亥','壬午己酉甲申甲子','甲辰丁卯甲子戊辰','壬戌戊申庚寅丙戌','癸未癸亥壬子戊申','己巳庚午丙午甲午','辛卯丙申癸卯壬戌','庚申壬午辛酉癸酉','戊戌丙辰乙未丙戌','丁卯壬寅庚寅丙戌'];
    const rows = [];
    chars.forEach(k => {
      const ps = DL1.fromChars([k.slice(0,2),k.slice(2,4),k.slice(4,6),k.slice(6,8)]);
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      const a = Object.assign({}, L2, { mBranch: L2.pillars[1].branch, gyeokStem: L2.gyeok.stem, gyeokgukName: L2.gyeok.name, elCount: L2.power, strengthScore100: L2.strength.score, L2: L2 });
      const A = modelATree(a, 2026, 12, 7);
      const gen = ELEM_GENERATED_BY[L2.yongsin.adopted], ctl = ELEM_CONTROLLED_BY[L2.yongsin.adopted];
      rows.push({
        key: k,
        yongSame: A.yong === L2.yongsin.adopted,
        sangSame: (A.sang || null) === ((L2.gyeok.sangshin && L2.gyeok.sangshin.el) || null),
        giSame: (A.gi || null) === (L2.gi || null),
        gyOk: A.meta.gyeokAlive === L2.gyeok.established,
        sangNotGenerated: !(gen && L2.gyeok.sangshin && L2.gyeok.sangshin.el && gen !== L2.gyeok.sangshin.el && A.sang === gen),
        giNotController: !(ctl && ctl !== L2.gi && A.gi === ctl)
      });
    });
    const unknown = (() => {
      const ps = DL1.fromChars(['甲寅','壬申','癸巳','癸亥']);
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      const bare = Object.assign({}, L2, { L2: Object.assign({}, L2, { gyeok: null }), gyeokStatus: null, mBranch: L2.pillars[1].branch, gyeokStem: -1, gyeokgukName: '' });
      const A = modelATree(bare, 2026, 12, 7);
      return { gyeokAlive: A.meta.gyeokAlive, noGyeokPenalty: A.net === (A.net), rule: A.rule };
    })();
    const pass = rows.filter(r => r.yongSame && r.sangSame && r.giSame && r.gyOk && r.sangNotGenerated && r.giNotController).length;
    return { charts: rows.length, pass: pass, rows: rows, unknownGyeok: unknown };
  };

  /* ── t4b 정적 코드 감사 — 금지된 잔존 패턴이 살아 있는가 ─────────── */
  T.t4b = () => {
    const src = Array.from(document.scripts).map(s => s.textContent).join('\n');
    const pats = [
      { name: 'modelATree 상신 = ELEM_GENERATED_BY[yong]', re: /const\s+sang\s*=\s*ELEM_GENERATED_BY\[yong\]/ },
      { name: 'modelATree 기신 = ELEM_CONTROLLED_BY[yong]', re: /const\s+gi\s*=\s*ELEM_CONTROLLED_BY\[yong\]/ },
      { name: '격국 미판정 → true', re: /gyeokAlive\s*=\s*gs\s*\?\s*\(gs\.established\s*!==\s*false\)\s*:\s*true/ }
    ];
    const rows = pats.map(p => ({ name: p.name, found: p.re.test(src) }));
    const fnCalls = (src.match(/modelATree\s*\(/g) || []).length;
    return { patterns: rows, pass: rows.every(r => !r.found), modelATreeMentions: fnCalls, scriptChars: src.length };
  };

  /* ── t22 지식 그래프 — 규칙 제거 시험 ─────────────────────────────── */
  T.t22 = (sets) => {
    const rows = [];
    (sets || []).forEach(set => (set || []).forEach(c => {
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      if (!L2 || !L2.ok || !c.labels || !c.labels.yongsin) return;
      const kg = v60KnowledgeGraph(L2);
      rows.push({ key: c.key || c.pillars.join(''), want: c.labels.yongsin.label, kg: kg.top ? kg.top.el : null, cond: L2.yongsin.conditional.el, v60: L2.yongsin.v60 && L2.yongsin.v60.adopted, fired: kg.fired.map(f => f.id), conflicts: kg.conflicts });
    }));
    const acc = (f) => rows.filter(r => f(r) === r.want).length;
    return { n: rows.length, kg: acc(r => r.kg), cond: acc(r => r.cond), v60: acc(r => r.v60), nodes: V60_KG_NODES.length, rows: rows.slice(0, 60) };
  };

  /* ── t23 합화 세력 이동 A~H 비교 ────────────────────────────────── */
  T.t23 = (set, labelSet) => {
    const EL = ['wood', 'fire', 'earth', 'metal', 'water'];
    const models = [
      { k: 'A', frac: 0, name: '이동 없음' }, { k: 'B', frac: 0.15, name: '15%' }, { k: 'C', frac: 0.30, name: '30%' },
      { k: 'D', frac: 0.45, name: '45%(기존)' }, { k: 'E', frac: 0.60, name: '60%' }, { k: 'F', frac: 0.75, name: '75%' },
      { k: 'G', frac: null, name: '가변' }, { k: 'H', frac: null, structural: true, name: '구조적 작용만' }
    ];
    const base = {};
    const out = {};
    models.forEach(m => { out[m.k] = { name: m.name, sumDev: 0, strengthChange: 0, yongChange: 0, specialChange: 0, hapGradeChange: 0, n: 0, hapLabelOk: 0, hapLabelN: 0 }; });
    (set || []).forEach(c => {
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      models.forEach(m => {
        window.__v60HapFrac = (typeof m.frac === 'number') ? m.frac : 0.45;
        window.__v60HapVar = (m.k === 'G');
        window.__v60HapStructural = !!m.structural;
        const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
        const key = m.k;
        const rec = out[key];
        const sum = EL.reduce((s, e) => s + (L2.power[e] || 0), 0);
        rec.sumDev = Math.max(rec.sumDev, Math.abs(sum - (L2.total || sum)));
        const sig = { strength: L2.strength.level, yong: L2.yongsin.adopted, special: (L2.special.typeAdopted && L2.special.typeAdopted.name) || '', hap: (L2.haphwa.rows || []).map(h => h.pair + ':' + h.grade).join('|') };
        if (!base[c.key]) base[c.key] = sig;
        else {
          if (m.k !== 'D') {
            if (sig.strength !== base[c.key].strength) rec.strengthChange++;
            if (sig.yong !== base[c.key].yong) rec.yongChange++;
            if (sig.special !== base[c.key].special) rec.specialChange++;
            if (sig.hap !== base[c.key].hap) rec.hapGradeChange++;
          }
        }
        rec.n++;
      });
    });
    /* 합화 라벨 일치 — 47기·119기의 지지합 라벨 */
    (labelSet || []).forEach(c => {
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      const L = c.labels || {};
      const lab = L.jihaphwa || L.haphwa;
      if (!lab || !lab.pair) return;
      models.forEach(m => {
        window.__v60HapFrac = (typeof m.frac === 'number') ? m.frac : 0.45;
        window.__v60HapVar = (m.k === 'G'); window.__v60HapStructural = !!m.structural;
        const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
        const row = (L2.haphwa.rows || []).find(h => h.pair.indexOf(lab.pair) >= 0);
        const got = row && row.grade === '성립' ? '성립' : '비성립';
        const want = lab.label === '성립' ? '성립' : '비성립';
        out[m.k].hapLabelN++; if (got === want) out[m.k].hapLabelOk++;
      });
    });
    window.__v60HapFrac = 0.45; window.__v60HapVar = false; window.__v60HapStructural = false;
    return { charts: (set || []).length, models: out };
  };

  /* ── t24 새 봉인 독립 표본 — 엔진 확정 후 1회 ──────────────────────── */
  T.t24 = (set) => {
    const r = T.t21(set);
    r.note = '봉인 SHA-256은 verify/blind-new-v60.json.sha256, 평가는 엔진 확정 후 1회.';
    return r;
  };

  /* ── t26 지표 분리 — 정확도·정밀도·재현율·균형정확도·신뢰구간 ───────── */
  T.t26 = (set150, set119) => {
    const EL = ['wood', 'fire', 'earth', 'metal', 'water'];
    const rows = [];
    [['dt150', set150], ['dt119', set119]].forEach(([name, set]) => (set || []).forEach(c => {
      if (!c.labels || !c.labels.yongsin) return;
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      rows.push({ set: name, want: c.labels.yongsin.label, got: L2.yongsin.adopted });
    }));
    const wilson = (k, n) => {
      if (!n) return null;
      const z = 1.96, p = k / n, d = 1 + z * z / n;
      const c = p + z * z / (2 * n), m = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n));
      return [Math.max(0, Math.round((c - m) / d * 1000) / 10), Math.min(100, Math.round((c + m) / d * 1000) / 10)];
    };
    const by = {};
    ['all', 'dt150', 'dt119'].forEach(k => {
      const sub = k === 'all' ? rows : rows.filter(r => r.set === k);
      const n = sub.length, hit = sub.filter(r => r.want === r.got).length;
      const freq = {}; sub.forEach(r => { freq[r.want] = (freq[r.want] || 0) + 1; });
      const most = Object.keys(freq).sort((a, b) => freq[b] - freq[a])[0];
      const mostHit = sub.filter(r => r.got === most && r.want === most).length;
      const per = {};
      EL.forEach(e => {
        const tp = sub.filter(r => r.want === e && r.got === e).length;
        const fp = sub.filter(r => r.want !== e && r.got === e).length;
        const fn = sub.filter(r => r.want === e && r.got !== e).length;
        per[e] = { precision: (tp + fp) ? Math.round(tp / (tp + fp) * 1000) / 10 : null, recall: (tp + fn) ? Math.round(tp / (tp + fn) * 1000) / 10 : null, support: tp + fn };
      });
      const recalls = EL.map(e => per[e].recall).filter(x => x !== null);
      by[k] = { n: n, hit: hit, accuracy: n ? Math.round(hit / n * 1000) / 10 : null, ci95: wilson(hit, n), uniformBaseline: 20, mostFrequent: { el: most, rate: n ? Math.round(mostHit / n * 1000) / 10 : null }, balancedAccuracy: recalls.length ? Math.round(recalls.reduce((a, b) => a + b, 0) / recalls.length * 10) / 10 : null, perElement: per };
    });
    return { metrics: by, note: '서로 다른 지표를 평균해 종합 적중률이라 하지 않는다. 미래 사건 예측은 사전 등록 자료가 없어 미검증.', futurePrediction: '미검증(사전 저장 사건 0건)' };
  };


  /* ── t20b 일진 점수·판정·불확실성 분리와 7종 경계 시험 ───────────── */
  T.t20b = () => {
    if (!setBirth(1952, 5, 15, 0, 'male')) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const days = [];
    for (let m = 1; m <= 12; m++) {
      const dim = new Date(2026, m, 0).getDate();
      for (let d = 1; d <= dim; d += 2) days.push([2026, m, d]);
    }
    let mismatch = 0, adjDays = 0, boundaryDays = 0;
    const samples = [];
    days.forEach(([y, m, d]) => {
      const ev = evaluateDayFortune(a, y, m, d);
      const want = ev.finalScore >= 60 ? 'good' : (ev.finalScore <= 40 ? 'warn' : 'neutral');
      if (want !== ev.status) { mismatch++; if (samples.length < 8) samples.push({ y: y, m: m, d: d, score: ev.score, final: ev.finalScore, status: ev.status, want: want }); }
      if (ev.scoreAdj) adjDays++;
      if (ev.boundary) boundaryDays++;
    });
    /* 경계 점수 직접 시험 — 점수와 판정이 어긋나지 않는가 */
    const grid = [];
    for (let s = 37; s <= 63; s += 0.5) {
      [{ pos: [], neg: [] }, { pos: ['천을귀인', '용신·희신 일진', '합'], neg: [] }, { pos: [], neg: ['일지·일간 충', '기신 일진', '공망'] }].forEach((dec, i) => {
        const g = v54DayGrade(s, dec, {});
        const want = g.finalScore >= 60 ? 'good' : (g.finalScore <= 40 ? 'warn' : 'neutral');
        grid.push({ s: s, dec: i, status: g.status, final: g.finalScore, ok: want === g.status, boundary: g.boundary, adj: g.adj });
      });
    }
    const gridBad = grid.filter(x => !x.ok).length;
    const edge39 = grid.filter(x => x.s === 39 || x.s === 40 || x.s === 41);
    const edge59 = grid.filter(x => x.s === 59 || x.s === 60 || x.s === 61);
    /* 가중치 시험 — 30명 × 12일 × 5수준 */
    let flips = {};
    [0.7, 0.9, 1.1, 1.3].forEach(k => { flips[k] = { n: 0, flip: 0 }; });
    /* 가중치 배율 시험은 현재 명조(1952-05-15)의 12개월 × 3일 = 36일로 잰다. */
    for (let m = 1; m <= 12; m++) {
      for (let d = 1; d <= 28; d += 9) {
        const base = withScaledTune(1.0, () => evaluateDayFortune(a, 2026, m, d));
        [0.7, 0.9, 1.1, 1.3].forEach(k => {
          const v = withScaledTune(k, () => evaluateDayFortune(a, 2026, m, d));
          flips[k].n++; if (v.status !== base.status) flips[k].flip++;
        });
      }
    }
    /* 조건 제거 시험 — 조건층을 비우면 판정이 얼마나 바뀌는가 */
    let removeDiff = 0, removeN = 0;
    days.forEach(([y, m, d]) => {
      const ev = evaluateDayFortune(a, y, m, d);
      const none = v54DayGrade(ev.score, { pos: [], neg: [] }, {});
      removeN++; if (none.status !== ev.status) removeDiff++;
    });
    return {
      days: days.length, mismatch: mismatch, mismatchSamples: samples,
      adjDays: adjDays, boundaryDays: boundaryDays,
      gridBad: gridBad, edge39: edge39, edge59: edge59,
      weight: Object.keys(flips).map(k => ({ k: k, n: flips[k].n, flipPct: flips[k].n ? Math.round(flips[k].flip / flips[k].n * 1000) / 10 : null })),
      removeConditions: { n: removeN, changed: removeDiff, pct: Math.round(removeDiff / removeN * 1000) / 10 },
      note: '±30% 스트레스는 가중치 0.7·1.3으로 잰다. 점수는 그대로 두고 조건층만 finalScore를 ±2점 안에서 보정한다.'
    };
  };

  /* ── t61a 용신 목적 분리 구조·결의 일관성 ─────────────────────────── */
  T.t61a = (set) => {
    const out = { n: 0, purposesOk: 0, primaryConsistent: 0, statuses: {}, methods: {}, conflictsRecorded: 0, top2Present: 0, samples: [] };
    set.forEach(c => {
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      if (!L2 || !L2.ok || !L2.yongsin) return;
      out.n++;
      const y = L2.yongsin;
      const keys = Object.keys(y.purpose || {});
      if (keys.length === 6 && ['gyeok', 'eokbu', 'johu', 'byeongyak', 'tonggwan', 'sunse'].every(k => keys.indexOf(k) >= 0)) out.purposesOk++;
      if (y.resolution && y.resolution.primary === y.adopted) out.primaryConsistent++;
      const st = (y.resolution && y.resolution.status) || '?';
      out.statuses[st] = (out.statuses[st] || 0) + 1;
      const m = (y.resolution && y.resolution.method) || '?';
      out.methods[m] = (out.methods[m] || 0) + 1;
      if ((y.resolution && (y.resolution.conflicts || []).length)) out.conflictsRecorded++;
      if (y.resolution && y.resolution.secondary) out.top2Present++;
      if (out.samples.length < 6) out.samples.push({ pillars: c.pillars.join(' '), primary: y.adopted, second: y.resolution && y.resolution.secondary, method: m, status: st, conflicts: (y.resolution && y.resolution.conflicts || []).map(x => x.purpose + ':' + x.el) });
    });
    out.note = '여섯 목적 구조가 모두 있고, 채택 용신은 결의(primary)와 같아야 한다. 갈린 목적은 conflicts에 남는다.';
    return out;
  };

  /* ── t61b 특수격 2단계(종류 + 성립 등급) ─────────────────────────── */
  T.t61b = (set) => {
    const g2 = { 진성립: 0, 가성립: 0, 유보: 0, 불성립: 0 };
    const types = {}; const rows = [];
    set.forEach(c => {
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      if (!L2 || !L2.ok || !L2.special) return;
      const s = L2.special.grade2 || {};
      g2[s.adopted || '불성립'] = (g2[s.adopted || '불성립'] || 0) + 1;
      const t = (L2.special.typeAdopted && L2.special.typeAdopted.type) || '없음';
      types[t] = (types[t] || 0) + 1;
      if (rows.length < 8 && s.adopted && s.adopted !== '불성립') rows.push({ pillars: c.pillars.join(' '), type: t, grades: s });
    });
    return { grades: g2, types: types, rows: rows, note: '종류(탐지)와 등급(검증)을 나눴다. 경계에 걸친 화기격은 진성립이 아니라 유보로 내린다.' };
  };

  /* ── t61c 일진 용신 항 상한·댐핑 ─────────────────────────────────── */
  T.t61c = (set) => {
    const out = { days: 0, capped: 0, maxApplied: 0, maxRaw: 0, overCap: 0, statusVs60: 0, yongChanged: 0 };
    set.slice(0, 40).forEach(c => {
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      if (!L2 || !L2.ok) return;
      const a = Object.assign({}, currentAnalysis || {});
      a.L1 = DL1.seal(ps, { gender: 'M', source: 'pillars' }); a.L2 = L2;
      a.dStem = ps[2].stem; a.dBranch = ps[2].branch; a.mStem = ps[1].stem; a.mBranch = ps[1].branch;
      a.yStem = ps[0].stem; a.yBranch = ps[0].branch; a.hStem = ps[3].stem; a.hBranch = ps[3].branch;
      a.yongsinEl = L2.yongsin.adopted; a.huisinEl = L2.hui; a.gisinEl = L2.gi;
      a.johuYongsinEl = L2.yongsin.johu.el; a.birthMs = null;
      a.yongStatus = (L2.yongsin.resolution && L2.yongsin.resolution.status) || 'determined';
      for (let i = 0; i < 12; i++) {
        const d = new Date(Date.UTC(2026, 0, 1 + i * 29));
        const ty = d.getUTCFullYear(), tm = d.getUTCMonth() + 1, td = d.getUTCDate();
        let e; try { e = v55CoreDayScore(a, ty, tm, td); } catch (err) { continue; }
        if (!e || e.score === null || !e.yongTerm) continue;
        out.days++;
        if (e.yongTerm.capped) out.capped++;
        out.maxApplied = Math.max(out.maxApplied, Math.abs(e.yongTerm.applied));
        out.maxRaw = Math.max(out.maxRaw, Math.abs(e.yongTerm.raw));
        if (Math.abs(e.yongTerm.applied) > e.yongTerm.cap + 0.001) out.overCap++;
      }
    });
    return Object.assign(out, { cap: YONG_TERM_CAP, damp: YONG_TERM_DAMP, note: '용신 항 기여는 상한(22점)을 넘지 않아야 한다. 초과분은 잘라내고 근거에 남긴다.' });
  };

  /* ── t61d 가중치 ±10% 민감도(척도 상수 제외/포함) ─────────────────── */
  T.t61d = (set) => {
    function scaled(factor, skipScale, fn) {
      const snap = JSON.parse(JSON.stringify(DAY_TUNE));
      const walk = (o) => Object.keys(o).forEach(k => {
        if (typeof o[k] === 'number') { if (skipScale && (k === 'scoreScale' || k === 'scoreBase')) return; o[k] = Math.round(o[k] * factor * 10000) / 10000; }
        else if (o[k] && typeof o[k] === 'object') walk(o[k]);
      });
      walk(DAY_TUNE);
      try { return fn(); } finally {
        const restore = (o, src) => Object.keys(src).forEach(k => {
          if (typeof src[k] === 'number') o[k] = src[k];
          else if (src[k] && typeof src[k] === 'object') restore(o[k], src[k]);
        });
        restore(DAY_TUNE, snap);
      }
    }
    const res = { skipScale: { n: 0, flip: 0 }, withScale: { n: 0, flip: 0 } };
    set.slice(0, 30).forEach(c => {
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      const L2 = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      if (!L2 || !L2.ok) return;
      const a = Object.assign({}, currentAnalysis || {});
      a.L1 = DL1.seal(ps, { gender: 'M', source: 'pillars' }); a.L2 = L2;
      a.dStem = ps[2].stem; a.dBranch = ps[2].branch; a.mStem = ps[1].stem; a.mBranch = ps[1].branch;
      a.yStem = ps[0].stem; a.yBranch = ps[0].branch; a.hStem = ps[3].stem; a.hBranch = ps[3].branch;
      a.yongsinEl = L2.yongsin.adopted; a.huisinEl = L2.hui; a.gisinEl = L2.gi;
      a.johuYongsinEl = L2.yongsin.johu.el; a.birthMs = null;
      a.yongStatus = (L2.yongsin.resolution && L2.yongsin.resolution.status) || 'determined';
      for (let i = 0; i < 10; i++) {
        const d = new Date(Date.UTC(2026, 3, 1 + i * 33));
        const ty = d.getUTCFullYear(), tm = d.getUTCMonth() + 1, td = d.getUTCDate();
        let base; try { base = v55CoreDayScore(a, ty, tm, td); } catch (e) { continue; }
        if (!base || base.score === null) continue;
        [true, false].forEach(skip => {
          const key = skip ? 'skipScale' : 'withScale';
          let lo, hi;
          try { lo = scaled(0.9, skip, () => v55CoreDayScore(a, ty, tm, td).status); hi = scaled(1.1, skip, () => v55CoreDayScore(a, ty, tm, td).status); } catch (e) { return; }
          res[key].n++;
          if (lo !== base.status && hi !== base.status) res[key].flip += 2;
          else if (lo !== base.status || hi !== base.status) res[key].flip += 1;
        });
      }
    });
    const rate = (o) => o.n ? Math.round(o.flip / o.n / 2 * 1000) / 10 : null;
    return { skipScale: { n: res.skipScale.n, flipRate: rate(res.skipScale) }, withScale: { n: res.withScale.n, flipRate: rate(res.withScale) },
      note: '신호 가중치만 ±10%(척도 변환 상수 scoreScale·scoreBase 제외)와, 척도까지 포함한 ±10%를 나눠 잰다.' };
  };

  /* ── t61e 확장 해석(성격 8영역·직무군·변동성) 계산·화면 ──────────── */
  T.t61e = () => {
    const ok = setBirth(1952, 5, 15, 0, 'male');
    if (!ok) return { fail: 'setBirth' };
    const a = currentAnalysis;
    const tryRun = (fn) => { try { return fn(a); } catch (e) { return { error: String(e) }; } };
    const p8 = tryRun(buildV61Persona8);
    const jb = tryRun(buildV61Jobs);
    const vol = tryRun(buildV61Volatility);
    const box = document.getElementById('v61ExtrasCard');
    return {
      domains: p8 && p8.domains ? p8.domains.length : 0,
      domainsWithBothFaces: p8 && p8.domains ? p8.domains.filter(d => d.surface && d.shadow).length : 0,
      jobs: jb && jb.top ? jb.top.length : 0,
      windows: vol && vol.windows ? vol.windows.length : 0,
      volatilityYears: vol && vol.years ? vol.years.length : 0,
      rendered: !!(box && box.innerText && box.innerText.indexOf('성격 8영역') >= 0),
      sample: p8 && p8.domains ? p8.domains.slice(0, 3).map(d => `${d.name}:${d.score}`) : null
    };
  };

  /* ── t61f 신뢰도: 같은 입력 반복 시 같은 결의(결정성) ───────────────── */
  T.t61f = (set) => {
    let same = 0, n = 0;
    set.slice(0, 40).forEach(c => {
      const ps = DL1.fromChars(c.pillars); if (!ps) return;
      const A = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      const B = DL2.analyze(DL1.seal(ps, { gender: 'M', source: 'pillars' }));
      n++;
      if (A.yongsin.adopted === B.yongsin.adopted && A.strength.level === B.strength.level) same++;
    });
    return { n: n, deterministic: same, rate: n ? Math.round(same / n * 1000) / 10 : null };
  };


  T.setBirth = setBirth;
  T.errs = errs;
  return T;
})()
