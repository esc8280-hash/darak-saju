(() => {
  /* 다락 운세감정 v54 beta — 자동 시험 (브라우저 내부 함수 직접 호출)
     실행: python run_tests.py all   (Playwright가 file://로 페이지를 열고 이 파일을 평가한다) */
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
    if (cal === 'leap') {
      const lp = document.getElementById('leapMonthGroup');
      if (lp) lp.querySelectorAll('.pill-btn').forEach(b => { if (b.dataset.val === '1') b.click(); });
    }
    return runSajuDiagnosis({ quiet: true });
  }
  function setBirthExact(y, m, d, hour, minute, gender, jasi, solar) {
    document.getElementById('userName').value = '경계시험';
    document.getElementById('birthYear').value = String(y);
    document.getElementById('birthMonth').value = String(m);
    document.getElementById('birthDay').value = String(d);
    document.getElementById('birthHour').value = '-1';
    document.getElementById('exactTimeInput').value = String(hour).padStart(2, '0') + ':' + String(minute).padStart(2, '0');
    document.querySelectorAll('#genderGroup .pill-btn').forEach(b => { if (b.dataset.val === gender) b.click(); });
    document.querySelectorAll('#calGroup .pill-btn').forEach(b => { if (b.dataset.val === 'solar') b.click(); });
    document.querySelectorAll('#jasiRuleGroup .pill-btn').forEach(b => { if (b.dataset.val === jasi) b.click(); });
    document.querySelectorAll('#solarTimeGroup .pill-btn').forEach(b => { if (b.dataset.val === String(solar)) b.click(); });
    return runSajuDiagnosis({ quiet: true });
  }
  function charts(n, seed) {
    const out = [];
    let x = seed || 12345;
    const rnd = () => { x = (x * 1103515245 + 12345) % 2147483648; return x / 2147483648; };
    for (let i = 0; i < n; i++) {
      out.push({ y: 1900 + Math.floor(rnd() * 141), m: 1 + Math.floor(rnd() * 12), d: 1 + Math.floor(rnd() * 28), h: 2 * Math.floor(rnd() * 12), g: rnd() < 0.5 ? 'male' : 'female' });
    }
    return out;
  }

  /* ── T1 음양력·범위 무결성 (v54 ①②) ─────────────────────────────── */
  T.t1 = () => {
    const out = { case1910: null, reverse1910: null, roundTrip: { checked: 0, mismatch: 0, samples: [] }, leap: { checked: 0, mismatch: 0, samples: [] }, edge: {}, invalid: [], outOfRange: null };
    out.case1910 = solarToLunarDate(1910, 1, 27);
    out.reverse1910 = lunarToSolarDate(1909, 12, 17, false);
    /* 1910~2040 표본 왕복 */
    for (let y = 1910; y <= 2040; y++) {
      [1, 2, 3, 6, 9, 12].forEach((m, i) => {
        const d = 1 + ((y + m * 3 + i) % 27);
        const l = solarToLunarDate(y, m, d);
        out.roundTrip.checked++;
        if (!l) { out.roundTrip.mismatch++; if (out.roundTrip.samples.length < 5) out.roundTrip.samples.push({ solar: [y, m, d], got: null }); return; }
        const s = lunarToSolarDate(l.year, l.month, l.day, l.leap);
        if (!s || s.year !== y || s.month !== m || s.day !== d) {
          out.roundTrip.mismatch++;
          if (out.roundTrip.samples.length < 5) out.roundTrip.samples.push({ solar: [y, m, d], lunar: l, back: s });
        }
      });
    }
    /* 윤달 */
    for (let y = 1910; y <= 2040; y++) {
      const ly = lunarMonthsOf(y);
      if (!ly) continue;
      const leaps = ly.list.filter(x => x.leap);
      leaps.forEach(lm => {
        const s = lunarToSolarDate(y, lm.m, 1, true);
        out.leap.checked++;
        const back = s ? solarToLunarDate(s.year, s.month, s.day) : null;
        if (!back || !back.leap || back.month !== lm.m || back.year !== y) {
          out.leap.mismatch++;
          if (out.leap.samples.length < 5) out.leap.samples.push({ y, m: lm.m, s, back });
        }
      });
    }
    out.edge = {
      '1910-02-09': solarToLunarDate(1910, 2, 9),
      '1910-02-10': solarToLunarDate(1910, 2, 10),
      '2040-12-31': solarToLunarDate(2040, 12, 31),
      '1910-01-01': solarToLunarDate(1910, 1, 1)
    };
    /* 존재하지 않는 윤달·작은달 30일 */
    [['leap', 2025, 5, 1], ['leap', 2026, 1, 1], ['lunar', 2025, 2, 30]].forEach(([cal, y, m, d]) => {
      const v = validateInputDate(cal, y, m, d);
      out.invalid.push({ input: `${cal} ${y}-${m}-${d}`, ok: v.ok, msg: v.msg || '' });
    });
    out.outOfRange = { y1909: solarToLunarDate(1909, 5, 5), y2041: lunarMonthsOf(2041) };
    out.pageErrors = errs;
    return out;
  };

  /* ── T2 절입 경계 1초·1분·5분·30분 (v54 ④) ───────────────────────
     앱의 절입표는 분 단위다. 따라서 '직전 1초'는 직전 분(:59), '직후 1초'는
     절입 분(:00)과 같은 분이 된다. 표 정밀도 한계를 결과에 함께 적는다. */
  T.t2 = () => {
    const offsets = [
      { name: 'before1s', min: -1 },
      { name: 'before1min', min: -1 },
      { name: 'before5min', min: -5 },
      { name: 'before30min', min: -30 },
      { name: 'after1s', min: 0 },
      { name: 'after5min', min: 5 },
      { name: 'after30min', min: 30 }
    ];
    const res = {}; offsets.forEach(o => { res[o.name] = { cases: 0, wrong: 0, samples: [] }; });
    for (let y = 1910; y <= 2040; y += 4) {
      for (let m = 1; m <= 12; m++) {
        const t = getSolarTermInfo(y, m);
        const tm = t.hour * 60 + t.minute;
        offsets.forEach(o => {
          const tt = tm + o.min;
          if (tt < 0 || tt >= 1440) return;
          const at = addMinutesToYmd(y, m, t.day, Math.floor(tt / 60), tt % 60, 0);
          const pb = getMonthPillarForDate(at.y, at.m, at.d, at.h, at.mi);
          const expectBranch = (o.name.indexOf('after') === 0) ? (m % 12) : ((m + 11) % 12);
          res[o.name].cases++;
          if (pb.mBranch !== expectBranch) {
            res[o.name].wrong++;
            if (res[o.name].samples.length < 5) res[o.name].samples.push({ y, m, off: o.name, time: `${at.h}:${at.mi}`, got: pb.mBranch, exp: expectBranch });
          }
        });
      }
    }
    res.note = '표가 분 단위라 ±1초는 ±1분과 같은 판정이 됩니다(초 단위 정밀도는 표에 없음 — 한계로 보고).';
    res.pageErrors = errs;
    return res;
  };

  /* ── T3 시주 경계: 외부 참조(zoneinfo) 기대값과 대조 ─────────────
     run_time.py가 계산한 expected 배열 [{y,m,d,h,mi,exp}]을 인수로 받는다. */
  T.t3 = (expected) => {
    let cases = 0, wrong = 0; const samples = [];
    (expected || []).forEach(c => {
      if (!setBirthExact(c.y, c.m, c.d, c.h, c.mi, 'male', 'yajasi', 0)) { samples.push({ case: c, error: 'setBirth fail' }); return; }
      cases++;
      const got = currentAnalysis.hBranch;
      if (got !== c.exp) {
        wrong++;
        if (samples.length < 8) samples.push({ date: `${c.y}-${c.m}-${c.d}`, time: `${c.h}:${String(c.mi).padStart(2, '0')}`, got, exp: c.exp, dst: !!c.dst, note: String(currentAnalysis.dstNote || '').slice(0, 40) });
      }
    });
    return { cases, wrong, samples, reference: 'Python zoneinfo(Asia/Seoul) 표준시 + 서머타임 -60분', pageErrors: errs };
  };

  /* ── T4 7종 민감도 시험 (v54 ⑤⑥) ───────────────────────────────── */
  T.t4 = (nCharts) => {
    const samples = [];
    charts(nCharts || 60, 2027).forEach(c => {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) return;
      const a = currentAnalysis;
      for (let m = 1; m <= 12; m++) samples.push({ a, y: 2026, m, d: 10 });
    });
    const snap = JSON.parse(JSON.stringify(DAY_TUNE));
    const evalSet = () => samples.map(s => evaluateDayFortune(s.a, s.y, s.m, s.d));
    const restore = () => {
      const r = (o, src) => { Object.keys(src).forEach(k => { if (typeof src[k] === 'number') o[k] = src[k]; else if (src[k] && typeof src[k] === 'object') r(o[k], src[k]); }); };
      r(DAY_TUNE, snap);
    };
    const ref = evalSet();
    const metric = (per) => {
      let flip = 0, conf = 0, n = 0, nc = 0, dsum = 0, bd = 0;
      ref.forEach((r0, i) => {
        const r1 = per[i];
        if (r0.status !== r1.status) flip++;
        if (!r0.boundary && !r1.boundary) { nc++; if (r0.status !== r1.status) conf++; }
        n++; dsum += Math.abs(r1.score - r0.score);
        if (r1.boundary !== r0.boundary) bd++;
      });
      return { n, flipPct: Math.round(flip / n * 1000) / 10, confirmedFlipPct: Math.round(conf / (nc || 1) * 1000) / 10, confirmedN: nc, meanAbsDelta: Math.round(dsum / n * 100) / 100, boundaryChanged: bd };
    };
    const out = { samples: samples.length, individual: {}, category: {}, multi: {}, ablation: {}, score: {}, boundaryCases: null, repeat: null };
    /* ① 개별 가중치 ±10% */
    const leafKeys = [];
    const walk = (o, path) => Object.keys(o).forEach(k => {
      if (typeof o[k] === 'number') { if (path.length || (k !== 'scoreBase' && k !== 'scoreScale')) leafKeys.push(path.concat(k)); }
      else if (o[k] && typeof o[k] === 'object') walk(o[k], path.concat(k));
    });
    walk(DAY_TUNE, []);
    leafKeys.forEach(path => {
      const get = () => path.reduce((o, k) => o[k], DAY_TUNE);
      const set = (v) => { const parent = path.slice(0, -1).reduce((o, k) => o[k], DAY_TUNE); parent[path[path.length - 1]] = v; };
      const baseV = get();
      const res = {};
      [0.9, 1.1].forEach(f => {
        set(Math.round(baseV * f * 10000) / 10000);
        res['f' + f] = metric(evalSet());
        set(baseV);
      });
      out.individual[path.join('.')] = { base: baseV, f0_9: res['f0.9'], f1_1: res['f1.1'] };
    });
    /* ② 범주별 ±20% */
    Object.keys(DAY_TUNE.catCap).forEach(capKey => {});
    const catFields = ['rel', 'stemHap', 'stemChung', 'samhap', 'banghap', 'hapGoodBonus', 'hapOk', 'chungGeo', 'chungDong', 'chungPa'];
    catFields.forEach(k => {
      const baseV = DAY_TUNE[k];
      [0.8, 1.2].forEach(f => {
        DAY_TUNE[k] = Math.round(baseV * f * 10000) / 10000;
        out.category[k + '@' + f] = metric(evalSet());
        DAY_TUNE[k] = baseV;
      });
    });
    /* ③ 복수 동시 변경: 신호 가중 전부 ±10/20/30% (점수 환산 상수는 제외 — ⑤에서 따로 본다) */
    const scaleAll = (f) => {
      const w = (o) => Object.keys(o).forEach(k => {
        if (k === 'scoreBase' || k === 'scoreScale') return;
        if (typeof o[k] === 'number') o[k] = Math.round(o[k] * f * 10000) / 10000;
        else if (o[k] && typeof o[k] === 'object') w(o[k]);
      });
      w(DAY_TUNE);
    };
    [0.7, 0.8, 0.9, 1.1, 1.2, 1.3].forEach(f => {
      scaleAll(f); out.multi['f' + f] = metric(evalSet()); restore();
    });
    /* ④ 규칙 제거(Ablation): 범주별 가중을 0으로 */
    const ablate = {
      '관계(rel)': () => { const s = Object.assign({}, DAY_TUNE.rel); Object.keys(DAY_TUNE.rel).forEach(k => DAY_TUNE.rel[k] = 0); return () => Object.keys(s).forEach(k => DAY_TUNE.rel[k] = s[k]); },
      '천간(stem)': () => { const k = ['stemHap', 'stemChung']; const s = k.map(x => DAY_TUNE[x]); k.forEach(x => DAY_TUNE[x] = 0); return () => k.forEach((x, i) => DAY_TUNE[x] = s[i]); },
      '합(hap)': () => { const k = ['samhap', 'banghap', 'hapGoodBonus', 'hapOk', 'hapMaybe', 'hapFail', 'hapHold', 'dayHapOk', 'dayHapMaybe', 'dayHapFail', 'dayHapHold']; const s = k.map(x => DAY_TUNE[x]); k.forEach(x => DAY_TUNE[x] = 0); return () => k.forEach((x, i) => DAY_TUNE[x] = s[i]); },
      '충(chung)': () => { const k = ['chungGeo', 'chungDong', 'chungPa']; const s = k.map(x => DAY_TUNE[x]); k.forEach(x => DAY_TUNE[x] = 0); return () => k.forEach((x, i) => DAY_TUNE[x] = s[i]); }
    };
    Object.keys(ablate).forEach(name => { const undo = ablate[name](); out.ablation[name] = metric(evalSet()); undo(); });
    /* ⑤ 점수 환산 민감도: scoreScale ±10%, scoreBase ±3점 */
    const sBase = DAY_TUNE.scoreBase, sScale = DAY_TUNE.scoreScale;
    DAY_TUNE.scoreScale = Math.round(sScale * 1.1 * 10000) / 10000; out.score['scale+10%'] = metric(evalSet()); DAY_TUNE.scoreScale = Math.round(sScale * 0.9 * 10000) / 10000; out.score['scale-10%'] = metric(evalSet()); DAY_TUNE.scoreScale = sScale;
    DAY_TUNE.scoreBase = sBase + 3; out.score['base+3'] = metric(evalSet()); DAY_TUNE.scoreBase = sBase - 3; out.score['base-3'] = metric(evalSet()); DAY_TUNE.scoreBase = sBase;
    restore();
    /* ⑥ 40·60 경계 사례 */
    let in40 = 0, in60 = 0, bd = 0, bdGood = 0, bdWarn = 0, bdNeutral = 0;
    ref.forEach(e => {
      if (Math.abs(e.score - 40) <= 2) in40++;
      if (Math.abs(e.score - 60) <= 2) in60++;
      if (e.boundary) { bd++; if (e.status === 'good') bdGood++; else if (e.status === 'warn') bdWarn++; else bdNeutral++; }
    });
    out.boundaryCases = { in40, in60, boundary: bd, pct: Math.round(bd / ref.length * 1000) / 10, bdGood, bdWarn, bdNeutral, note: '경계일은 점수를 41~59로 몰아 만든 것이 아니라 40·60 문턱 ±2점·모델 충돌에서만 붙는다.' };
    /* ⑦ 반복 계산 일관성 */
    let rep = 0, repBad = 0;
    samples.slice(0, 120).forEach(s => {
      const a1 = evaluateDayFortune(s.a, s.y, s.m, s.d), a2 = evaluateDayFortune(s.a, s.y, s.m, s.d);
      rep++;
      if (a1.score !== a2.score || a1.status !== a2.status || a1.boundary !== a2.boundary || JSON.stringify(a1.basis) !== JSON.stringify(a2.basis)) repBad++;
    });
    out.repeat = { tested: rep, mismatch: repBad };
    /* 분포(중립일 편법 여부 확인) */
    const dist = { good: 0, warn: 0, neutral: 0, boundary: 0 };
    ref.forEach(e => { dist[e.status]++; if (e.boundary) dist.boundary++; });
    out.distribution = { n: ref.length, good: dist.good, warn: dist.warn, neutral: dist.neutral, boundary: dist.boundary, neutralPct: Math.round(dist.neutral / ref.length * 1000) / 10 };
    out.pageErrors = errs;
    return out;
  };

  /* ── T5 4대 모델 독립 판별·불일치 진단 (v54 ⑦⑧) ────────────────── */
  T.t5 = (nCharts) => {
    const out = { charts: 0, days: 0, yongSame: 0, statusAgree: 0, statusPartial: 0, statusDisagree: 0, causes: {}, spreadSum: 0, conflict: 0, examples: [], treeSteps: { A: 0, B: 0, C: 0, D: 0 } };
    charts(nCharts || 80, 8888).forEach(c => {
      if (!setBirth(c.y, c.m, c.d, c.h, c.g)) return;
      out.charts++;
      const a = currentAnalysis;
      [1, 4, 7, 10].forEach(m => {
        const cmp = dailyModelCompare(a, 2026, m, 15);
        out.days++;
        if (cmp.agreement === '일치') out.statusAgree++;
        else if (cmp.agreement === '부분 불일치') out.statusPartial++;
        else out.statusDisagree++;
        if (cmp.sameYong) out.yongSame++;
        out.spreadSum += cmp.scoreSpread;
        if (cmp.conflict) out.conflict++;
        cmp.causes.forEach(x => { out.causes[x.key] = (out.causes[x.key] || 0) + 1; });
        ['A', 'B', 'C', 'D'].forEach(k => { out.treeSteps[k] += (cmp[k].tree || []).length; });
        if (out.examples.length < 3 && cmp.causes.length >= 2) out.examples.push({ birth: `${c.y}-${c.m}-${c.d}`, day: `2026-${m}-15`, statuses: cmp.models.slice(0, 3).map(x => x.model + ':' + x.status + ':' + x.score), causes: cmp.causes.map(x => x.key) });
      });
    });
    out.agreePct = Math.round(out.statusAgree / out.days * 1000) / 10;
    out.partialPct = Math.round(out.statusPartial / out.days * 1000) / 10;
    out.disagreePct = Math.round(out.statusDisagree / out.days * 1000) / 10;
    out.yongSamePct = Math.round(out.yongSame / out.days * 1000) / 10;
    out.meanSpread = Math.round(out.spreadSum / out.days * 10) / 10;
    out.conflictPct = Math.round(out.conflict / out.days * 1000) / 10;
    out.pageErrors = errs;
    return out;
  };

  /* ── T6 기록 격리·최초 예측 원본·혼동행렬 (v54 ⑫) ────────────────── */
  T.t6 = () => {
    const savedKey = localStorage.getItem(REC_KEY);
    localStorage.removeItem(REC_KEY);
    const res = {};
    try {
      if (!setBirth(1952, 5, 15, 23, 'male')) return { error: 'chart fail' };
      const a1 = currentAnalysis;
      recSaveTodayPrediction(a1);
      const o1 = recLoad();
      const today = recDateStr(new Date());
      const first1 = Object.keys(o1.users).map(h => o1.users[h].first[today]).filter(Boolean)[0];
      recSaveTodayPrediction(a1);
      const o2 = recLoad();
      const u2 = Object.keys(o2.users).map(h => o2.users[h]).filter(u => u.first[today])[0];
      res.firstImmutable = !!first1 && !!u2.first[today] && first1.key === u2.first[today].key && u2.first[today].score === first1.score;
      res.postHocExcluded = { postHoc: Object.keys(u2.preds).filter(k => u2.preds[k].postHoc).length, preCount: recStatsOf(o2).preCount };
      /* 다른 사용자 */
      if (!setBirth(1961, 3, 2, 4, 'female')) return { error: 'chart2 fail' };
      const a2 = currentAnalysis;
      recSaveTodayPrediction(a2);
      const o3 = recLoad();
      res.users = { count: Object.keys(o3.users).length, labels: Object.keys(o3.users).map(h => o3.users[h].label), hashes: Object.keys(o3.users) };
      const h1 = recUserHash(a1), h2 = recUserHash(a2);
      res.isolated = h1 !== h2 && !!o3.users[h1] && !!o3.users[h2] && Object.keys(o3.users[h1].first).length === 1 && Object.keys(o3.users[h2].first).length === 1;
      /* 혼동행렬 수학 검증: TP2 FP1 FN1 TN2 unknown1 noPred1 */
      const u = recBlankUser('test', '혼동행렬');
      const mk = (date, status, marks) => ({ key: 'k' + date, date, status, marks: marks || { contract: '◎ 최적', meeting: '○ 무난', health: '○ 무난', travel: '○ 무난' }, createdAt: '2026-12-01T00:00:00Z', version: 'test' });
      u.first['2026-12-01'] = mk('2026-12-01', 'good');
      u.first['2026-12-02'] = mk('2026-12-02', 'good');
      u.first['2026-12-03'] = mk('2026-12-03', 'good');
      u.first['2026-12-04'] = mk('2026-12-04', 'warn', { contract: '△ 보류', meeting: '△ 보류', health: '△ 보류', travel: '△ 보류' });
      u.first['2026-12-05'] = mk('2026-12-05', 'warn', { contract: '△ 보류', meeting: '△ 보류', health: '△ 보류', travel: '△ 보류' });
      u.first['2026-12-06'] = mk('2026-12-06', 'good');
      u.first['2026-12-07'] = mk('2026-12-07', 'neutral', { contract: '○ 무난', meeting: '○ 무난', health: '○ 무난', travel: '○ 무난' });
      u.logs = [
        { date: '2026-12-01', field: 'contract', outcome: 'hit' },
        { date: '2026-12-02', field: 'contract', outcome: 'hit' },
        { date: '2026-12-03', field: 'contract', outcome: 'miss' },
        { date: '2026-12-04', field: 'contract', outcome: 'hit' },
        { date: '2026-12-05', field: 'contract', outcome: 'none' },
        { date: '2026-12-06', field: 'contract', outcome: 'none' },
        { date: '2026-12-07', field: 'contract', outcome: 'unknown' },
        { date: '2026-11-30', field: 'contract', outcome: 'hit' }
      ];
      const cm = recConfusionOf(u);
      res.confusion = { TP: cm.TP, FP: cm.FP, FN: cm.FN, TN: cm.TN, unknown: cm.unknown, noPred: cm.noPred, accuracy: cm.accuracy, precision: cm.precision, recall: cm.recall, specificity: cm.specificity, balanced: cm.balanced, fpr: cm.fpr, judgedPct: cm.judgedPct };
      res.confusionCorrect = cm.TP === 2 && cm.FP === 2 && cm.FN === 1 && cm.TN === 1 && cm.unknown === 1 && cm.noPred === 1;
    } finally {
      localStorage.removeItem(REC_KEY);
      if (savedKey) localStorage.setItem(REC_KEY, savedKey);
    }
    res.pageErrors = errs;
    return res;
  };

  /* ── T7 입력 구분·출생 이전 차단 (v54 ②) ───────────────────────── */
  T.t7 = () => {
    const out = {};
    if (!setBirth(2028, 5, 10, 4, 'male')) return { error: 'fail' };
    out.structural = { inputClass: currentAnalysis.inputClass, note: (currentAnalysis.inputNotice || '').slice(0, 40) };
    out.beforeBirth = evaluateDayFortune(currentAnalysis, 2026, 12, 7);
    out.beforeBirth = { blocked: out.beforeBirth.blocked, label: out.beforeBirth.label, score: out.beforeBirth.score };
    out.afterBirth = (() => { const e = evaluateDayFortune(currentAnalysis, 2028, 6, 1); return { blocked: !!e.blocked, score: e.score }; })();
    if (!setBirth(1952, 5, 15, 23, 'male')) return { error: 'fail2' };
    out.real = { inputClass: currentAnalysis.inputClass, note: currentAnalysis.inputNotice || '' };
    /* 범위 밖 */
    const ySel = document.getElementById('birthYear');
    const opt = document.createElement('option'); opt.value = '1899'; ySel.appendChild(opt);
    ySel.value = '1899';
    const ok = runSajuDiagnosis({ quiet: true });
    out.outOfRange = { accepted: ok, err: document.getElementById('inputErrorBox').textContent.slice(0, 40) };
    return out;
  };

  /* ── T8 70,000명 회귀 ───────────────────────────────────────────── */
  T.t8init = () => { window.__t8 = { n: 0, setFail: 0, err: 0, badPillar: 0, badEl: 0, blocked: 0, errSamples: [] }; };
  T.t8chunk = (count, seed) => {
    const st = window.__t8;
    let x = seed >>> 0;
    const rnd = () => { x = (x * 1664525 + 1013904223) >>> 0; return x / 4294967296; };
    for (let i = 0; i < count; i++) {
      const y = 1900 + Math.floor(rnd() * 141), m = 1 + Math.floor(rnd() * 12), d = 1 + Math.floor(rnd() * 28), h = 2 * Math.floor(rnd() * 12), g = rnd() < 0.5 ? 'male' : 'female';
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
        const e = evaluateDayFortune(a, 2026, 6, 15);
        if (e.blocked) st.blocked++;
        if (e.blocked === false && !(e.score >= 0 && e.score <= 100)) { st.err++; if (st.errSamples.length < 5) st.errSamples.push('score ' + [y, m, d, h].join('-')); }
      } catch (e) {
        st.err++;
        if (st.errSamples.length < 5) st.errSamples.push(String(e).slice(0, 120) + ' / ' + [y, m, d, h].join('-'));
      }
    }
    return Object.assign({}, st);
  };

  /* ── T9 결정성·불변식 ──────────────────────────────────────────── */
  T.t9 = () => {
    if (!setBirth(1952, 5, 15, 23, 'male')) return { error: 'fail' };
    const a = currentAnalysis;
    let mismatch = 0, sumMismatch = 0, scoreMismatch = 0, capViol = 0;
    for (let m = 1; m <= 12; m++) {
      const e1 = evaluateDayFortune(a, 2026, m, 21), e2 = evaluateDayFortune(a, 2026, m, 21);
      if (e1.score !== e2.score || e1.status !== e2.status || e1.boundary !== e2.boundary) mismatch++;
      const s = e1.basis.reduce((t, b) => t + b[0], 0);
      if (Math.abs(s - e1.sigTotal) > 0.02) sumMismatch++;
      const expect = Math.max(0, Math.min(100, Math.round(DAY_TUNE.scoreBase + s * DAY_TUNE.scoreScale)));
      if (expect !== e1.score) scoreMismatch++;
      const cats = {};
      e1.basis.forEach(b => { cats[b[2]] = (cats[b[2]] || 0) + b[0]; });
      Object.keys(cats).forEach(k => { const cap = DAY_TUNE.catCap[k]; if (cap && Math.abs(cats[k]) > cap + 1e-9) capViol++; });
    }
    return { days: 12, determinismMismatch: mismatch, sumMismatch, scoreMismatch, capViolations: capViol, pageErrors: errs };
  };


  /* ── T10 고전 원전 명식 대조 · 3분할 블라인드 (v54 ⑪) ─────────────
     자평진전 부집명례(원전 수록 명조) 91기를 격국별로 옮긴 자료(classics-japyeong.json)를
     간지 그대로 앱에 넣어, 앱이 매긴 격국과 원전의 격국 분류가 맞는지 센다.
     명조는 생년월일이 아니라 간지 8자만 있으므로, 그 간지가 성립하는 실제 날짜를
     앱의 만세력으로 역산해 넣는다(간지가 같으면 원국이 같다).
     A(개발) / B(검증) / C(최종 독립)로 이름 해시로 나누고, C는 규칙 확정 뒤 1회만 평가한다. */
  function pillarDate(ps) {
    const S = '甲乙丙丁戊己庚辛壬癸', B = '子丑寅卯辰巳午未申酉戌亥';
    const [ys, yb] = [S.indexOf(ps[0][0]), B.indexOf(ps[0][1])];
    const [ms, mb] = [S.indexOf(ps[1][0]), B.indexOf(ps[1][1])];
    const [ds, db] = [S.indexOf(ps[2][0]), B.indexOf(ps[2][1])];
    const [hs, hb] = [S.indexOf(ps[3][0]), B.indexOf(ps[3][1])];
    if ([ys, yb, ms, mb, ds, db, hs, hb].some(v => v < 0)) return null;
    for (let y = 1900; y <= 2040; y++) {
      if (((y - 4) % 10 + 10) % 10 !== ys) continue;
      if (((y - 4) % 12 + 12) % 12 !== yb) continue;
      for (let m = 1; m <= 12; m++) {
        const dim = new Date(y, m, 0).getDate();
        for (let d = 1; d <= dim; d++) {
          const mp = getMonthPillarForDate(y, m, d, 12, 0);
          if (mp.sajuYear !== y || mp.mStem !== ms || mp.mBranch !== mb) continue;
          const dp = getDayPillar(y, m, d);
          if (dp.stem !== ds || dp.branch !== db) continue;
          const h = hb === 0 ? 0 : hb * 2;
          const madeStem = ((ds % 5) * 2 + hb) % 10;
          if (madeStem !== hs) continue;
          return { y, m, d, h, jasi: hb === 0 };
        }
      }
    }
    return null;
  }
  const CLASSIC_MAP = {
    '正官格': ['정관격'], '雜氣正官': ['정관격'], '財格': ['정재격', '편재격'], '印格': ['정인격', '편인격'],
    '食神格': ['식신격'], '偏官格': ['편관격'], '傷官格': ['상관격'], '陽刃格': ['양인격'], '建祿格': ['건록격'],
    '雜格': ['특수격'], '倒沖格': ['특수격'], '朝陽格': ['특수격'], '合祿格': ['특수격'], '井欄格': ['특수격'], '遙合格': ['특수격'], '刑合格': ['특수격']
  };
  function hashSplit(name) {
    let h = 0;
    for (let i = 0; i < name.length; i++) h = (h * 31 + name.charCodeAt(i)) >>> 0;
    const r = h % 10;
    return r < 4 ? 'A' : (r < 7 ? 'B' : 'C');
  }
  T.t10 = (chartsIn) => {
    const out = { total: chartsIn.length, found: 0, notFound: [], bySplit: { A: { n: 0, ok: 0 }, B: { n: 0, ok: 0 }, C: { n: 0, ok: 0 } }, special: { n: 0, ok: 0 }, confusion: {}, examples: [] };
    chartsIn.forEach(c => {
      const dt = pillarDate(c.pillars);
      if (!dt) { out.notFound.push({ name: c.name, pillars: c.pillars }); return; }
      out.found++;
      if (!setBirth(dt.y, dt.m, dt.d, dt.h, 'male', 'solar')) { out.notFound.push({ name: c.name, reason: 'setBirth' }); return; }
      const a = currentAnalysis;
      const nm = String(a.gyeokgukName || '');
      const isSpecial = /특수|종격|전왕|화격/.test(nm);
      const want = CLASSIC_MAP[c.cat] || [];
      const ok = isSpecial ? want.indexOf('특수격') >= 0 : want.some(w => nm.indexOf(w) >= 0);
      const key = c.cat + ' → ' + (isSpecial ? '특수격' : nm.slice(0, 3));
      out.confusion[key] = (out.confusion[key] || 0) + 1;
      if (want.indexOf('특수격') >= 0 && isSpecial) { out.special.n++; out.special.ok++; return; }
      const sp = hashSplit(c.name);
      out.bySplit[sp].n++;
      if (ok) out.bySplit[sp].ok++;
      if (!ok && out.examples.length < 8) out.examples.push({ name: c.name, cat: c.cat, app: nm, date: `${dt.y}-${dt.m}-${dt.d}`, pillars: c.pillars });
    });
    ['A', 'B', 'C'].forEach(k => { out.bySplit[k].pct = out.bySplit[k].n ? Math.round(out.bySplit[k].ok / out.bySplit[k].n * 1000) / 10 : null; });
    out.pageErrors = errs;
    return out;
  };

  T.setBirth = setBirth;
  T.charts = charts;
  T.recStats = () => recStatsOf(recLoad());
  return T;
})()
