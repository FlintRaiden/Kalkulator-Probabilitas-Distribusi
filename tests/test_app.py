import numpy as np, pytest
from scipy.integrate import quad
from fastapi.testclient import TestClient
from api.index import app
from calc.dists import D
from calc import engine

c = TestClient(app)
defaults = lambda d: {p["name"]: p["default"] for p in d["params"]}

@pytest.mark.parametrize("key", D)
def test_distribution(key):
    d, v, F = engine.build(key, defaults(D[key]))
    if d["kind"] == "discrete":
        k = np.arange(F.ppf(1e-12), F.ppf(1 - 1e-12) + 1)
        assert F.pmf(k).sum() == pytest.approx(1, abs=1e-8)
        assert (k * F.pmf(k)).sum() == pytest.approx(F.mean(), abs=1e-6)
    else:
        assert quad(F.pdf, F.ppf(1e-9), F.ppf(1 - 1e-9))[0] == pytest.approx(1, abs=1e-6)
    s = F.rvs(size=100000, random_state=1)
    assert s.mean() == pytest.approx(F.mean(), abs=5 * F.std() / 300)
    for op in ("lt", "le", "gt", "ge", "between", "between_open"):
        assert 0 <= engine.compute(key, v, op, 1, 3)["probability"] <= 1
    le, gt = (engine.compute(key, v, o, 1)["probability"] for o in ("le", "gt"))
    assert le + gt == pytest.approx(1)

@pytest.mark.parametrize("key,params,op,x,b,want", [
    ("binomial", {"n": 10, "p": .5}, "eq", 5, None, 252 / 1024),
    ("normal", {"mu": 0, "sigma": 1}, "between", -1.96, 1.96, .9500042097),
    ("poisson", {"lambda": 2}, "le", 1, None, 3 * np.exp(-2)),
    ("exponential", {"lambda": 2}, "gt", 1, None, np.exp(-2)),
    ("geometric", {"p": .3}, "eq", 3, None, .147),
    ("discrete_uniform", {"a": 1, "b": 6}, "between_open", 2, 5, 1 / 3)])
def test_reference(key, params, op, x, b, want):
    assert engine.compute(key, params, op, x, b)["probability"] == pytest.approx(want, rel=1e-8)

def test_api(monkeypatch):
    monkeypatch.delenv("AI_API_KEY", raising=False)
    q = {"dist": "binomial", "params": {"n": 10, "p": .5}, "op": "eq", "x": 5}
    assert len(c.get("/api/distributions").json()) == 15
    assert c.post("/api/calculate", json=q).status_code == 200
    assert c.post("/api/calculate", json={**q, "params": {"n": 10, "p": 2}}).status_code == 422
    assert c.post("/api/calculate", json={**q, "dist": "normal", "params": {"mu": 0, "sigma": 1}}).status_code == 422
    assert len(c.post("/api/simulate", json={**q, "n": 50}).json()["samples"]) == 50
    text = c.post("/api/ai", json=q).json()["text"]
    assert "### Rangkuman" in text and "### Contoh Soal" in text and "Penyelesaian" not in text
    assert c.get("/").status_code == 200

def test_ai_rate_limit_is_reported(monkeypatch):
    import urllib.error, urllib.request, time
    from ai import llm
    def limited(*a, **k): raise urllib.error.HTTPError("u", 429, "limit", {}, None)
    monkeypatch.setenv("AI_API_KEY", "x"); monkeypatch.setenv("AI_MODEL", "y")
    monkeypatch.setattr(urllib.request, "urlopen", limited); monkeypatch.setattr(time, "sleep", lambda s: None)
    text, error = llm.ask("halo")
    assert text is None and "429" in error
