const $ = id => document.getElementById(id);
let list, result, req, samples = [], shown = 0, timer;
const OPS = {eq:"P(X = x)",lt:"P(X < x)",le:"P(X ≤ x)",gt:"P(X > x)",ge:"P(X ≥ x)",between_open:"P(a < X < b)",between:"P(a ≤ X ≤ b)"};
const cur = () => list.find(d => d.key === $("dist").value);
const params = () => Object.fromEntries(cur().params.map(p => [p.name, +$("p_" + p.name).value]));
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const layout = title => ({title, height:300, margin:{t:40,r:10,l:40,b:30}, paper_bgcolor:"transparent", plot_bgcolor:"transparent", font:{color:css("--fg")}});
const plot = (id, data, title) => Plotly.react(id, data, layout(title), {responsive:true, displayModeBar:false});

async function api(path, body) {
  const r = await fetch("/api/" + path, body && {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)});
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Error(typeof j.detail === "string" ? j.detail : "Input tidak valid / server error");
  return j;
}
function stop() { clearInterval(timer); timer = null; }
function reset() { stop(); samples = []; shown = 0; Plotly.purge("sim"); $("trial").textContent = $("tally").textContent = ""; $("stat").textContent = ""; }
function invalidate() { reset(); result = null; $("view").hidden = $("ai").hidden = true; $("empty").hidden = false; $("ai-out").textContent = $("prob").textContent = $("steps").textContent = ""; Plotly.purge("pdf"); Plotly.purge("cdf"); }

function pickKind() {
  $("dist").replaceChildren(...list.filter(d => d.kind === $("kind").value).map(d => new Option(d.name, d.key)));
  pickDist();
}
function pickDist() {
  const d = cur();
  $("params").innerHTML = d.params.map(p => `<label>${p.label} (${p.name})</label><input id="p_${p.name}" type="number" step="any" value="${p.default}">`).join("");
  $("op").replaceChildren(...Object.entries(OPS).filter(([k]) => d.kind === "discrete" || k !== "eq").map(([k,v]) => new Option(v,k)));
  $("info").innerHTML = `<h3>${d.name}</h3><p>${d.desc}</p><p>Rentang: ${d.support.replace(/</g,"&lt;")}</p>`;
  if (d.kind === "continuous") $("info").innerHTML += "<small>Pada distribusi kontinu P(X = x) = 0; PDF adalah kepadatan, bukan peluang.</small>";
  invalidate(); toggleB();
}
const toggleB = () => $("bw").hidden = !$("op").value.startsWith("between");

async function calc() {
  $("err").textContent = "";
  invalidate();
  try {
    req = {dist:$("dist").value, params:params(), op:$("op").value, x:+$("x").value, b:$("op").value.startsWith("between") ? +$("b").value : null};
    result = await api("calculate", req);
    $("view").hidden = $("ai").hidden = false; $("empty").hidden = true; draw(); restoreAI(); $("question").textContent = `Soal: berapa ${result.expression} pada distribusi ${result.distribution}? Klik Start.`; $("view").scrollIntoView({behavior:"smooth"});
  } catch (e) { $("err").textContent = e.message; }
}
function stepNodes(tex) {
  return tex.map(([title, t], i) => {
    const el = document.createElement("div"), h = document.createElement("b"), m = document.createElement("div");
    el.className = "step"; h.textContent = `${i+1}. ${title}`;
    katex.render(t, m, {displayMode:true, throwOnError:false});
    el.append(h, m); return el;
  });
}
function draw() {
  if (!result) return;
  const {chart:c, shade:[lo,hi]} = result, disc = cur().kind === "discrete", a = css("--accent");
  $("prob").textContent = `${result.expression} = ${+result.probability.toPrecision(6)}`;
  $("steps").replaceChildren(...stepNodes(result.tex), Object.assign(document.createElement("p"), {textContent:result.interpretation}));
  const inside = x => (lo === null || x >= lo) && (hi === null || x <= hi);
  plot("pdf", disc ? [{type:"bar", x:c.x, y:c.y, marker:{color:c.x.map(x => inside(x) ? a : "#999")}}]
    : [{x:c.x, y:c.y, line:{color:a}, showlegend:false}, {x:c.x.filter(inside), y:c.y.filter((_,i) => inside(c.x[i])), fill:"tozeroy", line:{color:a}, showlegend:false}], disc ? "PMF" : "PDF");
  plot("cdf", [{x:c.x, y:c.cdf, line:{shape:disc ? "hv" : "linear", color:a}}], "CDF");
}
function frame() {
  // 15 percobaan pertama satu per satu agar terlihat, sisanya dipercepat
  const step = shown < 15 ? 1 : Math.ceil(samples.length / 60);
  shown = Math.min(samples.length, shown + step);
  const s = samples.slice(0, shown), c = result.chart, disc = cur().kind === "discrete";
  const {op, x, b} = req;
  const test = {eq:z => z === x, lt:z => z < x, le:z => z <= x, gt:z => z > x, ge:z => z >= x, between_open:z => z > x && z < b, between:z => z >= x && z <= b}[op];
  const last = s[shown - 1], hits = s.filter(test).length, emp = hits / shown;
  $("trial").innerHTML = `<h4>Percobaan ke-${shown}</h4>` + trialView(req.dist, result.params, last, test(last), [c.x[0], c.x.at(-1)], result.shade);
  katex.render(`${result.expression.replace("≤","\\le ").replace("≤","\\le ").replace("≥","\\ge ")} \\approx \\frac{\\text{memenuhi}}{\\text{total}} = \\frac{${hits}}{${shown}} = ${emp.toFixed(4)}`, $("tally"), {displayMode:true, throwOnError:false});
  const bar = disc ? {type:"bar", name:"Empiris", x:c.x, y:c.x.map(v => { const w = c.x[1] - c.x[0] || 1; return s.filter(z => z >= v && z < v + w).length / shown / w; })}
    : {type:"histogram", name:"Empiris", x:s.filter(z => z >= c.x[0] && z <= c.x.at(-1))};
  // diskalakan ke seluruh sampel, termasuk yang di luar jendela grafik
  if (!disc) Object.assign(bar, {y:bar.x.map(() => 1 / shown), histfunc:"sum", histnorm:"density"});
  plot("sim", [bar, {name:"Teoritis", x:c.x, y:c.y, mode:disc ? "markers" : "lines"}], "Empiris vs teoritis");
  const m = s.reduce((t,z) => t + z, 0) / shown, v = shown > 1 ? s.reduce((t,z) => t + (z-m)**2, 0) / (shown - 1) : 0;
  $("stat").textContent = `Peluang empiris ${emp.toFixed(4)} vs teoritis ${result.probability.toFixed(4)} (selisih ${Math.abs(emp - result.probability).toFixed(4)}). Mean ${m.toFixed(3)} (teori ${result.mean?.toFixed(3) ?? "-"}), varians ${v.toFixed(3)} (teori ${result.variance?.toFixed(3) ?? "-"}).`;
  if (shown >= samples.length) stop();
}
$("start").onclick = async () => {
  if (timer) return;
  if (!result) await calc();
  if (!result) return;
  try {
    if (!samples.length || shown >= samples.length) { reset(); samples = (await api("simulate", {dist:req.dist, params:req.params, n:+$("n").value})).samples; }
    stop(); timer = setInterval(frame, 450);
  } catch (e) { $("stat").textContent = e.message; }
};
$("pause").onclick = stop; $("reset").onclick = reset;
const aiKey = q => "ai2:" + JSON.stringify(q);
const memory = {};  // cadangan bila localStorage tidak tersedia
function save(key, r) { memory[key] = r; try { localStorage.setItem(key, JSON.stringify(r)); } catch {} }
function saved(key) { try { return memory[key] || JSON.parse(localStorage.getItem(key)); } catch { return null; } }
function showAI(r) {
  $("ai-out").innerHTML = renderAI(r.text);
  if (r.error) $("ai-out").prepend(Object.assign(document.createElement("p"), {className:"warn", textContent:"⚠ " + r.error}));
}
function restoreAI() { const r = saved(aiKey(req)); if (r) showAI(r); }
$("gen").onclick = async () => {
  const mine = req, out = $("ai-out");
  $("gen").disabled = true; out.textContent = "Memproses…";
  try {
    const r = await api("ai", mine);
    if (!r.error) save(aiKey(mine), r);
    if (mine === req) showAI(r);
  } catch (e) { if (mine === req) out.textContent = e.message; }
  finally { $("gen").disabled = false; }
};
$("theme").onclick = () => { const e = document.documentElement; e.dataset.theme = e.dataset.theme === "dark" ? "" : "dark"; draw(); };
$("kind").onchange = pickKind; $("dist").onchange = pickDist; $("calc").onclick = calc;
$("op").onchange = () => { toggleB(); invalidate(); };
["params","x","b"].forEach(id => $(id).addEventListener("input", invalidate));
api("distributions").then(d => { list = d; pickKind(); }).catch(e => $("err").textContent = e.message);
