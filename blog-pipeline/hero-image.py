#!/usr/bin/env python3
"""Hughey LLC blog hero image generator.

Draws an abstract, on-brand hero image (near-black background, warm gold light,
no text) for a blog post. No outside services or keys. The design motif is
chosen from the post's title and tags, and the slug seeds the variation, so
every post gets its own image and re-running gives the same result.

Usage:
  python3 blog-pipeline/hero-image.py <slug> "<title>" ["tag1, tag2"] [--motif NAME]
Writes public/images/blog/<slug>.png (1536x1024).
Needs: pip install cairocffi numpy pillow
"""
import argparse, hashlib, math, os, random, sys
import cairocffi as cairo
import numpy as np
from PIL import Image

W, H = 1536, 1024
GOLD = (0.86, 0.67, 0.30)
PALE = (1.0, 0.90, 0.66)

MOTIFS = {
    "growth":   ["roi", "budget", "revenue", "value", "growth", "scal", "profit", "cost", "pricing", "fee", "compensation", "salary", "benchmark", "forecast"],
    "tiles":    ["ads", "advertis", "display", "programmatic", "ppc", "google ads", "facebook", "lsa", "directory", "directories", "listing", "tv", "billboard", "native", "media buy"],
    "network":  ["referral", "network", "relationship", "partner", "social", "linkedin", "community", "association", "merger", "integrat", "byline", "publication", "pr ", "media relations"],
    "funnel":   ["intake", "convert", "conversion", "lead", "attribution", "track", "funnel", "call", "onboarding", "follow-up", "crm", "portal", "pipeline"],
    "rings":    ["seo", "search", "local", "google business", "map", "geo", "target", "segment", "niche", "aeo", "ai search", "keyword", "ranking"],
    "pillars":  ["brand", "rebrand", "reputation", "review", "award", "recognition", "compliance", "ethics", "rule", "bar ", "privacy", "trust", "authority", "credib"],
    "waves":    ["content", "video", "email", "newsletter", "podcast", "blog", "tiktok", "short-form", "story", "copy", "writing", "website"],
}

def pick_motif(text, rng):
    t = " " + text.lower() + " "
    scores = {m: sum(t.count(k) for k in keys) for m, keys in MOTIFS.items()}
    best = max(scores.values())
    if best == 0:
        return rng.choice(sorted(MOTIFS))
    return sorted(m for m, s in scores.items() if s == best)[0]

def glow(c, x, y, r, a, col=GOLD):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def dot(c, x, y, r=3, halo=18, a=0.5):
    glow(c, x, y, halo, a)
    c.set_source_rgba(*PALE, 1); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def stroke_glow(c, path_fn, width=2.2, alpha=0.95):
    for w, a in [(width * 7, alpha * 0.06), (width * 3, alpha * 0.15), (width, alpha)]:
        c.set_source_rgba(*GOLD, a); c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        path_fn(); c.stroke()

# ---------- motifs ----------

def m_growth(c, r):
    n = r.randint(11, 16); x0, x1, base = 160, 1380, 860
    step = (x1 - x0) / (n - 1)
    glow(c, x1 - 120, 300, 650, 0.15)
    hs = []; h = r.uniform(40, 80)
    for i in range(n):
        h += r.uniform(20, 55) * (1 + i / n); hs.append(h)
    scale = 620 / hs[-1]; hs = [v * scale for v in hs]
    for i, v in enumerate(hs):
        x = x0 + i * step
        g = cairo.LinearGradient(0, base - v, 0, base)
        g.add_color_stop_rgba(0, *GOLD, 0.07 + 0.11 * i / n); g.add_color_stop_rgba(1, *GOLD, 0)
        c.set_source(g); c.rectangle(x - step * 0.26, base - v, step * 0.52, v); c.fill()
    pts = [(x0 + i * step, base - v) for i, v in enumerate(hs)]
    def p():
        c.move_to(*pts[0])
        for (a, b), (cc, d) in zip(pts, pts[1:]):
            m = (a + cc) / 2; c.curve_to(m, b, m, d, cc, d)
    stroke_glow(c, p)
    for i, (x, y) in enumerate(pts):
        if i % 3 == 0 or i == n - 1:
            dot(c, x, y, 5 if i == n - 1 else 3, 34 if i == n - 1 else 18)
    c.set_source_rgba(*GOLD, 0.22); c.set_line_width(1)
    c.move_to(110, base + 0.5); c.line_to(1430, base + 0.5); c.stroke()

def m_tiles(c, r):
    vx, vy = r.uniform(-900, -500), r.uniform(420, 600)
    cols, rows = r.randint(10, 13), r.randint(6, 8)
    glow(c, 1000, vy, 600, 0.12)
    lit = {(r.randrange(cols // 3, cols), r.randrange(rows)) for _ in range(5)}
    hero = max(lit)
    for ci in range(cols):
        t0, t1 = ci / cols, (ci + 0.82) / cols
        for ri in range(rows):
            def pt(t, rr):
                x = 1480 + (vx - 1480) * (1 - t) * 0.75
                sy = 1 - (1 - t) * 0.75
                return x, vy + (70 + rr * (880 / rows) - vy) * sy
            q = [pt(t1, ri), pt(t1, ri + 0.8), pt(t0, ri + 0.8), pt(t0, ri)]
            c.move_to(*q[0]); [c.line_to(*k) for k in q[1:]]; c.close_path()
            on, hh = (ci, ri) in lit, (ci, ri) == hero
            c.set_source_rgba(*GOLD, 0.55 if hh else (0.16 if on else 0.025)); c.fill_preserve()
            c.set_source_rgba(*GOLD, 0.9 if hh else (0.4 if on else 0.12)); c.set_line_width(1.8 if hh else 0.9); c.stroke()
            if hh:
                glow(c, sum(k[0] for k in q) / 4, sum(k[1] for k in q) / 4, 220, 0.35)

def m_network(c, r):
    cx, cy = r.uniform(900, 1100), r.uniform(440, 580)
    glow(c, cx, cy, 560, 0.14)
    nodes = [(cx, cy)]
    for ring, cnt in [(220, 6), (420, 10), (640, 14)]:
        off = r.uniform(0, 1)
        for k in range(cnt):
            a = 2 * math.pi * (k + off) / cnt + r.uniform(-0.15, 0.15)
            rr = ring * r.uniform(0.85, 1.12)
            nodes.append((cx + rr * math.cos(a) * 1.25, cy + rr * math.sin(a) * 0.8))
    for i, (x, y) in enumerate(nodes):
        ds = sorted(range(len(nodes)), key=lambda j: (nodes[j][0] - x) ** 2 + (nodes[j][1] - y) ** 2)
        for j in ds[1:3 if i else 7]:
            d = math.dist((x, y), nodes[j])
            c.set_source_rgba(*GOLD, max(0.05, 0.45 - d / 1400)); c.set_line_width(1.1)
            c.move_to(x, y); c.line_to(*nodes[j]); c.stroke()
    for i, (x, y) in enumerate(nodes):
        if 0 <= x <= W and 0 <= y <= H:
            dot(c, x, y, 7 if i == 0 else 2.6, 60 if i == 0 else 16, 0.6 if i == 0 else 0.35)

def m_funnel(c, r):
    tx, ty = r.uniform(1080, 1220), r.uniform(470, 560)
    glow(c, tx, ty, 420, 0.22)
    n = r.randint(26, 36)
    for k in range(n):
        y0 = 80 + (H - 160) * k / (n - 1) + r.uniform(-8, 8)
        bend = r.uniform(0.35, 0.6)
        a = 0.12 + 0.5 * (1 - abs(k / (n - 1) - 0.5) * 2) ** 2
        c.set_source_rgba(*GOLD, a * 0.6); c.set_line_width(1.2)
        c.move_to(-20, y0); c.curve_to(tx * bend, y0, tx * 0.7, ty, tx, ty); c.stroke()
        if r.random() < 0.3:
            t = r.uniform(0.15, 0.6); x = -20 + (tx + 20) * t
            dot(c, x, y0 + (ty - y0) * t ** 2.2, 2, 10, 0.3)
    stroke_glow(c, lambda: (c.move_to(tx, ty), c.line_to(1500, ty)), 2.4)
    dot(c, tx, ty, 7, 70, 0.7)

def m_rings(c, r):
    cx, cy = r.uniform(950, 1120), r.uniform(450, 570)
    glow(c, cx, cy, 520, 0.16)
    for k in range(1, 14):
        rr = k * r.uniform(52, 62)
        c.set_source_rgba(*GOLD, 0.42 / k ** 0.6); c.set_line_width(1.6 if k % 4 == 0 else 0.9)
        c.save(); c.translate(cx, cy); c.scale(1.0, 0.62); c.arc(0, 0, rr, 0, 2 * math.pi); c.restore(); c.stroke()
    for _ in range(r.randint(18, 28)):
        a, rr = r.uniform(0, 2 * math.pi), r.uniform(120, 760)
        dot(c, cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.62, 1.8, 10, 0.25)
    stroke_glow(c, lambda: (c.move_to(cx, cy - 260), c.line_to(cx, cy)), 1.6)
    dot(c, cx, cy, 8, 80, 0.7)

def m_pillars(c, r):
    n = r.randint(5, 7); gap = 1240 / n; x0 = 150
    floor = 880; hero = r.randrange(1, n - 1)
    glow(c, x0 + gap * (hero + 0.5), 420, 520, 0.16)
    for i in range(n):
        x = x0 + i * gap + gap * 0.28; w = gap * 0.44
        top = r.uniform(150, 260) if i != hero else 110
        a = 0.5 if i == hero else 0.13
        g = cairo.LinearGradient(x, 0, x + w, 0)
        g.add_color_stop_rgba(0, *GOLD, a * 0.15); g.add_color_stop_rgba(0.5, *GOLD, a); g.add_color_stop_rgba(1, *GOLD, a * 0.15)
        c.set_source(g); c.rectangle(x, top, w, floor - top); c.fill()
        c.set_source_rgba(*GOLD, a + 0.15); c.set_line_width(1.2)
        c.rectangle(x - 12, top - 18, w + 24, 18); c.stroke()
        c.rectangle(x - 12, floor, w + 24, 16); c.stroke()
    c.set_source_rgba(*GOLD, 0.25); c.set_line_width(1)
    c.move_to(100, floor + 40.5); c.line_to(1436, floor + 40.5); c.stroke()

def m_waves(c, r):
    glow(c, 1000, 500, 640, 0.13)
    n = r.randint(18, 26)
    f1, f2, ph = r.uniform(1.4, 2.4), r.uniform(3, 5), r.uniform(0, 6)
    for k in range(n):
        off = (k - n / 2) * 18; amp = 140 * (1 - abs(k - n / 2) / n)
        hero = k == n // 2
        def p(off=off, amp=amp):
            for i in range(0, 161):
                x = -20 + i * (W + 40) / 160; t = i / 160
                y = 512 + off + amp * math.sin(t * f1 * math.pi + ph) * math.sin(t * math.pi) + 18 * math.sin(t * f2 * math.pi + k * 0.3)
                (c.move_to if i == 0 else c.line_to)(x, y)
        if hero:
            stroke_glow(c, p, 2.4)
        else:
            c.set_source_rgba(*GOLD, 0.06 + 0.22 * (1 - abs(k - n / 2) / (n / 2))); c.set_line_width(1); p(); c.stroke()

DRAW = {"growth": m_growth, "tiles": m_tiles, "network": m_network, "funnel": m_funnel,
        "rings": m_rings, "pillars": m_pillars, "waves": m_waves}

def render(slug, title, tags="", motif=None, out_dir="public/images/blog"):
    seed = int(hashlib.sha256(slug.encode()).hexdigest()[:12], 16)
    rng = random.Random(seed)
    motif = motif or pick_motif(f"{title} {tags} {slug.replace('-', ' ')}", rng)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgb(0.035, 0.032, 0.03); c.paint()
    c.set_antialias(cairo.ANTIALIAS_BEST)
    DRAW[motif](c, rng)
    buf = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)[:, :, 2::-1].astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W / 1.4)) ** 2 + ((yy - H / 2) / (H / 1.3)) ** 2)
    buf = buf * v[..., None] + np.random.default_rng(seed).normal(0, 4, (H, W, 1))
    img = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8))
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{slug}.png")
    img.save(path)
    return path, motif

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("slug"); ap.add_argument("title"); ap.add_argument("tags", nargs="?", default="")
    ap.add_argument("--motif", choices=sorted(DRAW)); ap.add_argument("--out", default="public/images/blog")
    a = ap.parse_args()
    path, motif = render(a.slug, a.title, a.tags, a.motif, a.out)
    print(f"{path} ({motif})")
