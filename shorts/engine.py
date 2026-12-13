"""Crab4u Shorts engine: turns a JSON spec into a 1080x1920 YouTube Short with music.

Usage:
  python3 engine.py spec.json preview OUTDIR   # end-state PNG of every scene, plus contact.png
  python3 engine.py spec.json render  OUT.mp4  # full video with music

Scene types (every scene has "type" and "dur" in seconds):
  hook     {"line1", "line2", "sub"}                 big two-line question or statement
  point    {"kicker", "title", "body", "note"}        one fact or idea, body is a paragraph
  compare  {"kicker", "title", "a_label", "a_text", "b_label", "b_text"}   before/after or A vs B
  steps    {"kicker", "title", "items": [..], "note"} numbered list, up to 4 short items
  stat     {"kicker", "number", "label", "source"}    one big number
  cta      {"headline", "big", "sub", "pill", "small"}
  end      {"kicker", "title", "pill", "credit", "small"}
Top-level spec keys: "brand" (small text at top), "scenes".
Keep all text inside the safe area; the engine wraps text automatically.
Requires: pip install cairocffi; ffmpeg; fonts Inter and Inter Display.
"""
import sys, os, math, json, subprocess, tempfile, shutil
import cairocffi as cairo
import numpy as np, wave

W, H, FPS = 1080, 1920, 30
BG1 = (0.055, 0.075, 0.125); BG2 = (0.09, 0.12, 0.20)
WHITE = (0.96, 0.95, 0.92); GREY = (0.62, 0.66, 0.74)
CORAL = (1.0, 0.45, 0.38); RED = (0.93, 0.33, 0.33); GREEN = (0.30, 0.80, 0.55)
DARK = (0.06, 0.08, 0.13)
FONT, FONT_HEAVY = "Inter", "Inter Display"
BRAND_Y = 210

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def appear(t, start, dur=0.45): return ease((t - start) / dur)

def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *BG2); g.add_color_stop_rgb(1, *BG1)
    c.set_source(g); c.paint()
    r = cairo.RadialGradient(W * .8, H * .12, 0, W * .8, H * .12, 900)
    r.add_color_stop_rgba(0, *CORAL, 0.13); r.add_color_stop_rgba(1, *CORAL, 0)
    c.set_source(r); c.paint(); return s
BG = make_bg()

def setfont(ctx, size, bold=True, heavy=False):
    ctx.select_font_face(FONT_HEAVY if heavy else FONT, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
def tw(ctx, s): return ctx.text_extents(s)[4]
def wrap(ctx, text, maxw):
    lines, cur = [], ""
    for word in str(text).split(" "):
        trial = (cur + " " + word).strip()
        if tw(ctx, trial) <= maxw or not cur: cur = trial
        else: lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines
def block(ctx, text, y, size, color, alpha=1.0, bold=True, heavy=False, maxw=900,
          align="center", x=90, lh=1.22, dy=0):
    """Draws wrapped text with first baseline at y. Returns the baseline y of the next line."""
    if not text: return y
    setfont(ctx, size, bold, heavy); lines = wrap(ctx, text, maxw)
    ctx.set_source_rgba(*color, alpha); yy = y + dy
    for ln in lines:
        xx = (W - tw(ctx, ln)) / 2 if align == "center" else x
        ctx.move_to(xx, yy); ctx.show_text(ln); yy += size * lh
    return yy - dy
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()
def pill(ctx, text, y, a, filled=False, size=46):
    setfont(ctx, size, True); w = tw(ctx, text); pw, ph = w + 90, size + 64
    px, py = (W - pw) / 2, y + (1 - a) * 30
    if filled:
        ctx.set_source_rgba(*CORAL, .9 * a); rrect(ctx, px, py, pw, ph, ph / 2); ctx.fill()
        ctx.set_source_rgba(*DARK, a)
    else:
        ctx.set_source_rgba(*WHITE, .1 * a); rrect(ctx, px, py, pw, ph, ph / 2); ctx.fill()
        ctx.set_source_rgba(*CORAL, a); ctx.set_line_width(3); rrect(ctx, px, py, pw, ph, ph / 2); ctx.stroke()
        ctx.set_source_rgba(*WHITE, a)
    ctx.move_to(px + 45, py + ph / 2 + size * .36); ctx.show_text(text)
    return py + ph

def header(ctx, t, sc, top=560):
    a = appear(t, .05)
    block(ctx, sc.get("kicker", "").upper(), top, 40, CORAL, a)
    return block(ctx, sc.get("title", ""), top + 120, 88, WHITE, a, heavy=True, maxw=920, dy=(1 - a) * 30)

def d_hook(ctx, t, sc):
    a, b, c = appear(t, .1), appear(t, .45), appear(t, 1.4)
    y = block(ctx, sc.get("line1"), 760, 100, WHITE, a, heavy=True, maxw=940, dy=(1 - a) * 40)
    y = block(ctx, sc.get("line2"), y, 100, CORAL, b, heavy=True, maxw=940, dy=(1 - b) * 40)
    block(ctx, sc.get("sub"), y + 70, 50, GREY, c, bold=False, maxw=840, dy=(1 - c) * 30)

def d_point(ctx, t, sc):
    y = header(ctx, t, sc)
    b = appear(t, .8)
    y = block(ctx, sc.get("body"), y + 90, 56, WHITE, b, bold=False, maxw=880, lh=1.3, dy=(1 - b) * 30)
    block(ctx, sc.get("note"), y + 60, 42, GREY, appear(t, 2.0), bold=False, maxw=860)

def box(ctx, label, text, y, col, a, bold, strike_t=None, t=0):
    size = 60 if bold else 56
    setfont(ctx, size, bold); lines = wrap(ctx, text, 780); h = len(lines) * size * 1.3 + 95
    off = (1 - a) * 30
    ctx.set_source_rgba(*col, .15 * a); rrect(ctx, 90, y + off, 900, h, 28); ctx.fill()
    block(ctx, label, y - 28 + off, 36, col, a, align="left", x=96)
    setfont(ctx, size, bold); yy = y + 92 + off
    for i, ln in enumerate(lines):
        fade = 1 - .45 * appear(t, strike_t + .3) if strike_t is not None else 1
        ctx.set_source_rgba(*WHITE, a * fade); ctx.move_to(150, yy); ctx.show_text(ln)
        if strike_t is not None:
            s = appear(t, strike_t + .15 * i, .4)
            if s > 0:
                ctx.set_source_rgba(*RED, .95); ctx.set_line_width(6)
                ctx.move_to(146, yy - 18); ctx.line_to(146 + (tw(ctx, ln) + 8) * s, yy - 18); ctx.stroke()
                setfont(ctx, size, bold)
        yy += size * 1.3
    return y + h

def d_compare(ctx, t, sc):
    y = header(ctx, t, sc) + 110
    strike = 2.0 if sc.get("strike_a", False) else None
    a_col = RED if strike is not None else GREY
    y = box(ctx, sc.get("a_label"), sc.get("a_text"), y, a_col, appear(t, .6), False, strike, t)
    box(ctx, sc.get("b_label"), sc.get("b_text"), y + 120, GREEN, appear(t, 2.7 if strike else 1.6), True, None, t)

def d_steps(ctx, t, sc):
    y = header(ctx, t, sc) + 170
    for k, txt in enumerate(sc.get("items", [])):
        a = appear(t, .8 + k * .9)
        if a <= 0: continue
        off = (1 - a) * 30
        ctx.arc(130, y - 18 + off, 34, 0, 2 * math.pi); ctx.set_source_rgba(*CORAL, a); ctx.fill()
        setfont(ctx, 38, True); n = str(k + 1); ctx.set_source_rgba(*DARK, a)
        ctx.move_to(130 - tw(ctx, n) / 2, y - 5 + off); ctx.show_text(n)
        y = block(ctx, txt, y, 52, WHITE, a, bold=False, maxw=760, align="left", x=195, lh=1.3, dy=off) + 55
    block(ctx, sc.get("note"), y + 30, 40, GREY, appear(t, .8 + len(sc.get("items", [])) * .9 + .3), bold=False, maxw=840)

def d_stat(ctx, t, sc):
    a, b, c = appear(t, .05), appear(t, .5), appear(t, 1.4)
    block(ctx, sc.get("kicker", "").upper(), 620, 40, CORAL, a)
    y = block(ctx, sc.get("number"), 860, 220, CORAL, b, heavy=True, maxw=960, dy=(1 - b) * 40)
    y = block(ctx, sc.get("label"), y - 60, 60, WHITE, c, heavy=True, maxw=880)
    block(ctx, sc.get("source"), y + 50, 36, GREY, appear(t, 2.2), bold=False, maxw=840)

def d_cta(ctx, t, sc):
    y = block(ctx, sc.get("headline"), 560, 64, GREY, appear(t, .1), bold=False, maxw=880)
    b = appear(t, .7)
    y = block(ctx, sc.get("big"), y + 140, 140, CORAL, b, heavy=True, maxw=960, dy=(1 - b) * 40)
    y = block(ctx, sc.get("sub"), y + 10, 50, WHITE, appear(t, 1.5), bold=False, maxw=840)
    if sc.get("pill"): y = pill(ctx, sc["pill"], y + 80, appear(t, 2.6))
    block(ctx, sc.get("small"), y + 90, 40, GREY, appear(t, 3.4), bold=False)

def d_end(ctx, t, sc):
    a = appear(t, .1)
    block(ctx, sc.get("kicker", "").upper(), 560, 40, CORAL, a)
    y = block(ctx, sc.get("title"), 680, 80, WHITE, a, heavy=True, maxw=900, dy=(1 - a) * 30)
    if sc.get("pill"): y = pill(ctx, sc["pill"], y + 40, appear(t, .8), filled=True)
    c = appear(t, 1.8)
    y = block(ctx, sc.get("credit"), y + 200, 52, WHITE, c, heavy=True)
    block(ctx, sc.get("small"), y + 10, 34, GREY, c, bold=False, maxw=800)

DRAW = dict(hook=d_hook, point=d_point, compare=d_compare, steps=d_steps, stat=d_stat, cta=d_cta, end=d_end)

def frame(spec, sc, t, first):
    d = sc["dur"]; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    ctx.set_source_surface(BG); ctx.paint()
    setfont(ctx, 34, True); b = spec.get("brand", "")
    ctx.set_source_rgba(*GREY, .85); ctx.move_to((W - tw(ctx, b)) / 2, BRAND_Y); ctx.show_text(b)
    DRAW[sc["type"]](ctx, t, sc)
    fade = 0.0
    if t < .25: fade = 1 - t / .25
    if t > d - .25: fade = max(fade, (t - (d - .25)) / .25)
    if fade > 0: ctx.set_source_surface(BG); ctx.paint_with_alpha(min(1, fade))
    return s

def render_scene(spec, sc, first, out):
    n = int(round(sc["dur"] * FPS)); tmp = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        s = frame(spec, sc, f / FPS, first); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

def music(path, dur):
    sr = 44100; n = int(sr * dur); out = np.zeros(n)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[48, 55, 64, 71], [45, 52, 60, 67], [41, 48, 57, 64], [43, 50, 59, 62]]; L = 4.0
    for k in range(int(dur / L) + 1):
        ch = chords[k % 4]; s = int(k * L * sr); e = min(n, int((k * L + L + 1.5) * sr))
        if s >= n: break
        tt = np.arange(e - s) / sr; env = np.minimum(1, tt / 1.2) * np.clip((L + 1.5 - tt) / 1.5, 0, 1)
        seg = np.zeros(e - s)
        for m in ch:
            f = hz(m)
            for det in (-.12, .12): seg += np.sin(2 * np.pi * f * (1 + det / 100) * tt) + .25 * np.sin(4 * np.pi * f * tt)
        out[s:e] += seg * env * .05
        for j, m in enumerate([ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 12] * 2):
            bs = s + int(j * .5 * sr); be = min(n, bs + int(1.6 * sr))
            if bs >= n: break
            bt = np.arange(be - bs) / sr
            out[bs:be] += .035 * np.sin(2 * np.pi * hz(m) * bt) * np.exp(-bt * 3) * np.minimum(1, bt / .01)
    out = np.convolve(out, np.ones(8) / 8, mode="same")
    fade = np.ones(n); fi, fo = int(1.5 * sr), int(3 * sr)
    fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
    out = out * fade; out = out / np.max(np.abs(out)) * .32
    st = np.stack([out, np.roll(out, int(.012 * sr))], 1)
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()

def main(argv):
    global W, H, BG, DRAW, BRAND_Y
    spec = json.load(open(argv[1])); mode, out = argv[2], argv[3]
    if spec.get("format") == "landscape":
        import landscape; landscape.install(sys.modules[__name__])
    scenes = spec["scenes"]
    if mode == "thumbnail":
        import landscape; landscape.thumbnail(sys.modules[__name__], spec["thumbnail"], out); print("done", out); return
    if mode == "preview":
        os.makedirs(out, exist_ok=True); paths = []
        for i, sc in enumerate(scenes):
            p = os.path.join(out, f"scene_{i:02d}.png"); frame(spec, sc, sc["dur"] - .4, False).write_to_png(p); paths.append(p)
        from PIL import Image
        tw_, th_ = (384, 216) if W > H else (270, 480)
        ims = [Image.open(p).convert("RGB").resize((tw_, th_)) for p in paths]
        cols = 4 if W > H else 5; rows = (len(ims) + cols - 1) // cols; m = Image.new("RGB", (tw_ * cols, th_ * rows))
        for i, im in enumerate(ims): m.paste(im, ((i % cols) * tw_, (i // cols) * th_))
        m.save(os.path.join(out, "contact.png"))
        return
    tmpd = tempfile.mkdtemp(); files = []; chapters = []; tsum = 0.0
    for i, sc in enumerate(scenes):
        if sc.get("chapter"): chapters.append((tsum, sc["chapter"]))
        f = os.path.join(tmpd, f"s{i:02d}.mp4"); render_scene(spec, sc, i == 0, f); files.append(f); tsum += sc["dur"]
    lst = os.path.join(tmpd, "list.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    silent = os.path.join(tmpd, "silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    wav = os.path.join(tmpd, "m.wav"); music(wav, tsum + 1)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmpd); print(f"done {out} {tsum:.1f}s")
    for t0, name in chapters:
        print(f"CHAPTER {int(t0)//60}:{int(t0)%60:02d} {name}")

if __name__ == "__main__":
    main(sys.argv)
