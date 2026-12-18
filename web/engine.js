/* The rules of app/engine.py for the browser. tests/test_engine.py checks that both give the same answers. */
const SecondRing = (() => {
  const T = {
 "DELAYS": {
  "emergency": [
   3600,
   86400
  ],
  "quote": [
   86400,
   259200,
   604800
  ],
  "booking": [
   86400,
   259200
  ],
  "maintenance": [
   259200,
   604800
  ],
  "unclear": [
   86400,
   259200
  ],
  "not_customer": []
 },
 "DANGER": [
  "emergency",
  "urgent",
  "gas smell",
  "smell gas",
  "smell of gas",
  "sparks",
  "smoke",
  "flooding",
  "burst"
 ],
 "TRADES": {
  "plumbing": [
   "pipe",
   "pipes",
   "sink",
   "toilet",
   "water",
   "drain",
   "faucet",
   "tap",
   "leak",
   "valve",
   "shower",
   "sewage",
   "bathroom"
  ],
  "heating and cooling": [
   "heat",
   "heating",
   "furnace",
   "boiler",
   "air",
   "conditioning",
   "thermostat",
   "pump",
   "filter"
  ],
  "electrical": [
   "electrical",
   "outlet",
   "outlets",
   "panel",
   "breaker",
   "light",
   "switch",
   "wiring",
   "rewire",
   "sparks",
   "power"
  ],
  "roofing": [
   "roof",
   "shingles",
   "gutter",
   "gutters",
   "siding",
   "storm"
  ]
 },
 "FIRST": {
  "emergency": "Hi {name}, this is {company}. We have your message about the {trade} problem and a person on our team is looking at it now. If anyone is in danger, leave the building and call 911 first. What is the best number and address for you?",
  "quote": "Hi {name}, thanks for asking {company} about your {trade} project. To prepare an estimate, could you send a photo and the approximate size or age of what needs work? A person on our team will then confirm the price with you.",
  "booking": "Hi {name}, thanks for contacting {company} about your {trade} visit. Which two times suit you best this week, morning or afternoon? We will confirm one of them with you.",
  "maintenance": "Hi {name}, thanks for contacting {company}. We can help with regular {trade} service. When was the last service done, and how many units do you have?",
  "unclear": "Hi {name}, thanks for contacting {company}. Could you tell us a little more about what you need help with? A person on our team will read your answer."
 },
 "NEXT": {
  "emergency": [
   "Hi {name}, {company} again. Is the problem under control? Reply here and we will arrange help.",
   "Hi {name}, we have not heard back about the urgent problem. Do you still need a visit?"
  ],
  "quote": [
   "Hi {name}, {company} here. Did you get a chance to take that photo? One picture is enough for us to start your estimate.",
   "Hi {name}, do you have any questions about the {trade} estimate? Reply here and a person will answer.",
   "Hi {name}, this is our last message about the {trade} estimate. If you need us later, just reply here."
  ],
  "booking": [
   "Hi {name}, {company} here. Would you still like a visit? Send one time that suits you and we will check it.",
   "Hi {name}, this is our last message about the visit. Reply here whenever you are ready to book."
  ],
  "maintenance": [
   "Hi {name}, {company} here. Would you like us to suggest a date for your {trade} service?",
   "Hi {name}, this is our last reminder about the {trade} service. Reply here if you would like a date."
  ],
  "unclear": [
   "Hi {name}, {company} here. We would like to help. What is the problem, and where is it?",
   "Hi {name}, this is our last message for now. Reply here whenever you need us."
  ]
 }
};
  const SURE = 0.6, r4 = x => Math.round(x * 1e4) / 1e4;
  const wordsOf = t => t.toLowerCase().replace(/['\u2019]/g, "").match(/[a-z]+/g) || [];
  const stem = w => {
    for (const end of ["ing", "ed", "es", "s"]) if (w.endsWith(end) && w.length - end.length >= 3 && !w.endsWith("ss")) return w.slice(0, -end.length);
    return w.length > 4 && w.endsWith("e") ? w.slice(0, -1) : w;
  };
  const tokens = t => { const w = wordsOf(t).map(stem); return w.concat(w.slice(1).map((b, i) => w[i] + "_" + b)); };
  function classify(text, m) {
    const index = m.index || (m.index = new Map(m.vocab.map((w, i) => [w, i])));
    const known = [...new Set(tokens(text).filter(w => index.has(w)))].sort();
    const scale = 1 / Math.sqrt(Math.max(known.length, 1));
    const hidden = m.b1.map((b, j) => Math.tanh(b + known.reduce((s, w) => s + m.w1[index.get(w)][j], 0) * scale));
    const z = m.b2.map((b, k) => b + hidden.reduce((s, h, j) => s + h * m.w2[j][k], 0));
    const top = Math.max(...z), e = z.map(v => Math.exp(v - top)), sum = e.reduce((a, b) => a + b), probs = e.map(v => v / sum);
    const best = probs.indexOf(Math.max(...probs)), words = wordsOf(text), flat = words.join(" ");
    let intent = m.intents[best], sure = probs[best];
    const danger = T.DANGER.find(d => flat.includes(d)) || null;
    if (danger && intent !== "emergency") { intent = "emergency"; sure = 1; } else if (!danger && sure < SURE) intent = "unclear";
    const score = Object.entries(T.TRADES).map(([t, keys]) => [t, words.filter(w => keys.includes(w)).length]);
    const most = Math.max(...score.map(s => s[1])), trade = most ? score.find(s => s[1] === most)[0] : "general repair";
    return { intent, guess: m.intents[best], confidence: r4(sure), probs: probs.map(r4), hidden: hidden.map(r4), words: known, trade, danger, check: intent === "unclear" };
  }
  function draft(intent, step, name, trade, company) {
    if (intent === "not_customer" || step > T.NEXT[intent].length) return null;
    const v = { name: name.trim().split(/\s+/)[0] || "there", trade, company };
    return (step ? T.NEXT[intent][step - 1] : T.FIRST[intent]).replace(/\{(\w+)\}/g, (_, k) => v[k]);
  }
  function problems(t) {
    const out = [];
    if (!t.trim()) out.push("The message is empty.");
    if (t.length > 480) out.push("The message is longer than 480 characters.");
    if (/[$€£]\s*\d|\b\d[\d,.]*\s*(dollars?|usd|euros?|bucks)\b/i.test(t)) out.push("It states a price. Prices come from a person, not from this tool.");
    if (/\bguarantee(d|s)?\b/i.test(t)) out.push("It promises a guarantee.");
    if (/[{}]/.test(t)) out.push("It has an empty placeholder.");
    return out;
  }
  return { classify, draft, problems, stem, DELAYS: T.DELAYS };
})();
if (typeof module !== "undefined") module.exports = SecondRing;
