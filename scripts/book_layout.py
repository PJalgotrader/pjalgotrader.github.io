"""Give a 3D book page the slim control dock ("layout A").

    python scripts/book_layout.py <book.html> [<out.html>]

Without <out.html> the file is rewritten in place. Running it twice is safe: a page that
already has the dock is left alone.

What it does to the bottom panel (div#hud):
  * one thin row: page arrows | the spread's own controls | Play, Step, Reset, New sample | More
  * Step, Reset and New sample become icon buttons (their words stay as tooltips, and show on wide screens)
  * "More" opens a small card above the dock with the camera view, the reading light,
    the hint for the spread, any "see also" links, the walkthrough and the newsletter line
  * on phones the dock is two short rows, so the 3D scene keeps most of the screen and opens on the figure

Every id, data-* attribute and data-spreads group of the original panel is kept, so the
book's own script needs no change apart from the page label (phones hide "pp. 141-142").
"""
import re
import sys

MARK = '<!-- book-layout: A -->'


def svg(p):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'


ICON = {
    'prev': svg('<path d="M15 5l-7 7 7 7"/>'),
    'next': svg('<path d="M9 5l7 7-7 7"/>'),
    'step': svg('<path d="M6 5l9 7-9 7z"/><path d="M18 5v14"/>'),
    'reset': svg('<path d="M4 12a8 8 0 1 0 2.5-5.8"/><path d="M4 4v5h5"/>'),
    'resample': svg('<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M9 9h.01M15 15h.01M15 9h.01M9 15h.01" stroke-width="3"/>'),
    'more': svg('<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3.2"/>'),
    'light': svg('<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9V16h7v-2.1A6 6 0 0 0 12 3z"/>'),
}

CSS = '''
  /* ---- book layout A: slim dock + More card ---- */
  .hud.dock-hud { padding-block: 8px calc(8px + env(safe-area-inset-bottom, 0px)); }
  .dock { max-width: 1240px; margin: 0 auto; display: flex; flex-wrap: wrap; align-items: center; gap: 8px 18px; }
  .dock .pager { gap: 6px; padding-right: 18px; border-right: 1px solid var(--panel-edge); }
  .dock .pagelabel { min-width: 0; padding: 0 4px; }
  .dock .pagelabel .pp { color: var(--muted); }
  .dock .ctl { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; min-width: 0; }
  .dock .ctl .group { flex-wrap: wrap; row-gap: 8px; }
  .dock .ctl .pair { display: inline-flex; flex-wrap: wrap; align-items: center; gap: 8px 9px; }
  .dock #moreBtn[aria-expanded="true"] { background: var(--lamp); color: var(--lamp-ink); border-color: var(--lamp); }
  .dock .acts { display: flex; align-items: center; gap: 6px; margin-left: auto; }
  .dock .acts .buttons { gap: 6px; }
  @media (min-width: 701px) {
    .dock { flex-wrap: nowrap; }
    .dock .pager, .dock .acts { flex: none; }
    .dock .ctl { flex: 1 1 auto; }
  }
  @media (min-width: 701px) and (max-width: 1180px) {
    .dock .acts .ib:has(svg) { width: 38px; padding: 0; }
    .dock .acts .ib:has(svg) .t { display: none; }
  }
  .dock .ic, .dock .ib, .sheet .ib { display: inline-flex; align-items: center; justify-content: center; gap: 7px; }
  .dock .ic { width: 38px; height: 38px; padding: 0; }
  .dock .ib, .sheet .ib { min-height: 38px; padding: 6px 11px; }
  .dock svg, .sheet .ib svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; flex: none; }
  .dock button.primary { min-width: 78px; min-height: 38px; }
  .sheet { position: absolute; right: max(16px, env(safe-area-inset-right, 0px)); bottom: calc(100% + 10px); width: min(430px, calc(100vw - 24px));
    max-height: calc(100vh - var(--hud-h, 120px) - 40px); overflow-y: auto; box-sizing: border-box; display: grid; gap: 14px; padding: 16px;
    background: #1c140f; border: 1px solid var(--panel-edge); border-radius: 10px; box-shadow: 0 14px 40px rgba(0,0,0,.55); }
  .sheet .row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
  .sheet .row .label { margin-right: 2px; }
  .sheet .hint { margin: 0; font-size: 13.5px; line-height: 1.5; color: var(--text); }
  .sheet .tools { display: grid; gap: 6px; }
  .sheet .tools a { white-space: normal; }
  .sheet .book-links { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 8px; }
  .sheet .walkthrough { justify-content: center; white-space: nowrap; }
  .sheet .site { font: 500 12.5px/1.45 var(--font-ui); letter-spacing: 0; }
  @media (max-width: 700px) {
    .dock { gap: 8px 6px; }
    .dock .pager { flex-basis: auto; border-right: 0; padding-right: 0; justify-content: flex-start; gap: 4px; }
    .dock .pagelabel { font-size: 12px; padding: 0 2px; }
    .dock .pagelabel .pp, .dock .acts .ib .t { display: none; }
    .dock .ctl { order: 3; flex-basis: 100%; justify-content: center; gap: 8px 12px; }
    .dock .ctl .label { font-size: 10.5px; }
    .dock .ctl .group, .dock .ctl .pair { justify-content: center; gap: 6px 8px; }
    .dock .ctl .seg { flex-wrap: wrap; justify-content: center; row-gap: 4px; }
    .dock .ctl button, .dock .ctl select { font-size: 13px; padding: 6px 9px; }
    .dock .ctl input[type="range"] { width: 120px; }
    .dock .acts, .dock .acts .buttons { gap: 4px; }
    .dock .ic, .dock .acts .ib:has(svg) { width: 34px; height: 34px; min-height: 34px; padding: 0; }
    .dock .acts .ib:not(:has(svg)) { min-height: 34px; padding: 5px 9px; font-size: 13px; }
    .dock .acts button.primary { min-width: 62px; min-height: 34px; padding: 5px 10px; }
    .sheet { left: 12px; right: 12px; width: auto; }
  }
'''

JS = '''<script>
(() => {
  const more = document.getElementById('moreBtn'), sheet = document.getElementById('sheet');
  const set = o => { sheet.hidden = !o; more.setAttribute('aria-expanded', String(o)); more.setAttribute('aria-pressed', String(o)); };
  more.addEventListener('click', e => { e.stopPropagation(); set(sheet.hidden); });
  document.addEventListener('click', e => { if (!sheet.hidden && !sheet.contains(e.target)) set(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });
})();
</script>
'''

VOID = {'input', 'br', 'img', 'meta', 'hr', 'link', 'source', 'wbr', 'col', 'area', 'embed', 'param', 'track'}
TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)\b([^>]*)>|<!--.*?-->', re.S)


def children(html):
    """Top-level elements of an HTML fragment, as source strings."""
    out, depth, start = [], 0, None
    for m in TAG.finditer(html):
        if m.group(0).startswith('<!--'):
            continue
        closing, name, rest = m.group(1), m.group(2).lower(), m.group(3)
        selfclose = name in VOID or rest.rstrip().endswith('/')
        if closing:
            depth -= 1
            if depth == 0:
                out.append(html[start:m.end()])
        else:
            if depth == 0:
                start = m.start()
            if selfclose:
                if depth == 0:
                    out.append(html[start:m.end()])
            else:
                depth += 1
    return out


def inner(el):
    return el[el.index('>') + 1: el.rindex('</')]


def opening(el):
    return el[: el.index('>') + 1]


def add_class(open_tag, cls):
    if 'class="' in open_tag:
        return open_tag.replace('class="', f'class="{cls} ', 1)
    return open_tag.replace('>', f' class="{cls}">', 1) if not open_tag.endswith('/>') else open_tag


def button_text(b):
    return re.sub(r'<[^>]+>', '', inner(b)).strip()


def icon_button(b, key):
    op = add_class(opening(b), 'ib')
    text = button_text(b)
    if 'title="' not in op:
        op = op[:-1] + f' title="{text}">'
    if 'aria-label="' not in op:
        op = op[:-1] + f' aria-label="{text}">'
    return f'{op}{ICON[key]}<span class="t">{text}</span></button>'


def pair_labels(el):
    """In a group with two or more labels, keep each label together with the controls after it."""
    op = opening(el)
    if 'class="group"' not in op:
        return el
    kids = children(inner(el))
    is_label = lambda k: re.match(r'<(span|label)[^>]*class="label"', k) is not None
    if sum(map(is_label, kids)) < 2 or not is_label(kids[0]):
        return el
    pairs, cur = [], []
    for k in kids:
        if is_label(k) and cur:
            pairs.append(cur); cur = []
        cur.append(k)
    pairs.append(cur)
    return op + ''.join(f'<span class="pair">{"".join(p)}</span>' for p in pairs) + '</div>'


def convert(s, extra=None):
    if MARK in s:
        return s, False
    a = s.index('<div class="hud" id="hud">')
    b = s.index('<p id="live"')
    hud = s[a:b].rstrip()
    hud_inner = children(inner(hud))
    assert len(hud_inner) == 1 and 'hud-inner' in opening(hud_inner[0]), 'unexpected panel shape'
    parts = children(inner(hud_inner[0]))

    pager = acts = light = views = hint = links = None
    ctl, tools = [], []
    for el in parts:
        op = opening(el)
        if op.startswith('<nav') and 'pager' in op:
            pager = el
        elif 'id="play"' in el and 'class="buttons"' in op:
            acts = el
        elif 'class="spacer"' in op or 'class="rowbreak"' in op:
            continue
        elif 'id="light"' in op:
            light = el
        elif 'aria-label="Camera view"' in op:
            views = el
        elif 'id="hint"' in op:
            hint = el
        elif 'class="tools"' in op:
            tools.append(el)
        elif 'class="book-links"' in op:
            links = el
        else:
            ctl.append(el)
    assert all(x is not None for x in (pager, acts, light, views, hint, links)), 'panel part missing'

    # pager: arrow icons, same ids
    pg = []
    for el in children(inner(pager)):
        op = opening(el)
        if 'id="prev"' in op or 'id="next"' in op:
            key = 'prev' if 'id="prev"' in op else 'next'
            op = add_class(op, 'ic')
            if 'title="' not in op:
                op = op[:-1] + f' title="{"Previous pages" if key == "prev" else "Next pages"}">'
            pg.append(f'{op}{ICON[key]}</button>')
        else:
            pg.append(el)
    pager = opening(pager) + ''.join(pg) + '</nav>'

    # actions: Play stays a word, Step / Reset / New sample become icons, any other button keeps its words
    btns = []
    for el in children(inner(acts)):
        op = opening(el)
        m = re.search(r'id="(\w+)"', op)
        bid = m.group(1) if m else ''
        if bid == 'play':
            btns.append(el)
        elif bid in ('step', 'reset', 'resample'):
            btns.append(icon_button(el, bid))
        else:
            btns.append(add_class(op, 'ib') + inner(el) + '</button>')
    acts = opening(acts) + ''.join(btns) + '</div>'
    more = (f'<button id="moreBtn" class="ib" aria-expanded="false" aria-pressed="false" aria-controls="sheet" '
            f'title="View, light, notes and links">{ICON["more"]}<span class="t">More</span></button>')

    # light: bulb icon plus its word
    light = add_class(opening(light), 'ib') + ICON['light'] + '<span class="t">Light</span></button>'

    # links: shorter words, newsletter line under the buttons
    site = re.search(r'<a class="site".*?</a>', links, re.S)
    site_html = ''
    if site:
        site_html = re.sub(r'>.*</a>$', '>More tools every week: get the newsletter &rarr;</a>', site.group(0), flags=re.S)
        links = links.replace(site.group(0), '')
    links = links.replace('<span>Watch the walkthrough on YouTube</span>', '<span>Watch the walkthrough</span>')
    for old, new in (extra or {}).get('links', {}).items():
        links = links.replace(old, new)
    links = re.sub(r'\n\s*\n', '\n', links)

    ctl = [pair_labels(el) for el in ctl]
    ctl_html = '\n      '.join(ctl)
    for old, new in (extra or {}).get('controls', {}).items():
        assert old in ctl_html, f'control text not found: {old}'
        ctl_html = ctl_html.replace(old, new)

    new_hud = f'''{MARK}
<div class="hud dock-hud" id="hud">
  <div class="dock">
    {pager}
    <div class="ctl">
      {ctl_html}
    </div>
    <div class="acts">{acts}{more}</div>
  </div>
  <div class="sheet" id="sheet" hidden>
    <div class="row"><span class="label">View</span>{views}{light}</div>
    {hint}
    {"".join(tools)}
    {links}
    {site_html}
  </div>
</div>

'''
    s = s[:a] + new_hud + s[b:]

    # page label: wrap "pp. N-M · " so phones can hide it
    pat = re.compile(r"\$\('pageLabel'\)\.textContent = `(pp\. [^`]*? · )(\$\{spread \+ 1\} of \$\{SPREADS\.length\})`;")
    s, n = pat.subn(lambda m: f"$('pageLabel').innerHTML = `<span class=\"pp\">{m.group(1)}</span>{m.group(2)}`;", s)
    assert n == 1, 'page label line not found'

    s = s.replace('</style>', CSS + '</style>', 1)
    s = s.replace('<script type="importmap">', JS + '<script type="importmap">', 1)
    assert s.count('<script type="importmap">') == 1
    return s, True


# per-book wording tweaks (labels too long for a phone)
EXTRA = {
    'maximum-likelihood-book.html': {
        'controls': {'>One: center 4<': '>&mu; = 4<', '>Two: center 10<': '>&mu; = 10<'},
        'links': {'<span>Try it: Maximum Likelihood, by Hand</span>': '<span>Try it by hand</span>'},
    },
}

if __name__ == '__main__':
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else src
    text = open(src, encoding='utf-8', newline='').read()
    name = src.replace('\\', '/').rsplit('/', 1)[-1]
    out, changed = convert(text, EXTRA.get(name))
    if '\u2014' in out and '\u2014' not in text:
        sys.exit('em dash introduced')
    open(dst, 'w', encoding='utf-8', newline='').write(out)
    print(('converted' if changed else 'already has the dock'), '->', dst)
