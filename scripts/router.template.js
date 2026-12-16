// Keep inference consistent with backend/routing.py. No network or persistent state.
(() => {
  "use strict";
  const model = /*MODEL*/null;
  const ignore = new Set(model.ignore.split(" "));
  function trigrams(word) {
    const s = "^" + word;
    const result = new Set();
    for (let i = 0; i + 2 < s.length; i++) result.add(s.slice(i, i + 3));
    return [...result];
  }
  const sum = (grams) => grams.reduce((n, g) => n + model.weight[g], 0);
  const examples = model.rows.map(([departmentId, topic, example, grams]) => ({
    departmentId, topic, example, grams, normSq: sum(grams)
  }));
  function predict(text) {
    const words = text.toLowerCase().replaceAll("ё", "е").match(/[а-я]{3,}/g) || [];
    const tokens = [...new Set(words.filter(w => (w.length > 3 || model.short.includes(w)) && !ignore.has(w)))];
    if (tokens.length < 2) return null;
    const parts = tokens.map(trigrams);
    const query = new Set(parts.flat().filter(g => model.weight[g]));
    const normSq = sum([...query]);
    if (!normSq) return null;
    const best = new Map();
    for (const row of examples) {
      const common = row.grams.filter(g => query.has(g));
      const score = sum(common) / Math.sqrt(normSq * row.normSq);
      if (!best.has(row.departmentId) || score > best.get(row.departmentId).score)
        best.set(row.departmentId, {row, score, common});
    }
    const [first, next] = [...best.values()].sort((a,b) => b.score - a.score);
    if (!first.row.departmentId || first.score < model.threshold || (next && first.score - next.score < model.margin))
      return null;
    const evidence = new Set(first.common);
    if (parts.filter(gs => gs.filter(g => evidence.has(g)).length >= gs.length / 2).length < 2)
      return null;
    const {departmentId, topic, example} = first.row;
    return {departmentId, topic, example, reason: model.reason, score: +first.score.toFixed(6)};
  }
  window.NesterovRouter = Object.freeze({ predict });
})();
