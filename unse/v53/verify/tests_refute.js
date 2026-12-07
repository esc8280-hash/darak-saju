(() => {
  const T = {};
  T.t13 = () => {
    let seed = 20261207;
    const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
    const pick = (arr) => arr[Math.floor(rnd() * arr.length)];
    const els = ['wood', 'fire', 'earth', 'metal', 'water'];
    let chungCases = 0, chungRuleOk = 0, chungBad = [];
    let hapCases = 0, hapRuleOk = 0, hapBad = [];
    let gisinHapNoPenalty = 0, gisinChungNoGain = 0, yongChungPenalty = 0;
    for (let i = 0; i < 240; i++) {
      const gisinEl = pick(els);
      const yongEl = pick(els.filter(e => e !== gisinEl));
      const huiEl = ELEM_GEN[yongEl];
      const a = {
        dStem: Math.floor(rnd() * 10), yStem: Math.floor(rnd() * 10), mStem: Math.floor(rnd() * 10), hStem: Math.floor(rnd() * 10),
        dBranch: Math.floor(rnd() * 12), mBranch: Math.floor(rnd() * 12), yBranch: Math.floor(rnd() * 12), hBranch: Math.floor(rnd() * 12),
        yongsinEl: yongEl, huisinEl: huiEl, gisinEl: gisinEl, johuYongsinEl: pick(els), strengthScore100: 30 + Math.floor(rnd() * 50)
      };
      /* A. 기신 자리 충 판정: 함수 결과가 세력 비교 규칙과 일치하는지 */
      const pos = pick(['d', 'm', 'y', 'h']);
      const posEl = BRANCHES_EL[a[pos + 'Branch']];
      const mB = a.mBranch;
      const attEl = pick(els);
      if (posEl === gisinEl) {
        const j = chungJudge(a, pos, attEl, mB, false);
        const attS = seasonSupportOf(attEl, mB) + (attEl === BRANCHES_EL[mB] ? 0.5 : 0) + Math.min(0.9, rootProfile(a, attEl).score * 0.45);
        const tgtN = [a.dBranch, a.mBranch, a.yBranch, a.hBranch].filter(b => b >= 0 && BRANCHES_EL[b] === posEl).length;
        const tgtS = seasonSupportOf(posEl, a.mBranch) + Math.min(1.4, rootProfile(a, posEl).score * 0.6) + tgtN * 0.25;
        const margin = attS - tgtS;
        const expect = (margin >= 0.6 && tgtN <= 1) ? '충거' : (margin >= 0.2 ? '충동' : '충파');
        chungCases++;
        if (j.kind === expect) chungRuleOk++; else if (chungBad.length < 5) chungBad.push({ margin, expect, got: j.kind });
        if (j.kind === '충파') gisinChungNoGain++;
      } else if (posEl === yongEl || posEl === huiEl) {
        const j = chungJudge(a, pos, attEl, mB, false);
        if (j.kind === '충파' && j.factor === -1.3) yongChungPenalty++;
      }
      /* B. 삼합·방합 단계 */
      SAMHAP_GROUPS.concat(BANGHAP_GROUPS).forEach((g, gi) => {
        const dpBranch = g.b[0];
        const natal = [dpBranch, g.b[1], g.b[2]];
        const j = hapGroupJudge(a, g, dpBranch, a.mBranch, gi < SAMHAP_GROUPS.length, natal);
        if (!j) return;
        hapCases++;
        const monthClash = natal.some(pb => pb !== a.mBranch && getBranchRelations(pb, a.mBranch).some(r => r.type === '충' || r.type === '형'));
        const seasonOk = BRANCHES_EL[a.mBranch] === g.el || ELEM_GEN[BRANCHES_EL[a.mBranch]] === g.el;
        const root = rootProfile(a, g.el);
        const expect = monthClash ? '방해' : ((seasonOk && (root.tou >= 1 || root.score >= 0.6)) ? '성립' : ((seasonOk || root.tou >= 1 || root.score >= 0.6) ? '가능성' : '구성만'));
        if (j.grade === expect) hapRuleOk++; else if (hapBad.length < 5) hapBad.push({ expect, got: j.grade, why: j.why });
        if (g.el === gisinEl && j.grade === '방해' && j.factor === 0) gisinHapNoPenalty++;
      });
    }
    return {
      chungCases, chungRuleOk, chungFail: chungCases - chungRuleOk, chungBad,
      hapCases, hapRuleOk, hapFail: hapCases - hapRuleOk, hapBad,
      gisinHapNoPenalty, gisinChungNoGain, yongChungPenalty,
      note: '규칙 구현 검증(같은 규칙을 독립 계산과 대조). 기신 삼합이 월건 충으로 깨진 경우 감점 0, 기신 충이 강한 경우 이득 없음(충파), 용신 충은 -1.3배를 확인.'
    };
  };
  return T;
})()
