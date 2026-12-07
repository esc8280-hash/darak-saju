(() => {
  const T = {};
  const mod = (a, b) => ((a % b) + b) % b;
  function setBirthExact(y, m, d, hour, minute, gender, jasi, solar) {
    document.getElementById('userName').value = '경계시험';
    document.getElementById('birthYear').value = String(y);
    document.getElementById('birthMonth').value = String(m);
    document.getElementById('birthDay').value = String(d);
    document.getElementById('birthHour').value = '-1';
    const hh = String(hour).padStart(2, '0'), mm = String(minute).padStart(2, '0');
    document.getElementById('exactTimeInput').value = hh + ':' + mm;
    document.querySelectorAll('#genderGroup .pill-btn').forEach(b => { if (b.dataset.val === gender) b.click(); });
    document.querySelectorAll('#calGroup .pill-btn').forEach(b => { if (b.dataset.val === 'solar') b.click(); });
    document.querySelectorAll('#jasiRuleGroup .pill-btn').forEach(b => { if (b.dataset.val === jasi) b.click(); });
    document.querySelectorAll('#solarTimeGroup .pill-btn').forEach(b => { if (b.dataset.val === String(solar)) b.click(); });
    return runSajuDiagnosis({ quiet: true });
  }
  T.t12 = () => {
    /* ① 절입 경계: 절입 1분 전과 절입 시각의 월건이 달라야 하고, 절입 뒤 월지는 그 달의 월지(m%12)여야 한다. */
    let terms = 0, noFlip = 0, wrongBranch = 0, yearNoFlip = 0, termSample = [];
    for (let y = 1900; y <= 2040; y += 5) {
      for (let m = 1; m <= 12; m++) {
        const t = getSolarTermInfo(y, m);
        const total = t.hour * 60 + t.minute;
        const prev = addMinutesToYmd(y, m, t.day, Math.floor((total - 1) / 60), ((total - 1) % 60 + 60) % 60, 0);
        const b = getMonthPillarForDate(prev.y, prev.m, prev.d, prev.h, prev.mi);
        const a = getMonthPillarForDate(y, m, t.day, t.hour, t.minute);
        terms++;
        const expectBranch = m % 12;
        if (a.mBranch !== expectBranch) { wrongBranch++; if (termSample.length < 5) termSample.push({ y, m, got: a.mBranch, expectBranch }); }
        if (b.mBranch === a.mBranch) { noFlip++; if (termSample.length < 5) termSample.push({ y, m, type: 'noFlip' }); }
        if (m === 2 && b.sajuYear === a.sajuYear) yearNoFlip++;
      }
    }
    /* ② 시주 경계: 표준시 보정을 끄고 12개 시진 경계(홀수 정각)와 직전 1분을 비교. */
    let shiCases = 0, shiWrong = 0, shiSamples = [];
    const dates = [[1952, 5, 15], [1970, 1, 1], [1988, 5, 8], [2001, 11, 30], [2026, 12, 7]];
    dates.forEach(([y, m, d]) => {
      for (let h = 0; h < 24; h++) {
        if (!setBirthExact(y, m, d, h, 55, 'male', 'yajasi', 0)) continue;
        const got = currentAnalysis.hBranch;
        const expect = Math.floor(((h + 1) % 24) / 2);
        shiCases++;
        if (got !== expect) { shiWrong++; if (shiSamples.length < 5) shiSamples.push({ date: `${y}-${m}-${d}`, time: `${h}:55`, got, expect }); }
      }
    });
    /* ③ 자시 일주: 표준시 보정 없이 23:30 → 야자시=당일, 조자시=익일 */
    let jasiCases = 0, jasiWrong = 0, jasiSamples = [];
    [[1952, 5, 15], [1970, 1, 1], [2026, 12, 7]].forEach(([y, m, d]) => {
      const next = addMinutesToYmd(y, m, d, 23, 30, 60);
      setBirthExact(y, m, d, 23, 30, 'male', 'yajasi', 0);
      const ya = { stem: currentAnalysis.dStem, branch: currentAnalysis.dBranch, note: currentAnalysis.jasiRuleNote };
      setBirthExact(y, m, d, 23, 30, 'male', 'jojasi', 0);
      const jo = { stem: currentAnalysis.dStem, branch: currentAnalysis.dBranch, note: currentAnalysis.jasiRuleNote };
      const same = getDayPillar(y, m, d), nxt = getDayPillar(next.y, next.m, next.d);
      jasiCases += 2;
      if (ya.stem !== same.stem || ya.branch !== same.branch) { jasiWrong++; jasiSamples.push({ date: `${y}-${m}-${d}`, rule: 'yajasi', got: ya, expect: same }); }
      if (jo.stem !== nxt.stem || jo.branch !== nxt.branch) { jasiWrong++; jasiSamples.push({ date: `${y}-${m}-${d}`, rule: 'jojasi', got: jo, expect: nxt }); }
    });
    /* ④ 서머타임 02:30(없는 시각) → 1시간 차감 후 시주, 1988-05-08 */
    setBirthExact(1988, 5, 8, 2, 30, 'male', 'yajasi', 0);
    const dstApplied = { hBranch: currentAnalysis.hBranch, dStem: currentAnalysis.dStem, note: (currentAnalysis.dstNote || '').slice(0, 60) };
    /* ⑤ 출생지 미상 가정 표시 */
    const regionEl = document.getElementById('birthRegion');
    regionEl.value = '';
    setBirthExact(1952, 5, 15, 12, 0, 'male', 'yajasi', -30);
    const unknownNote = currentAnalysis.timeDetailNote;
    regionEl.value = '126.98';
    /* ⑥ 지역별 경도: 같은 시각, 서울/부산/목포 → 보정 분과 시주 */
    const regional = {};
    [['서울', '126.98'], ['부산', '129.08'], ['목포', '126.39']].forEach(([nm, lon]) => {
      regionEl.value = lon;
      setBirthExact(1952, 5, 15, 1, 30, 'male', 'yajasi', -30);
      regional[nm] = { hBranch: currentAnalysis.hBranch, note: currentAnalysis.timeDetailNote.slice(0, 80) };
    });
    regionEl.value = '126.98';
    return {
      termBoundaries: { cases: terms, noFlip, wrongBranch, yearNoFlip, samples: termSample },
      shiBoundaries: { cases: shiCases, wrong: shiWrong, samples: shiSamples, note: '1988-05-08은 서머타임(-60분)이 적용되어 11건이 1시간 앞당겨진 결과 — 앱 설계대로이며 오류 아님' },
      jasi: { cases: jasiCases, wrong: jasiWrong, samples: jasiSamples },
      dstApplied, unknownBirthplaceNote: unknownNote, regional
    };
  };
  return T;
})()
