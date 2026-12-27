import html


def textwidth(text, size=12):
    return sum(size if ord(ch) > 0x2E80 else size * 0.58 for ch in text)


def tip(title, pairs, note=""):
    out = '<div class="tt">%s</div>' % html.escape(title)
    for pair in pairs:
        key = '<span class="tk b-%s"></span>' % pair[0] if len(pair) == 3 else ""
        label, value = pair[-2], pair[-1]
        cell = '<span class="tv">%s</span>' % html.escape(value) if value else ""
        out += '<div class="tr">%s<span class="tl">%s</span>%s</div>' % (key, html.escape(label), cell)
    if note:
        out += '<div class="tn">%s</div>' % html.escape(note)
    return out


def hit(x, y, w, h, label, content):
    return '<rect class="hit" tabindex="0" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" aria-label="%s" data-tip="%s"/>' % (
        x, y, w, h, html.escape(label), html.escape(content))


def wrap(svg, width, caption=""):
    cls = "gain wide" if width > 1000 else "gain"
    cap = "<figcaption>%s</figcaption>" % html.escape(caption) if caption else ""
    return '<figure class="%s"><div class="figbox"><div class="figscroll">%s</div><div class="tip"></div></div>%s</figure>\n' % (cls, svg, cap)
