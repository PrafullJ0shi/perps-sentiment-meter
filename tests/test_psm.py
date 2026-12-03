import json
import math

from psm import check, meter
from psm.lexicon import score_text
from psm.posts import score_posts, spam_flags


def post(**kw):
    base = dict(id="1", user="a", url="https://x.com/a/status/1", followers=1000, likes=0, reposts=0, replies=0,
                text="neutral words only", coin="SOL")
    base.update(kw)
    return base


def test_lexicon_signs():
    assert score_text("SOL looks bullish, breakout and rally")["score"] > 50
    assert score_text("crash, dump and liquidations, bearish")["score"] < -50
    assert score_text("nothing to see here")["score"] == 0


def test_negation_flips():
    assert score_text("this is bullish")["score"] > 0
    assert score_text("this is not bullish")["score"] < 0


def test_question_halves():
    a = score_text("bullish")["score"]
    b = score_text("bullish?")["score"]
    assert 0 < b < a


def test_score_is_explainable():
    r = score_text("bullish but a crash")
    assert {h["word"] for h in r["hits"]} == {"bullish", "crash"}


def test_spam_flags():
    assert spam_flags(post(text="CA: 7K52aYQW9rWGjwZmQ7o2d1P6E7bji6hSMsqaLy5EcxLh"))
    assert spam_flags(post(text="join the whitelist airdrop"))
    assert spam_flags(post(followers=3))
    assert not spam_flags(post())


def test_spam_has_zero_weight():
    r = score_posts([post(text="bullish airdrop"), post(id="2", user="b", text="bearish")])
    assert r["rows"][0]["weight"] == 0
    assert r["mean"] < 0


def test_one_voice_per_author():
    many = [post(id=str(i), text="bullish") for i in range(5)]
    other = [post(id="x", user="b", text="bearish")]
    r = score_posts(many + other)
    # five posts by one author weigh the same in total as one post by another author
    assert abs(r["mean"]) < 1.0


def test_combine_rescales_missing():
    value, eff = meter.combine({"posts": 50, "words": None, "news": None, "funding": None, "price": None, "herd": -50})
    assert math.isclose(sum(eff.values()), 1.0, abs_tol=0.01)
    assert -50 < value < 50


def test_label_thresholds():
    assert meter.label(30) == "bullish" and meter.label(-30) == "bearish" and meter.label(0) == "mixed"


def test_weights_add_to_one():
    assert math.isclose(sum(meter.WEIGHTS.values()), 1.0)


def test_spearman_known():
    assert math.isclose(check.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
    assert math.isclose(check.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)


def test_permutation_p_flat_for_noise():
    import random
    rng = random.Random(1)
    a = [rng.random() for _ in range(80)]
    b = [rng.random() for _ in range(80)]
    assert check.perm_p(a, b, shifts=300) > 0.05


def test_permutation_p_small_for_signal():
    a = [math.sin(i / 5) for i in range(80)]
    b = [x + 0.01 * i % 3 for i, x in enumerate(a)]
    assert check.perm_p(a, b, shifts=300) < 0.05


def test_quickstart_runs_on_shipped_data(tmp_path):
    m = meter.build("data/raw", "2026-12-03T19:00:00Z")
    for c in ("SOL", "HYPE"):
        assert -100 <= m["coins"][c]["meter"] <= 100
        assert m["status"].startswith("untested")


def test_first_check_shipped_data():
    res = check.run("data/raw")
    assert set(res["coins"]) == {"SOL", "HYPE"}
    assert res["coins"]["SOL"]["signals"]["A"]["4h"]["sample"]["n"] == 96
