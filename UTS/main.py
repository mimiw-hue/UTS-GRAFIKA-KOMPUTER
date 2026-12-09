"""
Sehari di Telaga Pegunungan - Animasi 2D dengan Python (Pygame)
UTS Grafika Komputer (CS20-3505) - Universitas Nahdlatul Ulama Blitar

Nama : Rizky Agung Dermawan
NIM  : 2455201006

Seluruh objek digambar PIXEL DEMI PIXEL pada kanvas kecil (320 x 180) memakai
algoritma buatan sendiri, lalu kanvas diperbesar (scale) ke jendela.
Pygame hanya dipakai untuk jendela, event, timing (FPS), dan set_at/fill piksel.

Materi yang dipakai (7 dari 7):
  a. Sistem koordinat & representasi objek 2D (titik, garis, piksel)
  b. Algoritma garis  : Bresenham
  c. Algoritma lingkaran: Midpoint Circle + poligon (outline & scanline fill)
  d. Transformasi 2D  : translasi, rotasi, scaling, refleksi (matriks homogen 3x3)
  e. Animasi 2D       : frame, FPS, timeline, pergerakan objek
  f. Pemodelan objek  : geometric primitives (titik, garis, lingkaran, poligon)
  g. Layering / Z-order: setiap objek punya nilai z, digambar urut dari kecil ke besar
"""

import math
import sys

import pygame

# --------------------------------------------------------------------------
# KONFIGURASI
# --------------------------------------------------------------------------
W, H = 320, 180          # resolusi kanvas (piksel logis)
SCALE = 3                # pembesaran ke jendela -> 960 x 540
FPS_DEFAULT = 30         # frame per second awal
HORIZON = 110            # garis cakrawala (y) -> batas langit & air
DAY_LENGTH = 24.0        # detik untuk satu siklus pagi -> petang


# --------------------------------------------------------------------------
# (d) TRANSFORMASI GEOMETRI 2D - matriks homogen 3x3
# --------------------------------------------------------------------------
def identity():
    return [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
            for i in range(3)]


def compose(*matrices):
    """Gabungkan transformasi: compose(A, B, C) = A x B x C
    (C diterapkan lebih dulu ke titik)."""
    result = identity()
    for m in matrices:
        result = mat_mul(result, m)
    return result


def translation(tx, ty):
    return [[1, 0, tx], [0, 1, ty], [0, 0, 1]]


def rotation(deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def scaling(sx, sy):
    return [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]


def reflection_horizontal(y0):
    """Cermin terhadap garis horizontal y = y0 (dipakai untuk bayangan di air)."""
    return compose(translation(0, y0), scaling(1, -1), translation(0, -y0))


def reflection_vertical(x0):
    """Cermin terhadap garis vertikal x = x0 (dipakai saat perahu berbalik arah)."""
    return compose(translation(x0, 0), scaling(-1, 1), translation(-x0, 0))


def about(cx, cy, m):
    """Terapkan matriks m dengan pusat (cx, cy) - mis. rotasi/scaling di tempat."""
    return compose(translation(cx, cy), m, translation(-cx, -cy))


def transform(m, points):
    return [(m[0][0] * x + m[0][1] * y + m[0][2],
             m[1][0] * x + m[1][1] * y + m[1][2]) for x, y in points]


# --------------------------------------------------------------------------
# (a) PIKSEL & (b) ALGORITMA GARIS - BRESENHAM
# --------------------------------------------------------------------------
def rnd(v):
    return int(math.floor(v + 0.5))


def plot(surf, x, y, color):
    """Gambar 1 piksel pada koordinat (x, y) dengan pemeriksaan batas kanvas."""
    if 0 <= x < W and 0 <= y < H:
        surf.set_at((x, y), color)


def bresenham_line(surf, p0, p1, color):
    x0, y0 = rnd(p0[0]), rnd(p0[1])
    x1, y1 = rnd(p1[0]), rnd(p1[1])
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        plot(surf, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def hspan(surf, x0, x1, y, color):
    """Isi satu baris piksel horizontal dari x0 ke x1 (dipakai untuk fill)."""
    if y < 0 or y >= H:
        return
    if x0 > x1:
        x0, x1 = x1, x0
    x0, x1 = max(0, x0), min(W - 1, x1)
    if x0 <= x1:
        surf.fill(color, (x0, y, x1 - x0 + 1, 1))


# --------------------------------------------------------------------------
# (c) LINGKARAN - MIDPOINT CIRCLE & POLIGON
# --------------------------------------------------------------------------
def midpoint_circle(surf, cx, cy, r, color, fill=False):
    cx, cy, r = rnd(cx), rnd(cy), max(1, rnd(r))
    x, y, d = 0, r, 1 - r
    while x <= y:
        if fill:
            hspan(surf, cx - x, cx + x, cy + y, color)
            hspan(surf, cx - x, cx + x, cy - y, color)
            hspan(surf, cx - y, cx + y, cy + x, color)
            hspan(surf, cx - y, cx + y, cy - x, color)
        else:
            for px, py in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                plot(surf, cx + px, cy + py, color)
        x += 1
        if d < 0:
            d += 2 * x + 1
        else:
            y -= 1
            d += 2 * (x - y) + 1


def draw_polygon(surf, pts, color):
    """Outline poligon: hubungkan titik-titik dengan garis Bresenham."""
    for i in range(len(pts)):
        bresenham_line(surf, pts[i], pts[(i + 1) % len(pts)], color)


def fill_polygon(surf, pts, color):
    """Isi poligon dengan algoritma scanline (titik potong sisi per baris)."""
    n = len(pts)
    y_min = max(0, int(math.ceil(min(p[1] for p in pts))))
    y_max = min(H - 1, int(math.floor(max(p[1] for p in pts))))
    for y in range(y_min, y_max + 1):
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if y0 == y1:
                continue
            if y0 <= y < y1 or y1 <= y < y0:
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hspan(surf, int(math.ceil(xs[i])), int(math.floor(xs[i + 1])), y, color)


# --------------------------------------------------------------------------
# UTILITAS WARNA & WAKTU (TIMELINE)
# --------------------------------------------------------------------------
def lerp(a, b, k):
    return a + (b - a) * k


def lerp_color(c0, c1, k):
    return tuple(int(lerp(c0[i], c1[i], k)) for i in range(3))


def day_phase(t):
    """u = posisi hari 0..1 (timeline), k = terang 0..1 (0 = fajar/petang)."""
    u = (t % DAY_LENGTH) / DAY_LENGTH
    return u, math.sin(math.pi * u)


# --------------------------------------------------------------------------
# (f) OBJEK-OBJEK SCENE - tiap fungsi menggambar satu objek/layer
# --------------------------------------------------------------------------
MOUNTAIN_FAR = [(140, HORIZON), (225, 62), (245, 72), (315, HORIZON)]
MOUNTAIN_MAIN = [(25, HORIZON), (80, 62), (105, 40), (128, 58), (190, HORIZON)]
HILL_LEFT = [(-10, HORIZON), (35, 90), (95, HORIZON)]
HILL_RIGHT = [(240, HORIZON), (300, 88), (340, HORIZON)]
SHORE_LEFT = [(0, 148), (38, 160), (66, H), (0, H)]
SHORE_RIGHT = [(W, 138), (292, 156), (255, H), (W, H)]


def water_colors(k):
    top = lerp_color((70, 60, 110), (60, 150, 205), k)
    bottom = lerp_color((25, 30, 70), (20, 80, 140), k)
    return top, bottom


def draw_sky(c, t):
    _, k = day_phase(t)
    top = lerp_color((35, 45, 105), (70, 140, 215), k)
    bottom = lerp_color((255, 140, 80), (195, 228, 250), k)
    for y in range(HORIZON):
        hspan(c, 0, W - 1, y, lerp_color(top, bottom, y / HORIZON))


def draw_sun(c, t):
    u, k = day_phase(t)
    # TRANSLASI: matahari bergerak busur dari kiri ke kanan
    cx = -15 + u * (W + 30)
    cy = 128 - 100 * math.sin(math.pi * u)
    radius = 11 * (1 + 0.06 * math.sin(3 * t))            # SCALING (denyut)
    core = lerp_color((255, 120, 60), (255, 225, 90), k)
    ray = lerp_color((255, 170, 90), (255, 240, 150), k)
    midpoint_circle(c, cx, cy, radius, core, fill=True)
    # ROTASI: 12 sinar berputar mengelilingi matahari
    spin = about(cx, cy, rotation(25 * t))
    for i in range(12):
        a = math.radians(i * 30)
        inner = (cx + (radius + 3) * math.cos(a), cy + (radius + 3) * math.sin(a))
        outer_len = radius + 8 + (3 if i % 2 == 0 else 0)
        outer = (cx + outer_len * math.cos(a), cy + outer_len * math.sin(a))
        p0, p1 = transform(spin, [inner, outer])
        bresenham_line(c, p0, p1, ray)


CLOUDS = [  # (x awal, y, kecepatan px/s, skala dasar, fase)
    (30, 28, 6.0, 1.0, 0.0),
    (170, 18, 4.0, 0.8, 1.7),
    (260, 44, 8.0, 1.2, 3.1),
]
CLOUD_SHAPE = [(-10, 3, 6), (0, -2, 9), (11, 0, 7), (19, 4, 5), (2, 5, 7), (-16, 6, 4)]


def draw_clouds(c, t):
    _, k = day_phase(t)
    color = lerp_color((255, 185, 160), (255, 255, 255), k)
    shade = lerp_color((215, 140, 130), (215, 230, 245), k)
    for x0, y, speed, base, phase in CLOUDS:
        x = (x0 + speed * t) % (W + 80) - 40                  # TRANSLASI (wrap)
        s = base * (1 + 0.08 * math.sin(1.2 * t + phase))     # SCALING (mengembang)
        m = compose(translation(x, y), scaling(s, s))
        centers = transform(m, [(dx, dy) for dx, dy, _ in CLOUD_SHAPE])
        for (cx, cy), (_, _, r) in zip(centers, CLOUD_SHAPE):
            midpoint_circle(c, cx, cy + 2, r * s, shade, fill=True)
        for (cx, cy), (_, _, r) in zip(centers, CLOUD_SHAPE):
            midpoint_circle(c, cx, cy, r * s, color, fill=True)


def draw_far_mountain(c, t):
    _, k = day_phase(t)
    col = lerp_color((70, 60, 110), (110, 140, 185), k)
    fill_polygon(c, MOUNTAIN_FAR, col)


def draw_main_mountain(c, t):
    _, k = day_phase(t)
    col = lerp_color((45, 50, 85), (65, 105, 95), k)
    edge = lerp_color((30, 30, 60), (45, 80, 75), k)
    fill_polygon(c, MOUNTAIN_MAIN, col)
    for i in range(len(MOUNTAIN_MAIN) - 1):       # garis punggung gunung (tanpa alas)
        bresenham_line(c, MOUNTAIN_MAIN[i], MOUNTAIN_MAIN[i + 1], edge)


def draw_hills(c, t):
    _, k = day_phase(t)
    col = lerp_color((30, 50, 60), (50, 135, 70), k)
    fill_polygon(c, HILL_LEFT, col)
    fill_polygon(c, HILL_RIGHT, col)


def draw_water(c, t):
    _, k = day_phase(t)
    top, bottom = water_colors(k)
    for y in range(HORIZON, H):
        hspan(c, 0, W - 1, y, lerp_color(top, bottom, (y - HORIZON) / (H - HORIZON)))


def draw_reflections(c, t):
    """REFLEKSI: bayangan gunung & bukit di air = cermin terhadap y = HORIZON,
    ditambah translasi kecil bergoyang agar terlihat seperti riak."""
    _, k = day_phase(t)
    top, _ = water_colors(k)
    m = compose(translation(1.5 * math.sin(2 * t), 0), reflection_horizontal(HORIZON))
    for poly, base in ((MOUNTAIN_FAR, lerp_color((70, 60, 110), (110, 140, 185), k)),
                       (MOUNTAIN_MAIN, lerp_color((45, 50, 85), (65, 105, 95), k)),
                       (HILL_LEFT, lerp_color((30, 50, 60), (50, 135, 70), k)),
                       (HILL_RIGHT, lerp_color((30, 50, 60), (50, 135, 70), k))):
        fill_polygon(c, transform(m, poly), lerp_color(base, top, 0.45))


def draw_shimmer(c, t):
    _, k = day_phase(t)
    col = lerp_color((150, 120, 150), (190, 230, 250), k)
    for i in range(14):
        y = HORIZON + 6 + i * 5
        x = (i * 47 + (12 + 4 * (i % 3)) * t) % (W + 20) - 10   # TRANSLASI
        length = 6 + (i % 3) * 3
        bresenham_line(c, (x, y), (x + length, y), col)


def draw_boat(c, t):
    span, speed = 220, 10
    cyc = (speed * t) % (2 * span)
    if cyc < span:
        x, face = 50 + cyc, 1
    else:
        x, face = 270 - (cyc - span), -1
    bob = 1.5 * math.sin(2.2 * t)
    rock = 4 * math.sin(2.2 * t + 1)
    # translasi + rotasi (oleng) + refleksi horizontal (saat berbalik arah)
    m = compose(translation(x, 142 + bob), rotation(rock), scaling(face, 1))
    hull = transform(m, [(-13, 0), (13, 0), (9, 7), (-9, 7)])
    sail = transform(m, [(1, -19), (1, -3), (12, -3)])
    mast = transform(m, [(0, 0), (0, -20)])
    flag = transform(m, [(0, -20), (6, -18), (0, -16)])
    fill_polygon(c, hull, (120, 72, 40))
    draw_polygon(c, hull, (70, 40, 20))
    fill_polygon(c, sail, (245, 240, 225))
    bresenham_line(c, mast[0], mast[1], (70, 40, 20))
    fill_polygon(c, flag, (220, 40, 40))


def draw_shore(c, t):
    _, k = day_phase(t)
    col = lerp_color((25, 40, 45), (35, 105, 55), k)
    fill_polygon(c, SHORE_LEFT, col)
    fill_polygon(c, SHORE_RIGHT, col)


def draw_palm(c, t):
    """Pohon kelapa di tepi kiri: pelepah berayun memakai ROTASI di titik pucuk."""
    top = (20, 130)
    bresenham_line(c, (14, 160), (17, 145), (95, 60, 35))
    bresenham_line(c, (17, 145), top, (95, 60, 35))
    sway = 6 * math.sin(1.8 * t)
    rot = about(top[0], top[1], rotation(sway))
    for ang in (-160, -125, -90, -55, -20, 15):
        a = math.radians(ang)
        mid = (top[0] + 7 * math.cos(a), top[1] + 7 * math.sin(a) - 1)
        tip = (top[0] + 15 * math.cos(a), top[1] + 15 * math.sin(a) + 4)
        p_mid, p_tip = transform(rot, [mid, tip])
        bresenham_line(c, top, p_mid, (40, 150, 60))
        bresenham_line(c, p_mid, p_tip, (40, 150, 60))


def draw_birds(c, t):
    """Sekawanan burung: TRANSLASI untuk terbang, ROTASI sayap untuk mengepak."""
    fx = (25 * t) % (W + 80) - 40
    fy = 30 + 8 * math.sin(0.8 * t)
    offsets = [(0, 0), (-13, 7), (-13, -7), (-26, 14)]
    for i, (ox, oy) in enumerate(offsets):
        bx, by = fx + ox, fy + oy + 1.5 * math.sin(2 * t + i)
        flap = 28 * math.sin(7 * t + i * 0.8)
        for side in (-1, 1):                         # -1 sayap kiri, 1 sayap kanan
            r1 = rotation(-side * flap)
            r2 = rotation(-side * flap * 1.8)
            mid = transform(r1, [(side * 5, 0)])[0]
            tip_vec = transform(r2, [(side * 4, 0)])[0]
            p_mid = (bx + mid[0], by + mid[1])
            p_tip = (p_mid[0] + tip_vec[0], p_mid[1] + tip_vec[1])
            bresenham_line(c, (bx, by), p_mid, (25, 25, 35))
            bresenham_line(c, p_mid, p_tip, (25, 25, 35))
        plot(c, rnd(bx), rnd(by), (25, 25, 35))


# --------------------------------------------------------------------------
# (g) LAYERING / Z-ORDER
# --------------------------------------------------------------------------
# Urutan gambar: z kecil digambar lebih dulu (di belakang), z besar di depan.
LAYERS = [
    (0, "langit", draw_sky),
    (1, "matahari", draw_sun),
    (2, "awan", draw_clouds),
    (3, "gunung jauh", draw_far_mountain),
    (4, "gunung utama", draw_main_mountain),
    (5, "bukit", draw_hills),
    (6, "air", draw_water),
    (7, "bayangan", draw_reflections),
    (8, "kilau air", draw_shimmer),
    (9, "perahu", draw_boat),
    (10, "tepi danau", draw_shore),
    (11, "pohon kelapa", draw_palm),
    (12, "burung", draw_birds),
]


def render_scene(canvas, t):
    """Gambar satu frame pada waktu t (detik) - urut berdasarkan z-order."""
    for _, _, draw in sorted(LAYERS, key=lambda layer: layer[0]):
        draw(canvas, t)


# --------------------------------------------------------------------------
# (e) LOOP ANIMASI - FRAME, FPS, TIMELINE
# --------------------------------------------------------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((W * SCALE, H * SCALE))
    pygame.display.set_caption("Sehari di Telaga Pegunungan - UTS Grafika Komputer")
    canvas = pygame.Surface((W, H))
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 22)

    fps, speed = FPS_DEFAULT, 1.0
    t, frame, paused, running = 0.0, 0, False, True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_UP:
                    fps = min(60, fps + 5)
                elif event.key == pygame.K_DOWN:
                    fps = max(5, fps - 5)
                elif event.key == pygame.K_RIGHT:
                    speed = min(4.0, speed + 0.25)
                elif event.key == pygame.K_LEFT:
                    speed = max(0.25, speed - 0.25)
                elif event.key == pygame.K_r:
                    t, frame = 0.0, 0

        if not paused:
            t += speed / fps          # timeline: waktu maju per frame
            frame += 1

        render_scene(canvas, t)
        pygame.transform.scale(canvas, screen.get_size(), screen)

        info = (f"FPS: {fps}  Speed: {speed:.2f}x  Frame: {frame}  "
                f"t: {t:5.1f}s  {'[PAUSE]' if paused else ''}")
        help_ = "SPASI pause | UP/DOWN FPS | LEFT/RIGHT speed | R reset | ESC keluar"
        for i, text in enumerate((info, help_)):
            label = font.render(text, True, (255, 255, 255), (0, 0, 0))
            screen.blit(label, (6, 6 + i * 20))

        pygame.display.flip()
        clock.tick(fps)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
