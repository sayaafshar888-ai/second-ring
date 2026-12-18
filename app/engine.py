"""Pure rules: read an enquiry, write a draft, check it. No database and no clock in here."""
import json, math, re
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parents[1] / "web" / "model.json"
HOUR = 3600
# Seconds between one sent message and the next follow-up.
DELAYS = {"emergency": [HOUR, 24 * HOUR], "quote": [24 * HOUR, 72 * HOUR, 168 * HOUR],
          "booking": [24 * HOUR, 72 * HOUR], "maintenance": [72 * HOUR, 168 * HOUR], "unclear": [24 * HOUR, 72 * HOUR], "not_customer": []}
SURE = 0.6  # below this the type is "unclear": ask the customer, never guess and never drop the message
# An emergency is worth a false alarm, so these words win over the network.
DANGER = ["emergency", "urgent", "gas smell", "smell gas", "smell of gas", "sparks", "smoke", "flooding", "burst"]
TRADES = {"plumbing": "pipe pipes sink toilet water drain faucet tap leak valve shower sewage bathroom".split(),
          "heating and cooling": "heat heating furnace boiler air conditioning thermostat pump filter".split(),
          "electrical": "electrical outlet outlets panel breaker light switch wiring rewire sparks power".split(),
          "roofing": "roof shingles gutter gutters siding storm".split()}

def words_of(text):
    return re.findall(r"[a-z]+", text.lower().replace("'", "").replace("\u2019", ""))

def stem(w):
    """Join forms of one word: leaks, leaking and leaked all become leak."""
    for end in ("ing", "ed", "es", "s"):
        if w.endswith(end) and len(w) - len(end) >= 3 and not w.endswith("ss"):
            return w[: -len(end)]
    return w[:-1] if len(w) > 4 and w.endswith("e") else w

def tokens(text):
    """Stemmed words plus pairs of neighbours, so "no heat" is more than "no" and "heat"."""
    w = [stem(x) for x in words_of(text)]
    return w + [a + "_" + b for a, b in zip(w, w[1:])]

def load_model(path=MODEL_PATH):
    return json.loads(Path(path).read_text())

def classify(text, model):
    index = {w: i for i, w in enumerate(model["vocab"])}
    known = sorted({w for w in tokens(text) if w in index})
    scale = 1 / math.sqrt(max(len(known), 1))
    hidden = [math.tanh(b + sum(model["w1"][index[w]][j] for w in known) * scale) for j, b in enumerate(model["b1"])]
    z = [b + sum(h * model["w2"][j][k] for j, h in enumerate(hidden)) for k, b in enumerate(model["b2"])]
    top = max(z); e = [math.exp(v - top) for v in z]; s = sum(e)
    probs = [v / s for v in e]
    best = max(range(len(probs)), key=probs.__getitem__)
    intent, sure = model["intents"][best], probs[best]
    flat = " ".join(words_of(text))
    danger = next((d for d in DANGER if d in flat), None)
    if danger and intent != "emergency":
        intent, sure = "emergency", 1.0
    elif not danger and sure < SURE:
        intent = "unclear"
    words = words_of(text)
    score = {t: sum(w in keys for w in words) for t, keys in TRADES.items()}
    trade = max(score, key=score.get) if any(score.values()) else "general repair"
    return dict(intent=intent, guess=model["intents"][best], confidence=round(sure, 4), probs=[round(p, 4) for p in probs],
                hidden=[round(h, 4) for h in hidden], words=known, trade=trade, danger=danger,
                check=intent == "unclear")

FIRST = {
"emergency": "Hi {name}, this is {company}. We have your message about the {trade} problem and a person on our team is looking at it now. If anyone is in danger, leave the building and call 911 first. What is the best number and address for you?",
"quote": "Hi {name}, thanks for asking {company} about your {trade} project. To prepare an estimate, could you send a photo and the approximate size or age of what needs work? A person on our team will then confirm the price with you.",
"booking": "Hi {name}, thanks for contacting {company} about your {trade} visit. Which two times suit you best this week, morning or afternoon? We will confirm one of them with you.",
"maintenance": "Hi {name}, thanks for contacting {company}. We can help with regular {trade} service. When was the last service done, and how many units do you have?",
"unclear": "Hi {name}, thanks for contacting {company}. Could you tell us a little more about what you need help with? A person on our team will read your answer.",
}
NEXT = {
"emergency": ["Hi {name}, {company} again. Is the problem under control? Reply here and we will arrange help.",
              "Hi {name}, we have not heard back about the urgent problem. Do you still need a visit?"],
"quote": ["Hi {name}, {company} here. Did you get a chance to take that photo? One picture is enough for us to start your estimate.",
          "Hi {name}, do you have any questions about the {trade} estimate? Reply here and a person will answer.",
          "Hi {name}, this is our last message about the {trade} estimate. If you need us later, just reply here."],
"booking": ["Hi {name}, {company} here. Would you still like a visit? Send one time that suits you and we will check it.",
            "Hi {name}, this is our last message about the visit. Reply here whenever you are ready to book."],
"maintenance": ["Hi {name}, {company} here. Would you like us to suggest a date for your {trade} service?",
                "Hi {name}, this is our last reminder about the {trade} service. Reply here if you would like a date."],
"unclear": ["Hi {name}, {company} here. We would like to help. What is the problem, and where is it?",
            "Hi {name}, this is our last message for now. Reply here whenever you need us."],
}

def draft(intent, step, name, trade, company):
    if intent == "not_customer":
        return None
    if step and step > len(NEXT[intent]):
        return None
    text = FIRST[intent] if step == 0 else NEXT[intent][step - 1]
    first_name = (name.split() or ["there"])[0]
    return text.format(name=first_name, trade=trade, company=company)

def problems(text):
    """Reasons a message may not be sent. Checked on every approval, also after a person edits it."""
    out = []
    if not text.strip(): out.append("The message is empty.")
    if len(text) > 480: out.append("The message is longer than 480 characters.")
    if re.search(r"[$€£]\s*\d|\b\d[\d,.]*\s*(dollars?|usd|euros?|bucks)\b", text, re.I): out.append("It states a price. Prices come from a person, not from this tool.")
    if re.search(r"\bguarantee(d|s)?\b", text, re.I): out.append("It promises a guarantee.")
    if re.search(r"[{}]", text): out.append("It has an empty placeholder.")
    return out
