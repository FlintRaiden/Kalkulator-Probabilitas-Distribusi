"""Langkah perhitungan dalam LaTeX (dirender KaTeX). @nama = parameter, @x = variabel."""
import math, re

SYM = {"lambda":r"\lambda","mu":r"\mu","sigma":r"\sigma","alpha":r"\alpha","beta":r"\beta","theta":r"\theta","v":r"\nu"}
CUM = r"\sum_{k \le \lfloor @x \rfloor} f(k)"
# key: (PMF/PDF, CDF, E[X], Var)
T = {
"bernoulli":(r"@p^{@x}(1-@p)^{1-@x}", CUM, r"@p", r"@p(1-@p)"),
"binomial":(r"\binom{@n}{@x}@p^{@x}(1-@p)^{@n-@x}", CUM, r"@n\cdot@p", r"@n\cdot@p(1-@p)"),
"geometric":(r"(1-@p)^{@x-1}\cdot@p", r"1-(1-@p)^{\lfloor @x\rfloor}", r"\frac{1}{@p}", r"\frac{1-@p}{@p^{2}}"),
"poisson":(r"\frac{e^{-@lambda}\,@lambda^{@x}}{@x!}", CUM, r"@lambda", r"@lambda"),
"hypergeometric":(r"\frac{\binom{@K}{@x}\binom{@N-@K}{@n-@x}}{\binom{@N}{@n}}", CUM, r"\frac{@n\cdot@K}{@N}", r"@n\frac{@K}{@N}\left(1-\frac{@K}{@N}\right)\frac{@N-@n}{@N-1}"),
"discrete_uniform":(r"\frac{1}{@b-@a+1}", r"\frac{\lfloor @x\rfloor-@a+1}{@b-@a+1}", r"\frac{@a+@b}{2}", r"\frac{(@b-@a+1)^{2}-1}{12}"),
"negative_binomial":(r"\binom{@x+@r-1}{@x}@p^{@r}(1-@p)^{@x}", CUM, r"\frac{@r(1-@p)}{@p}", r"\frac{@r(1-@p)}{@p^{2}}"),
"normal":(r"\frac{1}{@sigma\sqrt{2\pi}}e^{-\frac{(@x-@mu)^{2}}{2\cdot@sigma^{2}}}", r"\Phi\left(\frac{@x-@mu}{@sigma}\right)", r"@mu", r"@sigma^{2}"),
"uniform":(r"\frac{1}{@b-@a}", r"\frac{@x-@a}{@b-@a}", r"\frac{@a+@b}{2}", r"\frac{(@b-@a)^{2}}{12}"),
"exponential":(r"@lambda e^{-@lambda\cdot@x}", r"1-e^{-@lambda\cdot@x}", r"\frac{1}{@lambda}", r"\frac{1}{@lambda^{2}}"),
"gamma":(r"\frac{@x^{@alpha-1}e^{-@x/@theta}}{\Gamma(@alpha)\,@theta^{@alpha}}", r"\frac{\gamma(@alpha,\,@x/@theta)}{\Gamma(@alpha)}", r"@alpha\cdot@theta", r"@alpha\cdot@theta^{2}"),
"beta":(r"\frac{@x^{@alpha-1}(1-@x)^{@beta-1}}{B(@alpha,@beta)}", r"I_{@x}(@alpha,@beta)", r"\frac{@alpha}{@alpha+@beta}", r"\frac{@alpha\cdot@beta}{(@alpha+@beta)^{2}(@alpha+@beta+1)}"),
"chi_square":(r"\frac{@x^{@k/2-1}e^{-@x/2}}{2^{@k/2}\,\Gamma(@k/2)}", r"\frac{\gamma(@k/2,\,@x/2)}{\Gamma(@k/2)}", r"@k", r"2\cdot@k"),
"student_t":(r"\frac{\Gamma\left(\frac{@v+1}{2}\right)}{\sqrt{@v\pi}\,\Gamma\left(\frac{@v}{2}\right)}\left(1+\frac{@x^{2}}{@v}\right)^{-\frac{@v+1}{2}}", r"\int_{-\infty}^{@x} f(t)\,dt", r"0\quad(@v>1)", r"\frac{@v}{@v-2}\quad(@v>2)"),
"weibull":(r"\frac{@k}{@lambda}\left(\frac{@x}{@lambda}\right)^{@k-1}e^{-(@x/@lambda)^{@k}}", r"1-e^{-(@x/@lambda)^{@k}}", r"@lambda\,\Gamma\left(1+\frac{1}{@k}\right)", r"@lambda^{2}\left[\Gamma\left(1+\frac{2}{@k}\right)-\Gamma\left(1+\frac{1}{@k}\right)^{2}\right]"),
}

def n(a):
    if a is None or not math.isfinite(a): return r"\text{tidak terdefinisi}/\infty"
    m, _, e = f"{a:.6g}".partition("e")
    return rf"{m}\times10^{{{int(e)}}}" if e else m

def fill(t, vals=None):
    def sub(m):
        k = m[1]
        if vals and k in vals:
            s = n(vals[k])
            return f"({s})" if vals[k] < 0 or "times" in s else "{" + s + "}"
        return " " + SYM.get(k, k) + " "
    return re.sub(r"@([A-Za-z]+)", sub, t)

def steps(key, disc, v, F, r, op, x, b):
    pmf, cdf, ev, var = T[key]
    two = op.startswith("between")
    o = {"eq":"=","lt":"<","le":r"\le","gt":">","ge":r"\ge","between_open":"<","between":r"\le"}[op]
    expr = rf"P({n(x)} {o} X {o} {n(b)})" if two else rf"P(X {o} {n(x)})"
    lo, hi = r["shade"]; p = r["probability"]
    out = [("Rumus " + ("PMF" if disc else "PDF"), "f(x)=" + fill(pmf)),
           ("Rumus CDF", "F(x)=" + fill(cdf)),
           ("Substitusi parameter", r",\; ".join(f"{SYM.get(k,k)}={n(a)}" for k, a in v.items())),
           ("Fungsi setelah substitusi", "f(x)=" + fill(pmf, v))]
    title = "Perhitungan peluang"
    if disc and lo is not None and hi is not None and lo > hi:
        out.append((title, expr + r"=0\quad\text{(tidak ada nilai X yang memenuhi)}"))
    elif disc and lo == hi:
        k = int(lo)
        out.append((title, f"{expr}=f({k})=" + fill(pmf, {**v, "x": k})))
        out.append(("Hitung", f"{expr}={n(p)}"))
    elif disc and hi is not None and hi - lo < 8:
        ks = range(int(lo), int(hi) + 1)
        out.append((title, expr + "=" + "+".join(f"f({k})" for k in ks)))
        out.append(("Nilai tiap suku", "=" + "+".join(n(float(F.pmf(k))) for k in ks)))
    else:
        low = None if lo is None else lo - 1 if disc else lo
        Fh = 1.0 if hi is None else float(F.cdf(hi))
        Fl = 0.0 if low is None else float(F.cdf(low))
        hs = r"\infty" if hi is None else n(hi)
        ls = r"-\infty" if low is None else n(low)
        out.append((title, f"{expr}=F({hs})-F({ls})"))
        out.append(("Nilai CDF", f"={n(Fh)}-{n(Fl)}"))
    sd = r["std"]
    out += [("Hasil akhir", rf"\boxed{{{expr}={n(p)}}}"),
            ("Nilai harapan", f"E[X]={fill(ev)}={fill(ev, v)}={n(r['mean'])}"),
            ("Varians", rf"\operatorname{{Var}}(X)={fill(var)}={fill(var, v)}={n(r['variance'])}"),
            ("Standar deviasi", r"\sigma=\sqrt{\operatorname{Var}(X)}=" + n(sd))]
    return out
