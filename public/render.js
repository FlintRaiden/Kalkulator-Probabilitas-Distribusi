// Ubah teks AI (Markdown + LaTeX) menjadi HTML rapi dan aman.
function renderAI(text) {
  const math = [];
  const keep = (tex, block) => `@@M${math.push({tex, block}) - 1}@@`;
  const src = text
    .replace(/\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]/g, (_, a, b) => keep(a ?? b, true))
    .replace(/\\\(([\s\S]+?)\\\)|\$(?!\s)([^$\n]+?)\$/g, (_, a, b) => keep(a ?? b, false));
  const html = DOMPurify.sanitize(marked.parse(src), {FORBID_TAGS:["img", "style", "form"]});
  return html.replace(/@@M(\d+)@@/g, (m, i) => math[i] ? katex.renderToString(math[i].tex, {displayMode:math[i].block, throwOnError:false}) : m);
}
