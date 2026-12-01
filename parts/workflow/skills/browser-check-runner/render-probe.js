() => {
  const LIMIT = 20;
  const out = { contrast: [], overflow: [], tinyText: [], brokenImage: [], skipped: 0 };
  const counts = { contrast: 0, overflow: 0, tinyText: 0, brokenImage: 0 };
  const add = (kind, item) => {
    counts[kind] += 1;
    if (out[kind].length < LIMIT) out[kind].push(item);
  };
  const selector = (el) => {
    if (el.id) return `${el.localName}#${el.id}`;
    const parts = [];
    for (let node = el; node && node.nodeType === 1 && parts.length < 4; node = node.parentElement) {
      let part = node.localName;
      if (node.id) { parts.unshift(`${part}#${node.id}`); break; }
      const same = node.parentElement ? [...node.parentElement.children].filter((c) => c.localName === part) : [];
      if (same.length > 1) part += `:nth-of-type(${same.indexOf(node) + 1})`;
      parts.unshift(part);
    }
    return parts.join(" > ");
  };
  const parse = (value) => {
    const m = value.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const [r, g, b, a = 1] = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
    return { r, g, b, a };
  };
  const over = (top, under) => {
    const a = top.a + under.a * (1 - top.a);
    if (a === 0) return { r: 0, g: 0, b: 0, a: 0 };
    const mix = (t, u) => (t * top.a + u * under.a * (1 - top.a)) / a;
    return { r: mix(top.r, under.r), g: mix(top.g, under.g), b: mix(top.b, under.b), a };
  };
  const luminance = ({ r, g, b }) => {
    const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
  };
  // The colour behind an element: its ancestors' backgrounds, composited. Null
  // when an image or gradient sits behind it, since a ratio would be a guess.
  const backdrop = (el) => {
    let color = { r: 255, g: 255, b: 255, a: 1 };
    const chain = [];
    for (let node = el; node; node = node.parentElement) chain.push(node);
    for (const node of chain.reverse()) {
      const style = getComputedStyle(node);
      if (style.backgroundImage !== "none") return null;
      const bg = parse(style.backgroundColor);
      if (bg && bg.a > 0) color = over(bg, color);
    }
    return color;
  };
  const ratio = (a, b) => {
    const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
    return (hi + 0.05) / (lo + 0.05);
  };
  const visible = (el, style) => {
    if (style.visibility === "hidden" || style.display === "none" || Number(style.opacity) === 0) return false;
    const box = el.getBoundingClientRect();
    return box.width > 0 && box.height > 0;
  };

  const seen = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    const el = node.parentElement;
    if (!el || seen.has(el) || !node.textContent.trim()) continue;
    if (["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE"].includes(el.tagName)) continue;
    seen.add(el);
    const style = getComputedStyle(el);
    if (!visible(el, style)) continue;
    const size = parseFloat(style.fontSize);
    const text = node.textContent.trim().slice(0, 40);
    const where = selector(el);

    if (size < 12) add("tinyText", { selector: where, fontSize: `${size}px`, text });

    const fg = parse(style.color);
    const bg = backdrop(el);
    if (!fg || !bg) { out.skipped += 1; }
    else {
      const painted = over({ ...fg, a: fg.a * Number(style.opacity) }, bg);
      const value = ratio(painted, bg);
      const large = size >= 24 || (size >= 18.66 && Number(style.fontWeight) >= 700);
      const need = large ? 3 : 4.5;
      if (value < need) add("contrast", { selector: where, ratio: Number(value.toFixed(2)), required: need, fontSize: `${size}px`, text });
    }

    if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 1) {
      add("overflow", { selector: where, scrollWidth: el.scrollWidth, clientWidth: el.clientWidth, overflowX: style.overflowX, text });
    }
  }
  for (const img of document.images) {
    if (!img.currentSrc && !img.getAttribute("src")) continue;
    if (img.complete && img.naturalWidth === 0) {
      add("brokenImage", { selector: selector(img), src: (img.currentSrc || img.src).slice(0, 120) });
    }
  }
  return { counts, ...out };
}
