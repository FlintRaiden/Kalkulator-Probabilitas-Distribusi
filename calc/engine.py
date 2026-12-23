import math
import numpy as np
from .dists import D
from . import tex

SYM = {"eq":"=","lt":"<","le":"≤","gt":">","ge":"≥","between_open":"<","between":"≤"}
num = lambda x: float(x) if math.isfinite(x) else None
f = lambda x: f"{x:.6g}"

def build(key, params):
    if key not in D: raise ValueError("Distribusi tidak dikenal")
    d, v = D[key], {}
    for s in d["params"]:
        n = s["name"]; x = params.get(n)
        if x is None or not math.isfinite(x): raise ValueError(f"Parameter {n} wajib diisi")
        lo, hi = s["min"], s["max"]
        if (lo is not None and (x < lo or (s["open_min"] and x == lo))) or x > hi:
            raise ValueError(f"Parameter {n} di luar rentang yang diizinkan")
        if s["integer"]:
            if x != int(x): raise ValueError(f"Parameter {n} harus bilangan bulat")
            x = int(x)
        v[n] = x
    if d["check"] and (err := d["check"](v)): raise ValueError(err)
    return d, v, d["make"](v)

def interval(F, lo, hi):
    """P(lo<X≤hi); pakai survival function di ekor kanan agar presisi."""
    if F.cdf(lo) > .5: return float(F.sf(lo) - F.sf(hi))
    return float(F.cdf(hi) - F.cdf(lo))

def compute(key, params, op, x, b=None):
    d, v, F = build(key, params)
    disc, two = d["kind"] == "discrete", op.startswith("between")
    if op not in SYM or (op == "eq" and not disc): raise ValueError("Operasi tidak berlaku")
    if two and (b is None or b < x): raise ValueError("Isi batas b ≥ a")
    expr = f"P({f(x)} {SYM[op]} X {SYM[op]} {f(b)})" if two else f"P(X {SYM[op]} {f(x)})"
    steps = [f"Rumus {'PMF' if disc else 'PDF'}: f(x) = {d['pdf']}", f"CDF: F(x) = {d['cdf']}",
             "Substitusi parameter: " + ", ".join(f"{k} = {a}" for k, a in v.items())]
    if disc:
        # ubah semua operasi menjadi rentang bilangan bulat [lo, hi]
        lo, hi = -math.inf, math.inf
        if op == "eq": lo = hi = x if x == int(x) else math.nan
        if op == "lt": hi = math.ceil(x) - 1
        if op == "le": hi = math.floor(x)
        if op == "gt": lo = math.floor(x) + 1
        if op == "ge": lo = math.ceil(x)
        if op == "between": lo, hi = math.ceil(x), math.floor(b)
        if op == "between_open": lo, hi = math.floor(x) + 1, math.ceil(b) - 1
        smin, smax = F.support()
        lo, hi = max(lo, smin), min(hi, smax)
        if not lo <= hi:
            p = 0.0; steps.append(f"{expr}: tidak ada nilai X yang memenuhi, sehingga 0")
        elif op == "eq":
            p = float(F.pmf(lo)); steps.append(f"{expr} = f({int(lo)}) = {f(p)}")
        else:
            p = interval(F, lo - 1, hi)
            if hi - lo < 8:
                ks = range(int(lo), int(hi) + 1)
                steps.append(f"{expr} = " + " + ".join(f"f({k})" for k in ks))
                steps.append("= " + " + ".join(f(F.pmf(k)) for k in ks))
            else:
                top = "1" if math.isinf(hi) else f"F({int(hi)})"
                steps.append(f"{expr} = {top} − F({int(lo)-1}) = {f(1 if math.isinf(hi) else F.cdf(hi))} − {f(F.cdf(lo-1))}")
        shade = [num(lo), num(hi)]
    else:
        lo = -math.inf if op in ("lt", "le") else x
        hi = b if two else x if op in ("lt", "le") else math.inf
        p = interval(F, lo, hi)
        Fh, Fl = F.cdf(hi), F.cdf(lo)
        steps.append(f"{expr} = F({f(hi) if math.isfinite(hi) else '∞'}) − F({f(lo) if math.isfinite(lo) else '−∞'}) = {f(Fh)} − {f(Fl)}")
        shade = [num(lo), num(hi)]
    p = min(max(p, 0.0), 1.0)
    mean, var = (float(a) for a in F.stats("mv"))
    sd = math.sqrt(var) if var >= 0 else math.nan
    steps += [f"Hasil: {expr} = {f(p)}", f"E[X] = {d['mean']} = {f(mean) if math.isfinite(mean) else 'tidak terdefinisi/∞'}",
              f"Var(X) = {d['var']} = {f(var) if math.isfinite(var) else 'tidak terdefinisi/∞'}", f"σ = √Var = {f(sd) if math.isfinite(sd) else 'tidak terdefinisi/∞'}"]
    r = dict(distribution=d["name"], params=v, expression=expr, probability=p, mean=num(mean), variance=num(var), std=num(sd),
                steps=steps, shade=shade, interpretation=f"Peluang kejadian {expr} sekitar {p*100:.4f}%, atau kira-kira {p*1000:.1f} dari 1000 percobaan serupa.",
                chart=chart(d, F))
    r["tex"] = tex.steps(key, disc, v, F, r, op, x, b)
    return r

def chart(d, F):
    if d["kind"] == "discrete":
        a, z = int(F.ppf(.0005)), int(F.ppf(.9995))
        xs = np.arange(a, z + 1, max(1, (z - a) // 500 + 1)); y = F.pmf(xs)
    else:
        xs = np.linspace(F.ppf(.005), F.ppf(.995), 300); y = F.pdf(xs)
    return dict(x=xs.tolist(), y=[num(i) for i in y], cdf=F.cdf(xs).tolist())

def simulate(key, params, n):
    d, _, F = build(key, params)
    return F.rvs(size=n).tolist()
