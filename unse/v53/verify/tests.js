(() => {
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
    const cg = (cal === 'leap') ? 'lunar' : (cal || 'solar');
    document.querySelectorAll('#calGroup .pill-btn').forEach(b => { if (b.dataset.val === cg) b.click(); });
    return runSajuDiagnosis({ quiet: true });
  }
  function charts(n, seed) {
    const out = [];
    let x = seed || 12345;
    const rnd = () => { x = (x * 1103515245 + 12345) % 2147483648; return x / 2147483648; };
    for (let i = 0; i < n; i++) {
      const y = 1900 + Math.floor(rnd() * 141);
      const m = 1 + Math.floor(rnd() * 12);
      const d = 1 + Math.floor(rnd() * 28);
      const h = 2 * Math.floor(rnd() * 12);
      out.push({ y, m, d, h, g: rnd() < 0.5 ? 'male' : 'female' });
    }
    return out;
  }
  const mod = (a, b) => ((a % b) + b) % b;

  /* T1 chungJudge 인수 오류 전후 비교 */
  T.t1 = (nCharts) => {
    const rows = [];
    let cases = 0, diff = 0, oldGeo = 0, newGeo = 0;
    const ch = charts(nCharts || 120, 777);
    for (const c of ch) {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) { errs.push('setBirth fail ' + JSON.stringify(c)); continue; }
      const a = currentAnalysis;
      for (let mm = 1; mm <= 12; mm++) {
        for (let dd = 1; dd <= 28; dd += 3) {
          const dp = getDayPillar(2026, mm, dd);
          const mBranchNow = getMonthPillarForDate(2026, mm, dd, 12, 0).mBranch;
          ['d', 'm', 'y', 'h'].forEach(pos => {
            const br = { d: a.dBranch, m: a.mBranch, y: a.yBranch, h: a.hBranch }[pos];
            if (!(br >= 0)) return;
            const rels = getBranchRelations(br, dp.branch);
            if (!rels.some(r => r.type === '충')) return;
            const posEl = BRANCHES_EL[br];
            if (posEl !== a.gisinEl) return;
            cases++;
            const attEl = BRANCHES_EL[dp.branch];
            const tgtN = [a.dBranch, a.mBranch, a.yBranch, a.hBranch].filter(b => b >= 0 && BRANCHES_EL[b] === posEl).length;
            const oldTgtS = seasonSupportOf(posEl, BRANCHES_EL[a.mBranch]) + tgtN * 0.45; // v52 (버그)
            const oldAttS = seasonSupportOf(attEl, mBranchNow) + (attEl === BRANCHES_EL[mBranchNow] ? 0.5 : 0);
            const oldMargin = oldAttS - oldTgtS;
            const oldKind = oldMargin >= 0.6 && tgtN <= 1 ? '충거' : (oldMargin >= 0.2 ? '충동' : '충파');
            const j = chungJudge(a, pos, attEl, mBranchNow, false);
            if (oldKind === '충거') oldGeo++;
            if (j.kind === '충거') newGeo++;
            if (oldKind !== j.kind) {
              diff++;
              if (rows.length < 12) rows.push({ birth: `${c.y}-${c.m}-${c.d} ${c.h}시`, pos, day: `2026-${mm}-${dd}`, att: attEl, oldTgtS: Math.round(oldTgtS * 100) / 100, oldKind, newKind: j.kind, why: j.why });
            }
          });
        }
      }
    }
    return { charts: nCharts || 120, gisinChungCases: cases, changed: diff, changedPct: cases ? Math.round(diff / cases * 1000) / 10 : 0, oldGeo, newGeo, examples: rows, errors: errs.length };
  };

  /* T2 상한·합계 일관성 */
  T.t2 = (nCharts) => {
    const ch = charts(nCharts || 80, 4242);
    let days = 0, capViol = 0, sumMismatch = 0, scoreMismatch = 0, dupExamples = [], maxAbsCat = {};
    for (const c of ch) {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) continue;
      const a = currentAnalysis;
      for (let mm = 1; mm <= 12; mm++) {
        for (let dd = 1; dd <= 28; dd += 4) {
          const ev = evaluateDayFortune(a, 2026, mm, dd);
          days++;
          const cats = {};
          ev.basis.forEach(b => { cats[b[2]] = (cats[b[2]] || 0) + b[0]; });
          Object.keys(cats).forEach(k => {
            const cap = DAY_TUNE.catCap[k];
            if (cap && Math.abs(cats[k]) > cap + 1e-9) capViol++;
            if (!maxAbsCat[k] || Math.abs(cats[k]) > Math.abs(maxAbsCat[k])) maxAbsCat[k] = Math.round(cats[k] * 100) / 100;
          });
          const s = ev.basis.reduce((t, b) => t + b[0], 0);
          /* basis 값은 화면 표시용으로 소수 3자리 반올림되므로 허용오차 0.02 */
          if (Math.abs(s - ev.sigTotal) > 0.02) { sumMismatch++; if (dupExamples.length < 5) dupExamples.push({ day: `${mm}-${dd}`, s, sigTotal: ev.sigTotal }); }
          const expect = Math.max(0, Math.min(100, Math.round(DAY_TUNE.scoreBase + s * DAY_TUNE.scoreScale)));
          if (expect !== ev.score) { scoreMismatch++; if (dupExamples.length < 5) dupExamples.push({ kind: 'score', day: `${mm}-${dd}`, s: s, sigTotal: ev.sigTotal, expect, got: ev.score }); }
        }
      }
    }
    return { charts: nCharts || 80, days, capViolations: capViol, sumMismatch, scoreMismatch, maxAbsCat, examples: dupExamples };
  };

  /* T3 계산 순서 독립성 — (a) 실제 앱 셔플 훅, (b) 구/신 상한 알고리즘 단위 시험 */
  T.t3 = (nCharts) => {
    const ch = charts(nCharts || 40, 9090);
    let tested = 0, mismatch = 0, examples = [];
    for (const c of ch) {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) continue;
      const a = currentAnalysis;
      for (let mm = 1; mm <= 12; mm += 2) {
        const dd = 3 + (mm % 20);
        const base = evaluateDayFortune(a, 2026, mm, dd);
        const sig0 = base.score + '|' + base.basis.map(b => b[0] + b[1]).join(';');
        for (const seed of [1, 7, 12345, 99999]) {
          window.__darakSignalShuffleSeed = seed;
          const ev = evaluateDayFortune(a, 2026, mm, dd);
          const sig = ev.score + '|' + ev.basis.map(b => b[0] + b[1]).join(';');
          tested++;
          if (sig !== sig0) { mismatch++; if (examples.length < 5) examples.push({ day: `${mm}-${dd}`, seed, base: base.score, got: ev.score }); }
        }
      }
    }
    window.__darakSignalShuffleSeed = 0;
    // (b) 합성 신호로 구/신 상한 알고리즘 비교
    const synth = [
      { v: 3.0, c: 'rel', k: 'a' }, { v: -2.5, c: 'rel', k: 'b' }, { v: 2.0, c: 'rel', k: 'c' },
      { v: 1.5, c: 'stem', k: 'd' }, { v: -1.0, c: 'stem', k: 'e' }, { v: 0.8, c: 'stem', k: 'f' }
    ];
    const cap = { rel: 3.0, stem: 2.0 };
    function oldApply(sig) {
      let s = 0; const catAbs = {}; const seen = {};
      sig.forEach(p => {
        if (seen[p.k]) { const prev = seen[p.k]; if (Math.abs(p.v) > Math.abs(prev.v)) { s += p.v - prev.v; prev.v = p.v; } return; }
        const c = p.c; let v = p.v; const cp = cap[c];
        if (cp) { const used = catAbs[c] || 0; if (used >= cp) return; const room = cp - used; if (Math.abs(v) > room) v = v > 0 ? room : -room; catAbs[c] = used + Math.abs(v); }
        seen[p.k] = { v }; s += v;
      });
      return Math.round(s * 1000) / 1000;
    }
    function newApply(sig) {
      const byKey = new Map();
      sig.forEach(p => { const cur = byKey.get(p.k); if (!cur || Math.abs(p.v) > Math.abs(cur.v)) byKey.set(p.k, p); });
      const order = ['rel', 'stem'];
      const uniq = Array.from(byKey.values()).sort((x, y) => (order.indexOf(x.c) - order.indexOf(y.c)) || (Math.abs(y.v) - Math.abs(x.v)) || (x.k < y.k ? -1 : 1));
      let s = 0; const catAbs = {};
      uniq.forEach(p => {
        let v = p.v; const cp = cap[p.c];
        if (cp) { const used = catAbs[p.c] || 0; if (used >= cp) return; const room = cp - used; if (Math.abs(v) > room) v = v > 0 ? room : -room; catAbs[p.c] = used + Math.abs(v); }
        s += v;
      });
      return Math.round(s * 1000) / 1000;
    }
    const perms = [];
    (function perm(arr, cur) {
      if (!arr.length) { perms.push(cur); return; }
      arr.forEach((x, i) => perm(arr.slice(0, i).concat(arr.slice(i + 1)), cur.concat([x])));
    })(synth, []);
    const oldVals = new Set(perms.map(oldApply));
    const newVals = new Set(perms.map(newApply));
    return { appTested: tested, appMismatch: mismatch, examples, permutations: perms.length, oldDistinctSums: Array.from(oldVals), newDistinctSums: Array.from(newVals) };
  };

  /* T4 천간·지지 동시 기신 */
  T.t4 = (nCharts) => {
    const ch = charts(nCharts || 150, 5150);
    let cases = 0, withKey = 0, examples = [];
    for (const c of ch) {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) continue;
      const a = currentAnalysis;
      for (let mm = 1; mm <= 12; mm++) {
        for (let dd = 1; dd <= 28; dd += 5) {
          const dp = getDayPillar(2026, mm, dd);
          if (STEMS_EL[dp.stem] !== a.gisinEl || BRANCHES_EL[dp.branch] !== a.gisinEl) continue;
          cases++;
          const ev = evaluateDayFortune(a, 2026, mm, dd);
          const has = ev.basis.some(b => b[1].indexOf('천간·지지가 모두 기신') >= 0);
          if (has) withKey++;
          if (examples.length < 5) examples.push({ day: `2026-${mm}-${dd}`, has, basis: ev.basis.filter(b => b[1].indexOf('기신') >= 0).map(b => b[0] + ':' + b[1]) });
        }
      }
    }
    return { cases, withIndependentKey: withKey, examples };
  };

  /* T5 삼합·방합 단계 분포 */
  T.t5 = (nCharts) => {
    const ch = charts(nCharts || 60, 3131);
    const grades = {}; const examples = []; let groups = 0;
    for (const c of ch) {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) continue;
      const a = currentAnalysis;
      for (let mm = 1; mm <= 12; mm++) {
        for (let dd = 1; dd <= 28; dd += 6) {
          const ev = evaluateDayFortune(a, 2026, mm, dd);
          ev.basis.forEach(b => {
            const m = /— (성립|가능성|구성만|방해)/.exec(b[1]);
            if (m && b[1].indexOf('합') >= 0) {
              groups++;
              grades[m[1]] = (grades[m[1]] || 0) + 1;
              if (examples.length < 6) examples.push({ birth: `${c.y}-${c.m}-${c.d}`, day: `2026-${mm}-${dd}`, why: b[1], v: b[0] });
            }
          });
        }
      }
    }
    /* basis에는 0점(방해)이 남지 않으므로 판정 함수를 직접 불러 분포를 센다. */
    const direct = {}; const directEx = [];
    for (const c of ch) {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) continue;
      const a = currentAnalysis;
      const natal = [a.dBranch, a.mBranch, a.yBranch].concat(a.hBranch >= 0 ? [a.hBranch] : []);
      for (let mm = 1; mm <= 12; mm++) {
        const mB = getMonthPillarForDate(2026, mm, 15, 12, 0).mBranch;
        for (let dd = 1; dd <= 28; dd += 7) {
          const dp = getDayPillar(2026, mm, dd);
          SAMHAP_GROUPS.concat(BANGHAP_GROUPS).forEach((g, gi) => {
            if (g.b.indexOf(dp.branch) < 0) return;
            const j = hapGroupJudge(a, g, dp.branch, mB, gi < SAMHAP_GROUPS.length, natal);
            if (!j) return;
            direct[j.grade] = (direct[j.grade] || 0) + 1;
            if (j.grade === '방해' && directEx.length < 5) directEx.push({ birth: `${c.y}-${c.m}-${c.d}`, day: `2026-${mm}-${dd}`, group: g.b.map(x => BRANCHES_KOR[x]).join(''), why: j.why, el: g.el, gisin: g.el === a.gisinEl });
          });
        }
      }
    }
    return { groups, grades, examples, direct, directExamples: directEx };
  };

  /* T6 보정: 중복·시점·과적합 */
  T.t6 = () => {
    if (!setBirth(1952, 5, 15, 23, 'male')) return { error: 'chart fail' };
    const a = currentAnalysis;
    const ev = [
      { year: 2019, month: 3, type: 'illness', field: 'health', id: 'x1' },
      { year: 2019, month: 3, type: 'illness', field: 'health', id: 'x2' },
      { year: 2019, month: 8, type: 'illness', field: 'health', id: 'x3' },
      { year: 2026, month: 1, type: 'wealth', field: 'wealth', id: 'y1' },
      { year: 2026, month: 12, type: 'wealth', field: 'wealth', id: 'y2' },
      { year: 2026, type: 'calm', field: 'general', id: 'z1' },
      { year: 2028, type: 'illness', field: 'health', id: 'w1' }
    ];
    const cal = computePersonalCalibration(a, ev);
    return {
      input: ev.length,
      dedupYears: cal.dedupYears,
      duplicateEvents: cal.duplicateEvents,
      pendingDate: cal.pendingDate,
      baseNow: cal.baseNow,
      rows: cal.rows.map(r => ({ year: r.year, month: r.month, phase: r.phase, weight: r.weight, ignored: !!r.ignored, reason: r.ignoreReason || '' })),
      overfit: cal.overfit,
      calmCount: cal.calmCount,
      ignoredFuture: cal.ignoredFuture
    };
  };

  /* T7 시간 보정 함수 */
  T.t7 = () => {
    const out = {};
    out.termShift = {
      s1907: getTermShiftFor(126.98, 1907, 1, 1, false),
      s1910: getTermShiftFor(126.98, 1910, 1, 1, false),
      s1955: getTermShiftFor(126.98, 1955, 1, 1, false),
      s1970: getTermShiftFor(126.98, 1970, 1, 1, false),
      solar1970: getTermShiftFor(126.98, 1970, 1, 1, true),
      busan1970: getTermShiftFor(129.08, 1970, 1, 1, true)
    };
    out.legacyEraTermShift = { y1907: getEraTermShift(1907, 1, 1), y1910: getEraTermShift(1910, 1, 1), y1955: getEraTermShift(1955, 1, 1), y1970: getEraTermShift(1970, 1, 1) };
    out.solarOffset = {
      seoul1970: getSolarOffsetFor(126.98, 1970, 1, 1, false),
      busan1970: getSolarOffsetFor(129.08, 1970, 1, 1, false),
      mokpo1970: getSolarOffsetFor(126.39, 1970, 1, 1, false),
      seoul1955: getSolarOffsetFor(126.98, 1955, 1, 1, false),
      seoul1907: getSolarOffsetFor(126.98, 1907, 1, 1, false),
      seoulTrue1970: getSolarOffsetFor(126.98, 1970, 1, 1, true)
    };
    out.dst = {
      '1948-06-01': getDstInfo(1948, 6, 1, 12, 0),
      '1960-09-18': getDstInfo(1960, 9, 18, 12, 0),
      '1988-05-08_02:30': getDstInfo(1988, 5, 8, 2, 30),
      '1988-05-08_03:00': getDstInfo(1988, 5, 8, 3, 0),
      '1988-10-09_02:30': getDstInfo(1988, 10, 9, 2, 30),
      '1988-10-09_04:00': getDstInfo(1988, 10, 9, 4, 0),
      '1990-06-01': getDstInfo(1990, 6, 1, 12, 0)
    };
    const ip = getSolarTermInfo(2026, 2);
    out.ipchun2026 = ip;
    out.monthBefore = getMonthPillarForDate(2026, 2, 4, 5, 0).mBranch;
    out.monthAfter = getMonthPillarForDate(2026, 2, 4, 5, 2).mBranch;
    out.monthBeforeLabel = getMonthPillarForDate(2026, 2, 4, 5, 0).jeolgiLabel;
    out.monthAfterLabel = getMonthPillarForDate(2026, 2, 4, 5, 2).jeolgiLabel;
    out.dayPillarAnchor = { '2000-01-01': getDayPillar(2000, 1, 1), '2026-12-07': getDayPillar(2026, 12, 7), '1949-10-01': getDayPillar(1949, 10, 1) };
    return out;
  };

  /* T8 명식 생성 70,000 — 무오류·불변식 */
  T.t8init = () => { window.__t8 = { n: 0, setFail: 0, err: 0, badPillar: 0, badEl: 0, errSamples: [] }; };
  T.t8chunk = (count, seed) => {
    const st = window.__t8;
    let x = seed >>> 0;
    const rnd = () => { x = (x * 1664525 + 1013904223) >>> 0; return x / 4294967296; };
    for (let i = 0; i < count; i++) {
      const y = 1900 + Math.floor(rnd() * 141);
      const m = 1 + Math.floor(rnd() * 12);
      const d = 1 + Math.floor(rnd() * 28);
      const h = 2 * Math.floor(rnd() * 12);
      const g = rnd() < 0.5 ? 'male' : 'female';
      try {
        const ok = setBirth(y, m, d, h, g);
        st.n++;
        if (!ok) { st.setFail++; if (st.errSamples.length < 5) st.errSamples.push('setBirth false ' + [y, m, d, h].join('-')); continue; }
        const a = currentAnalysis;
        const badP = [a.yStem, a.yBranch, a.mStem, a.mBranch, a.dStem, a.dBranch, a.hStem, a.hBranch].some(v => !(v >= 0 && v < 60));
        const stemsOk = a.yStem >= 0 && a.yStem < 10 && a.mStem >= 0 && a.mStem < 10 && a.dStem >= 0 && a.dStem < 10;
        if (badP || !stemsOk) { st.badPillar++; if (st.errSamples.length < 5) st.errSamples.push('pillar ' + [y, m, d, h].join('-')); }
        const tot = a.elRaw.wood + a.elRaw.fire + a.elRaw.earth + a.elRaw.metal + a.elRaw.water;
        if (tot !== 8 && tot !== 9) { st.badEl++; if (st.errSamples.length < 5) st.errSamples.push('el ' + tot + ' ' + [y, m, d, h].join('-')); }
      } catch (e) {
        st.err++;
        if (st.errSamples.length < 5) st.errSamples.push(String(e).slice(0, 120) + ' / ' + [y, m, d, h].join('-'));
      }
    }
    return Object.assign({}, st);
  };

  /* T9 민감도 */
  T.t9 = (nCharts, factorPct) => {
    const ch = charts(nCharts || 60, 2027);
    const base = [];
    const samples = [];
    for (const c of ch) {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) continue;
      const a = currentAnalysis;
      for (let mm = 1; mm <= 12; mm += 1) samples.push({ a, y: 2026, m: mm, d: 10 });
    }
    const evalSet = () => samples.map(s => evaluateDayFortune(s.a, s.y, s.m, s.d));
    const ref = evalSet();
    const f = 1 + factorPct / 100;
    const snap = JSON.parse(JSON.stringify(DAY_TUNE));
    // 모든 숫자 가중치를 배율
    const scale = (o) => { Object.keys(o).forEach(k => { if (typeof o[k] === 'number') o[k] = Math.round(o[k] * f * 10000) / 10000; else if (o[k] && typeof o[k] === 'object') scale(o[k]); }); };
    scale(DAY_TUNE);
    const per = evalSet();
    const restore = (o, src) => { Object.keys(src).forEach(k => { if (typeof src[k] === 'number') o[k] = src[k]; else if (src[k] && typeof src[k] === 'object') restore(o[k], src[k]); }); };
    restore(DAY_TUNE, snap);
    let dsum = 0, trans = 0, maxd = 0;
    const field = { money: 0, meet: 0, health: 0, act: 0 };
    for (let i = 0; i < ref.length; i++) {
      const d = Math.abs(per[i].score - ref[i].score);
      dsum += d; if (d > maxd) maxd = d;
      if (per[i].status !== ref[i].status) trans++;
      Object.keys(field).forEach(k => { field[k] += Math.abs(per[i].subScores[k] - ref[i].subScores[k]); });
    }
    return { factorPct, samples: ref.length, meanAbsDelta: Math.round(dsum / ref.length * 100) / 100, maxDelta: maxd, transitionPct: Math.round(trans / ref.length * 1000) / 10, subFieldMean: Object.keys(field).reduce((o, k) => (o[k] = Math.round(field[k] / ref.length * 100) / 100, o), {}) };
  };

  /* T10 모델 독립성 */
  T.t10 = (nCharts) => {
    const ch = charts(nCharts || 200, 8888);
    let chartN = 0, yongSame = 0, huiDiff = 0, statusAgree = 0, statusPartial = 0, statusDisagree = 0, days = 0;
    const examples = [];
    const yongPatterns = {};
    for (const c of ch) {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) continue;
      chartN++;
      const a = currentAnalysis;
      const sets = ['A', 'B', 'C', 'D'].map(m => modelYongSets(a, m));
      const ys = sets.map(s => s.yong);
      const sameY = ys.every(x => x === ys[0]);
      if (sameY) yongSame++;
      const pat = ys.join('/');
      yongPatterns[pat] = (yongPatterns[pat] || 0) + 1;
      if (!sets.every(s => s.hui === sets[0].hui)) huiDiff++;
      if (examples.length < 5 && !sameY) examples.push({ birth: `${c.y}-${c.m}-${c.d}`, yong: ys, rules: sets.map(s => s.rule) });
      for (let mm = 1; mm <= 12; mm += 3) {
        const cmp = dailyModelCompare(a, 2026, mm, 15);
        days++;
        if (cmp.agreement === '일치') statusAgree++;
        else if (cmp.agreement === '부분 불일치') statusPartial++;
        else statusDisagree++;
      }
    }
    return { charts: chartN, yongSame, yongSamePct: Math.round(yongSame / chartN * 1000) / 10, huiDiff, days, statusAgree, statusPartial, statusDisagree, agreePct: Math.round(statusAgree / days * 1000) / 10, examples, yongPatterns };
  };

  /* T11 결정성 */
  T.t11 = () => {
    if (!setBirth(1952, 5, 15, 23, 'male')) return { error: 'fail' };
    const a = currentAnalysis;
    const sig = (ev) => ev.score + '|' + ev.status + '|' + ev.basis.map(b => b[1]).join(';');
    let mismatch = 0;
    for (let mm = 1; mm <= 12; mm++) {
      const e1 = evaluateDayFortune(a, 2026, mm, 21);
      const e2 = evaluateDayFortune(a, 2026, mm, 21);
      if (sig(e1) !== sig(e2)) mismatch++;
    }
    return { days: 12, mismatch };
  };

  T.setBirth = setBirth;
  T.charts = charts;
  return T;
})()
