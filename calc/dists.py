"""Satu entri per distribusi: parameter, rumus, dan objek scipy."""
from scipy import stats as st

def P(name, default, label, lo=None, hi=1e4, integer=False, open_lo=False):
    return dict(name=name, default=default, label=label, min=lo, max=hi, integer=integer, open_min=open_lo)

def pos(n, d, label): return P(n, d, label, 0, 1000, open_lo=True)
prob = lambda: P("p", .5, "Peluang sukses", 0, 1)
D = {}

def add(key, name, kind, desc, params, make, pdf, cdf, mean, var, support, check=None):
    D[key] = dict(key=key, name=name, kind=kind, desc=desc, params=params, make=make, pdf=pdf,
                  cdf=cdf, mean=mean, var=var, support=support, check=check)

add("bernoulli","Bernoulli","discrete","Satu percobaan sukses/gagal.",[prob()],
    lambda v: st.bernoulli(v["p"]),"p^x (1−p)^(1−x)","0 (x<0); 1−p (0≤x<1); 1 (x≥1)","p","p(1−p)","x ∈ {0,1}")
add("binomial","Binomial","discrete","Jumlah sukses dari n percobaan independen.",[P("n",10,"Jumlah percobaan",1,1000,True),prob()],
    lambda v: st.binom(v["n"],v["p"]),"C(n,x) p^x (1−p)^(n−x)","Σ(k=0..⌊x⌋) f(k)","np","np(1−p)","x = 0..n")
add("geometric","Geometric","discrete","Nomor percobaan saat sukses pertama.",[P("p",.3,"Peluang sukses",.001,1)],
    lambda v: st.geom(v["p"]),"(1−p)^(x−1) p","1−(1−p)^⌊x⌋","1/p","(1−p)/p²","x = 1,2,…")
add("poisson","Poisson","discrete","Banyak kejadian dalam satu interval.",[pos("lambda",4,"Rata-rata kejadian λ")],
    lambda v: st.poisson(v["lambda"]),"e^(−λ) λ^x / x!","Σ(k=0..⌊x⌋) f(k)","λ","λ","x = 0,1,…")
add("hypergeometric","Hypergeometric","discrete","Sukses pada pengambilan tanpa pengembalian.",
    [P("N",50,"Ukuran populasi",1,10000,True),P("K",20,"Sukses dalam populasi",0,10000,True),P("n",10,"Ukuran sampel",1,10000,True)],
    lambda v: st.hypergeom(v["N"],v["K"],v["n"]),"C(K,x) C(N−K,n−x) / C(N,n)","Σ(k≤x) f(k)","nK/N","n(K/N)(1−K/N)(N−n)/(N−1)","max(0,n−N+K) ≤ x ≤ min(n,K)",
    lambda v: None if v["K"]<=v["N"] and v["n"]<=v["N"] else "K dan n tidak boleh melebihi N")
add("discrete_uniform","Discrete Uniform","discrete","Setiap bilangan bulat a..b berpeluang sama.",
    [P("a",1,"Batas bawah",-10000,integer=True),P("b",6,"Batas atas",-10000,integer=True)],
    lambda v: st.randint(v["a"],v["b"]+1),"1/(b−a+1)","(⌊x⌋−a+1)/(b−a+1)","(a+b)/2","((b−a+1)²−1)/12","x = a..b",
    lambda v: None if v["a"]<=v["b"] else "a harus ≤ b")
add("negative_binomial","Negative Binomial","discrete","Jumlah gagal sebelum sukses ke-r.",[P("r",3,"Target sukses",1,1000,True),P("p",.5,"Peluang sukses",.001,1)],
    lambda v: st.nbinom(v["r"],v["p"]),"C(x+r−1,x) p^r (1−p)^x","Σ(k=0..⌊x⌋) f(k)","r(1−p)/p","r(1−p)/p²","x = 0,1,…")
add("normal","Normal","continuous","Kurva lonceng simetris.",[P("mu",0,"Mean μ",-1e4),pos("sigma",1,"Std. deviasi σ")],
    lambda v: st.norm(v["mu"],v["sigma"]),"exp(−(x−μ)²/2σ²) / (σ√(2π))","Φ((x−μ)/σ)","μ","σ²","−∞ < x < ∞")
add("uniform","Continuous Uniform","continuous","Kepadatan rata pada [a,b].",[P("a",0,"Batas bawah",-1e4),P("b",10,"Batas atas",-1e4)],
    lambda v: st.uniform(v["a"],v["b"]-v["a"]),"1/(b−a)","(x−a)/(b−a)","(a+b)/2","(b−a)²/12","a ≤ x ≤ b",
    lambda v: None if v["a"]<v["b"] else "a harus < b")
add("exponential","Exponential","continuous","Waktu tunggu antar kejadian.",[pos("lambda",1,"Laju λ")],
    lambda v: st.expon(scale=1/v["lambda"]),"λ e^(−λx)","1−e^(−λx)","1/λ","1/λ²","x ≥ 0")
add("gamma","Gamma","continuous","Waktu tunggu hingga beberapa kejadian.",[pos("alpha",2,"Shape α"),pos("theta",2,"Scale θ")],
    lambda v: st.gamma(v["alpha"],scale=v["theta"]),"x^(α−1) e^(−x/θ) / (Γ(α)θ^α)","γ(α,x/θ)/Γ(α)","αθ","αθ²","x ≥ 0")
add("beta","Beta","continuous","Model untuk proporsi.",[pos("alpha",2,"α"),pos("beta",5,"β")],
    lambda v: st.beta(v["alpha"],v["beta"]),"x^(α−1)(1−x)^(β−1) / B(α,β)","I_x(α,β)","α/(α+β)","αβ/((α+β)²(α+β+1))","0 ≤ x ≤ 1")
add("chi_square","Chi-Square","continuous","Jumlah kuadrat k normal baku.",[pos("k",4,"Derajat bebas k")],
    lambda v: st.chi2(v["k"]),"x^(k/2−1) e^(−x/2) / (2^(k/2) Γ(k/2))","γ(k/2,x/2)/Γ(k/2)","k","2k","x ≥ 0")
add("student_t","Student's t","continuous","Inferensi mean sampel kecil.",[P("v",5,"Derajat bebas ν",.5,1000)],
    lambda v: st.t(v["v"]),"Γ((ν+1)/2) / (√(νπ) Γ(ν/2)) · (1+x²/ν)^(−(ν+1)/2)","∫(−∞..x) f(t) dt","0 (ν>1)","ν/(ν−2) (ν>2); ∞ (1<ν≤2)","−∞ < x < ∞")
add("weibull","Weibull","continuous","Model umur pakai / keandalan.",[P("k",1.5,"Shape k",.1,100),pos("lambda",1,"Scale λ")],
    lambda v: st.weibull_min(v["k"],scale=v["lambda"]),"(k/λ)(x/λ)^(k−1) e^(−(x/λ)^k)","1−e^(−(x/λ)^k)","λΓ(1+1/k)","λ²[Γ(1+2/k)−Γ(1+1/k)²]","x ≥ 0")
