import json, shutil, subprocess
from pathlib import Path
import pytest
from app import engine
from training.messages import HARD, TEST, rows
ROOT = Path(__file__).resolve().parents[1]
MODEL = engine.load_model()

def test_reads_the_test_messages():
    data = rows(TEST)
    assert sum(engine.classify(t, MODEL)["guess"] == MODEL["intents"][c] for t, c in data) >= 38

def test_danger_words_always_mean_emergency():
    r = engine.classify("quick question about the price, also I smell gas", MODEL)
    assert r["intent"] == "emergency" and r["danger"] == "smell gas"

def test_unknown_words_ask_a_person():
    r = engine.classify("xyzzy qwrty", MODEL)
    assert r["words"] == [] and r["check"] and r["intent"] == "unclear"

def test_the_word_emergency_is_enough():
    assert engine.classify("emergency. fff", MODEL)["intent"] == "emergency"

@pytest.mark.parametrize("text", ["It costs $200", "about 1,200 dollars", "We guarantee it", "Hi {name}", "", "x" * 481])
def test_blocked(text): assert engine.problems(text)

def test_every_template_passes_its_own_check():
    for intent in engine.FIRST:
        for step in range(len(engine.NEXT[intent]) + 1):
            assert engine.problems(engine.draft(intent, step, "Ana Lee", "heating and cooling", "Northside Home Services")) == []
        assert len(engine.NEXT[intent]) == len(engine.DELAYS[intent])

@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_browser_and_python_agree():
    texts = [t for t, _ in rows(TEST) + rows(HARD)] + ["", "I smell gas", "caf\u00e9 pipe can\u2019t stop"]
    js = "const E=require('./web/engine.js'),m=require('./web/model.json');console.log(JSON.stringify(JSON.parse(process.argv[1]).map(t=>E.classify(t,m))))"
    out = json.loads(subprocess.run(["node", "-e", js, json.dumps(texts)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for t, a in zip(texts, out):
        b = engine.classify(t, MODEL)
        assert (a["intent"], a["guess"], a["trade"], a["words"], a["danger"], a["check"]) == (b["intent"], b["guess"], b["trade"], b["words"], b["danger"], b["check"]), t
        assert a["probs"] == pytest.approx(b["probs"], abs=2e-4)
