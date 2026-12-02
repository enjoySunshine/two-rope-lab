# -*- coding: utf-8 -*-
# Run with: python3 -I make_svg.py
# Data verified against the library's default tick (see /workspace/verify/run5.mjs).

W, H = 1280, 960
# drawing area
ax0, ay0, ax1, ay1 = 90, 130, 940, 820
# world coordinate bounds actually spanned by the data:
# x: 0..80, y: 0..40  (screen y grows downward)
wx0, wy0, wx1, wy1 = 0.0, 0.0, 80.0, 40.0
pad = 6.0
sx = (ax1 - ax0) / (wx1 - wx0 + 2 * pad)
sy = (ay1 - ay0) / (wy1 - wy0 + 2 * pad)
s = min(sx, sy)

def X(x):
    return ax0 + (x - wx0 + pad) * s

def Y(y):
    return ay1 - (y - wy0 + pad) * s

FONT = "Noto Sans CJK SC"

# nodes: (key, role, start (x,y), step5 (x,y))
nodes = [
    ("L", "左边", (0.0, 0.0),  (1.5660, 11.3036)),
    ("M", "中间", (10.0, 40.0), (15.4086, 32.1648)),
    ("R", "右边", (80.0, 10.0), (67.6167, 14.3669)),
]
start = {k: (X(p[0]), Y(p[1])) for k, _, p, _ in nodes}
end   = {k: (X(p[0]), Y(p[1])) for k, _, _, p in nodes}

# ropes: (key, from, to, measured length, slack length, slack excess)
ropes = [
    ("seg1", "L", "M", "25.0361", 25, 0.0361),
    ("seg2", "M", "R", "55.1584", 55, 0.1584),
]

parts = []
parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
parts.append('<rect width="100%" height="100%" fill="#ffffff"/>')

# ---- title ----
parts.append(f'<text x="{W/2}" y="56" text-anchor="middle" font-family="{FONT}" '
             f'font-size="30" font-weight="700" fill="#111827">三个人 · 两段绳子 · 手动五步后的位置（节拍器关闭，只保留第五步）</text>')

# ---- frame + grid ----
parts.append(f'<rect x="{ax0-12}" y="{ay0-12}" width="{ax1-ax0+24}" height="{ay1-ay0+24}" '
             f'fill="#fcfcfd" stroke="#d1d5db" stroke-width="1.5" rx="8"/>')
for gx in range(0, 81, 10):
    parts.append(f'<line x1="{X(gx):.2f}" y1="{ay0}" x2="{X(gx):.2f}" y2="{ay1}" stroke="#eef0f3" stroke-width="1"/>')
for gy in range(0, 41, 10):
    parts.append(f'<line x1="{ax0}" y1="{Y(gy):.2f}" x2="{ax1}" y2="{Y(gy):.2f}" stroke="#eef0f3" stroke-width="1"/>')

# arrow marker for movement trails
parts.append('''<defs>
<marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto" markerUnits="strokeWidth">
<path d="M0,0 L8,3 L0,6 Z" fill="#9ca3af"/>
</marker>
</defs>''')

# ---- movement trails (start hollow -> end solid), light gray dashed, NOT ropes ----
for k, _, _, _ in nodes:
    x0, y0 = start[k]; x1, y1 = end[k]
    parts.append(f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" '
                 f'stroke="#9ca3af" stroke-width="1.6" stroke-dasharray="6 5" marker-end="url(#arrow)"/>')

# ---- the two ropes, as two separate lines ----
# segment 1 label offset to one side; segment 2 label to the other side
def label_pos(a, b, side, off=26):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = (dx*dx + dy*dy) ** 0.5
    nx, ny = -dy / L, dx / L          # normal
    return mx + nx * off * side, my + ny * off * side

seg_ends = []
for key, a, b, label, slack, extra in ropes:
    p, q = end[a], end[b]
    parts.append(f'<line x1="{p[0]:.2f}" y1="{p[1]:.2f}" x2="{q[0]:.2f}" y2="{q[1]:.2f}" '
                 f'stroke="#1d4ed8" stroke-width="3.2" stroke-linecap="round"/>')
    seg_ends.append((key, a, b, p, q, label, slack, extra))

# labels beside (not on) the lines, each with its own white pill
side = 1
for key, a, b, p, q, label, slack, extra in seg_ends:
    lx, ly = label_pos(p, q, side)
    side *= -1
    txt = label
    parts.append(f'<rect x="{lx-58:.2f}" y="{ly-17:.2f}" width="116" height="30" rx="6" '
                 f'fill="#ffffff" stroke="#1d4ed8" stroke-width="1.2" opacity="0.96"/>')
    parts.append(f'<text x="{lx:.2f}" y="{ly+4:.2f}" text-anchor="middle" font-family="{FONT}" '
                 f'font-size="18" fill="#1d4ed8" font-weight="600">{txt}</text>')

# ---- start hollow circles ----
for k, role, _, _ in nodes:
    x, y = start[k]
    parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="9" fill="#ffffff" stroke="#374151" stroke-width="2.2"/>')

# ---- step-5 solid dots ----
for k, role, _, _ in nodes:
    x, y = end[k]
    parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="10" fill="#111827"/>')

# ---- coordinate labels ----
def coord_label(k, role, p0, p1, dx, dy, anchor):
    x, y = end[k]
    txt = f"{role}（第五步） {p1[0]:.4f}, {p1[1]:.4f}"
    parts.append(f'<text x="{x+dx:.2f}" y="{y+dy:.2f}" text-anchor="{anchor}" font-family="{FONT}" '
                 f'font-size="16.5" fill="#111827" font-weight="600">{txt}</text>')
    sx0, sy0 = start[k]
    stxt = f"出发 {p0[0]:.0f}, {p0[1]:.0f}"
    # place the start caption on the opposite side to avoid overlap
    parts.append(f'<text x="{sx0-dx:.2f}" y="{sy0-dy+6:.2f}" text-anchor="{anchor}" font-family="{FONT}" '
                 f'font-size="14.5" fill="#6b7280">{stxt}</text>')

coord_label("L", "左边", (0,0), (1.5660,11.3036), 16, 30, "start")
coord_label("M", "中间", (10,40), (15.4086,32.1648), 0, -22, "middle")
coord_label("R", "右边", (80,10), (67.6167,14.3669), -16, 34, "end")

# ---- info panel on the right ----
px, py, pw, ph = 975, 150, 270, 560
parts.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="10" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>')
ty = py + 38
def panel(text, size=16, weight="400", color="#1f2937", gap=30, indent=0):
    global ty
    parts.append(f'<text x="{px+20+indent}" y="{ty}" font-family="{FONT}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{color}">{text}</text>')
    ty += gap

panel("场记（两段分开记）", 19, "700", "#111827", 34)
panel("初始长度 → 第五步长度", 15, "600", "#374151", 28)
panel("第一段（左边—中间）", 15.5, "600", "#1d4ed8", 26)
panel("41.2311 → 25.0361", 15, "400", "#374151", 26, indent=12)
panel("松弛长度 25（不写在线上）", 14.5, "400", "#6b7280", 26, indent=12)
panel("第一段余下 0.0361", 15.5, "700", "#b45309", 34, indent=12)
panel("第二段（中间—右边）", 15.5, "600", "#1d4ed8", 26)
panel("76.1577 → 55.1584", 15, "400", "#374151", 26, indent=12)
panel("松弛长度 55（不写在线上）", 14.5, "400", "#6b7280", 26, indent=12)
panel("第二段余下 0.1584", 15.5, "700", "#b45309", 34, indent=12)
panel("两段都还没收紧；", 15, "600", "#111827", 26)
panel("第二段余得更多。", 15, "600", "#111827", 30)
panel("余量按两段分别记录，", 14.5, "400", "#4b5563", 24)
panel("不合并成 0.1945。", 14.5, "400", "#4b5563", 34)
panel("左边—右边之间没有绳子，", 14.5, "400", "#4b5563", 24)
panel("画面上不连第三条线。", 14.5, "400", "#4b5563", 34)
panel("中间点 15.4086, 32.1648", 14.5, "600", "#374151", 24)
panel("是两段的接头，", 14.5, "400", "#4b5563", 24)
panel("不是任何一段的中点。", 14.5, "400", "#4b5563", 24)

# ---- legend ----
lgx, lgy = 975, 720
parts.append(f'<rect x="{lgx}" y="{lgy}" width="270" height="128" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>')
parts.append(f'<line x1="{lgx+20}" y1="{lgy+28}" x2="{lgx+60}" y2="{lgy+28}" stroke="#1d4ed8" stroke-width="3.2" stroke-linecap="round"/>')
parts.append(f'<text x="{lgx+72}" y="{lgy+34}" font-family="{FONT}" font-size="15" fill="#1f2937">绳子（两段分开）</text>')
parts.append(f'<circle cx="{lgx+40}" cy="{lgy+58}" r="8" fill="#111827"/>')
parts.append(f'<text x="{lgx+72}" y="{lgy+64}" font-family="{FONT}" font-size="15" fill="#1f2937">第五步的人（实心）</text>')
parts.append(f'<circle cx="{lgx+40}" cy="{lgy+88}" r="8" fill="#ffffff" stroke="#374151" stroke-width="2"/>')
parts.append(f'<text x="{lgx+72}" y="{lgy+94}" font-family="{FONT}" font-size="15" fill="#1f2937">出发位置（空心小圆）</text>')
parts.append(f'<line x1="{lgx+20}" y1="{lgy+115}" x2="{lgx+60}" y2="{lgy+115}" stroke="#9ca3af" stroke-width="1.6" stroke-dasharray="6 5"/>')
parts.append(f'<text x="{lgx+72}" y="{lgy+121}" font-family="{FONT}" font-size="15" fill="#1f2937">灰虚线：五步移动方向</text>')

parts.append('</svg>')
with open("/workspace/diagram/step5.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(parts))
print("wrote /workspace/diagram/step5.svg")
