// Gambar satu percobaan sesuai distribusi. x = nilai acak dari backend.
function trialView(key, v, x, ok, range, shade) {
  const color = ok ? "good" : "bad";
  const dots = (arr) => `<div class="dots">${arr.map((s, i) => `<i class="${s ? "on" : ""}" style="animation-delay:${Math.min(i * 25, 400)}ms">${s ? "✓" : "✗"}</i>`).join("")}</div>`;
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const mix = (yes, no) => shuffle([...Array(yes).fill(1), ...Array(no).fill(0)]);
  let story = "", art = "";
  const small = n => n <= 60;
  if (key === "bernoulli") { story = "Satu kali percobaan"; art = dots([x]); }
  else if (key === "binomial" || key === "hypergeometric") {
    story = key === "binomial" ? `${v.n} percobaan, X = banyak sukses` : `Ambil ${v.n} dari ${v.N} objek tanpa pengembalian, X = banyak sukses`;
    if (small(v.n)) art = dots(mix(x, v.n - x));
  } else if (key === "geometric") { story = "Mencoba sampai sukses pertama"; if (small(x)) art = dots([...Array(x - 1).fill(0), 1]); }
  else if (key === "negative_binomial") { story = `Mencoba sampai sukses ke-${v.r}, X = banyak gagal`; if (small(x + v.r)) art = dots([...mix(v.r - 1, x), 1]); }
  else if (key === "poisson") {
    story = "Kejadian dalam satu interval";
    if (small(x)) art = `<div class="line">${Array.from({length:x}, () => `<b class="ev" style="left:${Math.random() * 100}%"></b>`).join("")}</div>`;
  } else {
    const [a, b] = range, pos = z => Math.max(0, Math.min(100, (z - a) / (b - a || 1) * 100));
    const lo = shade[0] === null ? 0 : pos(shade[0]), hi = shade[1] === null ? 100 : pos(shade[1]);
    story = "Nilai acak pada garis bilangan (daerah berwarna = memenuhi)";
    art = `<div class="line"><span style="left:${lo}%;width:${Math.max(hi - lo, .8)}%"></span><b class="pin ${color}" style="left:${pos(x)}%"></b></div><div class="ends"><em>${+a.toPrecision(4)}</em><em>${+b.toPrecision(4)}</em></div>`;
  }
  return `<p>${story}</p>${art}<p class="${color} verdict">X = ${+x.toPrecision(5)} → ${ok ? "memenuhi ✓" : "tidak memenuhi ✗"}</p>`;
}
