"""Landscape (1920x1080) layouts for the monthly long-form video. Used when a spec has "format": "landscape".

Scene types (each has "type" and "dur"; add "chapter": "Name" to start a YouTube chapter at that scene):
  title     {"kicker", "line1", "line2", "sub"}         opening card
  chapter   {"number", "title", "sub"}                  section divider, e.g. number "01"
  point     {"kicker", "title", "body", "note"}         one story or idea
  compare   {"kicker", "title", "a_label", "a_text", "b_label", "b_text", "strike_a"}   side by side
  steps     {"kicker", "title", "items": [..], "note"}  up to 5 short items
  stat      {"kicker", "number", "label", "source"}     one big number
  headlines {"kicker", "title", "items": [{"date", "text"}, ..]}   up to 5 one-line stories
  cta       {"headline", "big", "sub", "pill", "small"}
  end       {"kicker", "title", "pill", "credit", "small"}
Thumbnail (mode "thumbnail", spec key "thumbnail"): {"kicker", "line1", "line2", "tag"} -> 1280x720 PNG.
"""
import math
import cairocffi as cairo

LW, LH = 1920, 1080
X0 = 160            # left margin for left-aligned layouts
TEXTW = 1600        # usable text width

def install(m):
    m.W, m.H = LW, LH
    m.BG = _bg(m, LW, LH)
    m.BRAND_Y = 80
    m.DRAW = {k: (lambda f: (lambda ctx, t, sc: f(m, ctx, t, sc)))(f) for k, f in LAYOUTS.items()}

def _bg(m, w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, w, h); g.add_color_stop_rgb(0, *m.BG2); g.add_color_stop_rgb(1, *m.BG1)
    c.set_source(g); c.paint()
    r = cairo.RadialGradient(w * .85, h * .1, 0, w * .85, h * .1, 900)
    r.add_color_stop_rgba(0, *m.CORAL, .14); r.add_color_stop_rgba(1, *m.CORAL, 0)
    c.set_source(r); c.paint(); return s

def head(m, ctx, t, sc, y=340):
    a = m.appear(t, .05)
    m.block(ctx, sc.get("kicker", "").upper(), y, 34, m.CORAL, a, align="left", x=X0)
    return m.block(ctx, sc.get("title", ""), y + 95, 76, m.WHITE, a, heavy=True, maxw=TEXTW, align="left", x=X0, dy=(1 - a) * 25)

def title(m, ctx, t, sc):
    a, b, c = m.appear(t, .1), m.appear(t, .5), m.appear(t, 1.5)
    m.block(ctx, sc.get("kicker", "").upper(), 330, 36, m.CORAL, a)
    y = m.block(ctx, sc.get("line1"), 470, 110, m.WHITE, a, heavy=True, maxw=1600, dy=(1 - a) * 40)
    y = m.block(ctx, sc.get("line2"), y, 110, m.CORAL, b, heavy=True, maxw=1600, dy=(1 - b) * 40)
    m.block(ctx, sc.get("sub"), y + 50, 46, m.GREY, c, bold=False, maxw=1300, dy=(1 - c) * 25)

def chapter(m, ctx, t, sc):
    a, b = m.appear(t, .1), m.appear(t, .45)
    m.setfont(ctx, 260, True, True); n = sc.get("number", "")
    ctx.set_source_rgba(*m.CORAL, .9 * a); ctx.move_to(X0, 640 + (1 - a) * 30); ctx.show_text(n)
    nx = X0 + m.tw(ctx, n) + 80
    y = m.block(ctx, sc.get("title"), 520, 92, m.WHITE, b, heavy=True, maxw=1760 - nx, align="left", x=nx, dy=(1 - b) * 30)
    m.block(ctx, sc.get("sub"), y + 10, 44, m.GREY, m.appear(t, 1.0), bold=False, maxw=1760 - nx, align="left", x=nx)

def point(m, ctx, t, sc):
    y = head(m, ctx, t, sc)
    b = m.appear(t, .8)
    y = m.block(ctx, sc.get("body"), y + 70, 50, m.WHITE, b, bold=False, maxw=1450, align="left", x=X0, lh=1.35, dy=(1 - b) * 25)
    n = m.appear(t, 2.0)
    if sc.get("note"):
        ctx.set_source_rgba(*m.CORAL, n); ctx.rectangle(X0, y + 18, 6, 60); ctx.fill()
        m.block(ctx, sc.get("note"), y + 62, 40, m.GREY, n, bold=False, maxw=1400, align="left", x=X0 + 34)

def _box(m, ctx, x, y, w, label, text, col, a, bold, strike, t):
    size = 50 if bold else 46
    m.setfont(ctx, size, bold); lines = m.wrap(ctx, text, w - 110)
    h = len(lines) * size * 1.3 + 90; off = (1 - a) * 25
    ctx.set_source_rgba(*col, .15 * a); m.rrect(ctx, x, y + off, w, h, 26); ctx.fill()
    m.block(ctx, label, y - 24 + off, 32, col, a, align="left", x=x + 6)
    m.setfont(ctx, size, bold); yy = y + 82 + off
    for i, ln in enumerate(lines):
        fade = 1 - .45 * m.appear(t, strike + .3) if strike is not None else 1
        ctx.set_source_rgba(*m.WHITE, a * fade); ctx.move_to(x + 55, yy); ctx.show_text(ln)
        if strike is not None:
            s = m.appear(t, strike + .15 * i, .4)
            if s > 0:
                ctx.set_source_rgba(*m.RED, .95); ctx.set_line_width(5)
                ctx.move_to(x + 51, yy - 16); ctx.line_to(x + 51 + (m.tw(ctx, ln) + 8) * s, yy - 16); ctx.stroke()
                m.setfont(ctx, size, bold)
        yy += size * 1.3

def compare(m, ctx, t, sc):
    y = head(m, ctx, t, sc) + 110
    strike = 2.0 if sc.get("strike_a") else None
    _box(m, ctx, X0, y, 760, sc.get("a_label"), sc.get("a_text"), m.RED if strike is not None else m.GREY,
         m.appear(t, .6), False, strike, t)
    _box(m, ctx, X0 + 840, y, 760, sc.get("b_label"), sc.get("b_text"), m.GREEN,
         m.appear(t, 2.7 if strike is not None else 1.6), True, None, t)

def steps(m, ctx, t, sc):
    y = head(m, ctx, t, sc) + 120
    for k, txt in enumerate(sc.get("items", [])):
        a = m.appear(t, .8 + k * .8)
        if a <= 0: continue
        off = (1 - a) * 25
        ctx.arc(X0 + 30, y - 16 + off, 30, 0, 2 * math.pi); ctx.set_source_rgba(*m.CORAL, a); ctx.fill()
        m.setfont(ctx, 34, True); n = str(k + 1); ctx.set_source_rgba(*m.DARK, a)
        ctx.move_to(X0 + 30 - m.tw(ctx, n) / 2, y - 4 + off); ctx.show_text(n)
        y = m.block(ctx, txt, y, 46, m.WHITE, a, bold=False, maxw=1450, align="left", x=X0 + 90, lh=1.3, dy=off) + 34
    m.block(ctx, sc.get("note"), y + 30, 36, m.GREY, m.appear(t, .8 + len(sc.get("items", [])) * .8 + .3),
            bold=False, maxw=1450, align="left", x=X0)

def stat(m, ctx, t, sc):
    a, b, c = m.appear(t, .05), m.appear(t, .5), m.appear(t, 1.4)
    m.block(ctx, sc.get("kicker", "").upper(), 300, 34, m.CORAL, a, align="left", x=X0)
    m.setfont(ctx, 280, True, True); num = sc.get("number", "")
    ctx.set_source_rgba(*m.CORAL, b); ctx.move_to(X0 - 10, 640 + (1 - b) * 30); ctx.show_text(num)
    nx = X0 + m.tw(ctx, num) + 110
    y = m.block(ctx, sc.get("label"), 470, 64, m.WHITE, c, heavy=True, maxw=1760 - nx, align="left", x=nx)
    m.block(ctx, sc.get("source"), y + 20, 34, m.GREY, m.appear(t, 2.2), bold=False, maxw=1760 - nx, align="left", x=nx)

def headlines(m, ctx, t, sc):
    y = head(m, ctx, t, sc) + 110
    for k, it in enumerate(sc.get("items", [])[:5]):
        a = m.appear(t, .8 + k * .7)
        if a <= 0: continue
        off = (1 - a) * 25
        m.setfont(ctx, 32, True); d = it.get("date", "")
        dw = m.tw(ctx, d) + 44
        ctx.set_source_rgba(*m.CORAL, .18 * a); m.rrect(ctx, X0, y - 38 + off, dw, 52, 26); ctx.fill()
        ctx.set_source_rgba(*m.CORAL, a); ctx.move_to(X0 + 22, y - 1 + off); ctx.show_text(d)
        y = m.block(ctx, it.get("text"), y, 44, m.WHITE, a, bold=False, maxw=1560 - max(dw, 200),
                    align="left", x=X0 + max(dw, 200) + 30, lh=1.28, dy=off) + 40

def cta(m, ctx, t, sc):
    y = m.block(ctx, sc.get("headline"), 300, 54, m.GREY, m.appear(t, .1), bold=False, maxw=1400)
    b = m.appear(t, .7)
    y = m.block(ctx, sc.get("big"), y + 120, 130, m.CORAL, b, heavy=True, maxw=1600, dy=(1 - b) * 35)
    y = m.block(ctx, sc.get("sub"), y + 5, 46, m.WHITE, m.appear(t, 1.5), bold=False, maxw=1300)
    if sc.get("pill"): y = m.pill(ctx, sc["pill"], y + 50, m.appear(t, 2.6), size=42)
    m.block(ctx, sc.get("small"), y + 75, 34, m.GREY, m.appear(t, 3.4), bold=False)

def end(m, ctx, t, sc):
    a = m.appear(t, .1)
    m.block(ctx, sc.get("kicker", "").upper(), 330, 34, m.CORAL, a)
    y = m.block(ctx, sc.get("title"), 450, 80, m.WHITE, a, heavy=True, maxw=1500, dy=(1 - a) * 30)
    if sc.get("pill"): y = m.pill(ctx, sc["pill"], y + 30, m.appear(t, .8), filled=True, size=42)
    c = m.appear(t, 1.8)
    y = m.block(ctx, sc.get("credit"), y + 130, 48, m.WHITE, c, heavy=True)
    m.block(ctx, sc.get("small"), y + 5, 30, m.GREY, c, bold=False, maxw=1400)

LAYOUTS = dict(title=title, chapter=chapter, point=point, compare=compare, steps=steps, stat=stat,
               headlines=headlines, cta=cta, end=end)

def thumbnail(m, th, out):
    install(m)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, LW, LH); ctx = cairo.Context(s)
    ctx.set_source_surface(m.BG); ctx.paint()
    m.setfont(ctx, 44, True); k = th.get("kicker", "").upper()
    kw = m.tw(ctx, k) + 60
    ctx.set_source_rgba(*m.CORAL, 1); m.rrect(ctx, X0 - 30, 170, kw, 80, 40); ctx.fill()
    ctx.set_source_rgba(*m.DARK, 1); ctx.move_to(X0, 225); ctx.show_text(k)
    y = m.block(ctx, th.get("line1"), 460, 170, m.WHITE, 1, heavy=True, maxw=1600, align="left", x=X0 - 10, lh=1.08)
    y = m.block(ctx, th.get("line2"), y, 170, m.CORAL, 1, heavy=True, maxw=1600, align="left", x=X0 - 10, lh=1.08)
    m.block(ctx, th.get("tag"), 980, 44, m.GREY, 1, bold=True, align="left", x=X0)
    big = s
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1280, 720); c2 = cairo.Context(small)
    c2.scale(1280 / LW, 720 / LH); c2.set_source_surface(big); c2.paint()
    small.write_to_png(out)
