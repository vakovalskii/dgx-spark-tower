"""Коробка-колонна для 4× NVIDIA DGX Spark под стол Kobra 2 (220×220×250).

Детали (все влезают на стол):
  module.stl    ×4  U-образный модуль под один Spark, ставятся друг на друга на штырях
  fanframe.stl  ×2  передняя рамка-дефлектор под 120-мм кулер, каждая закрывает 2 модуля
  cap.stl       ×1  крышка сверху
Оси: X ширина, Y глубина (y=0 перед, где кулеры), Z вверх.
Запуск: .venv/bin/python spark_box.py  → out/*.stl, out/assembly.stl, out/preview.png
"""
from pathlib import Path
from build123d import Box, Cylinder, Pos, Rot, Align, export_stl, Compound, RegularPolygon, extrude, Plane, Polygon

MIN = (Align.MIN, Align.MIN, Align.MIN)

# --- Spark (Founders Edition: 150 × 150 × 50.5 мм) ---
SP_W, SP_D, SP_H = 150.0, 150.0, 50.5
CLR_SIDE = 1.5          # зазор по бокам
# --- модуль ---
T = 8.0                 # толщина боковых стенок (в них штыри и винты)
FLOOR = 4.0             # дно (v3: было 3, прогибалось)
RAIL = 3.0              # высота рельсов под Spark (воздух снизу)
BRIDGE = 12.0           # v3: поперечные перемычки в прорезях дна
W_IN = SP_W + 2 * CLR_SIDE
W = W_IN + 2 * T        # 169
STOP = 4.0              # задние упоры
D = SP_D + STOP + 1.0   # 155
H = 70.0                # шаг блока: над Spark 13.5 мм воздуха; 2 блока = 140 мм = один кулер 140
PIN_D, PIN_H = 4.5, 4.0
HOLE_D, HOLE_H = 5.0, 5.0
SCREW_PILOT = 2.8       # под M3 саморез / винт в пластик
# --- кулер 120 ---
FAN = 140.0
FAN_HOLE = 134.0
FAN_PITCH = 124.5
FAN_SCREW = 4.4
SHROUD = 25.0           # отступ кулера от решётки Spark
PLATE = 3.0

# --- ушки под стяжки (стяжка до 4.8 мм шириной) ---
LUG_OUT = 7.0           # насколько ушко выступает из боковины
LUG_W = 14.0            # ширина ушка вдоль глубины
LUG_H = 12.0
EYE_X, EYE_Y = 2.4, 5.6 # окно под стяжку
LUG_Y = [35.0, D - 35.0]

# --- рёбра-косынки снаружи у основания стенок ---
GUSSET_OUT = 10.0       # вылет у дна
GUSSET_H = 36.0         # высота по стенке
GUSSET_T = 5.0          # толщина ребра
GUSSET_STEPS = 24       # ступеньки 1.5 мм ≈ слои, печатается без поддержек (нависание < 45°)
GUSSET_Y = [12.0, D - 12.0]   # v4: среднее ребро убрано, там соты
TOP_GUSSETS = True     # v3: рёбра и сверху стенки, чтобы на стыке блоков сходились
DUCT = True            # v4: рассекатель и скосы в рамке кулера — воздух не идёт мимо Spark по щелям
THIN = 4.0             # v5: стенка 4 мм между полосами: снаружи выбрана ниша, по краям остаётся рамка 8 мм (штыри, ушки, винты рамки кулера)
RIM_Y, RIM_Z = 18.0, 12.0  # ширина рамки спереди/сзади и сверху/снизу
HEX = True             # v4: соты в боковинах и в дне вместо сплошных стенок и прорезей. Легче, быстрее, понятнее глазу
HEX_F = 22.0           # сота в дне, под ключ (между параллельными гранями)
HEX_WALL_F = 34.0      # сота в боковине: 3 штуки в ряд, по вершинам 39 мм (полоса 15..55 между ушками)
HEX_T = 4.0            # перемычка между сотами

PIN_XY = [(T / 2, 25), (T / 2, D - 25), (W - T / 2, 25), (W - T / 2, D - 25)]
SCREW_Z = [15.0, 55.0]


def module():
    m = Box(W, D, H, align=MIN)
    m -= Pos(T, -1, FLOOR) * Box(W_IN, D + 2, H, align=MIN)
    # рельсы под Spark
    rail_w = 12.0
    for x in (T + 20, W - T - 20 - rail_w):
        m += Pos(x, 6, FLOOR) * Box(rail_w, D - 12, RAIL, align=MIN)
    # вентиляция в дне: продольные прорези между рельсами и по краям
    rails = [(T + 20, T + 32), (W - T - 32, W - T - 20)]
    x = T + 6
    while not HEX and x + 8 <= W - T - 6:
        if not any(x < b + 2 and x + 8 > a - 2 for a, b in rails):
            # v3: прорезь разбита на 3 части двумя поперечными перемычками BRIDGE мм —
            # иначе поперёк дно держится только на полосах спереди и сзади и прогибается
            seg = (D - 36 - 2 * BRIDGE) / 3
            for k in range(3):
                m -= Pos(x, 18 + k * (seg + BRIDGE), -1) * Box(8, seg, FLOOR + 2, align=MIN)
        x += 13
    # задние упоры по углам (центр задней стенки свободен под порты)
    for xs in (T, W - T - 12):
        m += Pos(xs, D - STOP, FLOOR) * Box(12, STOP, RAIL + 10, align=MIN)
    # штыри сверху стенок и гнёзда снизу
    for px, py in PIN_XY:
        m += Pos(px, py, H) * Cylinder(PIN_D / 2, PIN_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        m -= Pos(px, py, -0.01) * Cylinder(HOLE_D / 2, HOLE_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # ушки под стяжки на внешних боковинах: снизу и сверху, одно над другим.
    # Стяжка проходит вертикально через ушко верхнего края нижнего блока и
    # ушко нижнего края верхнего блока и затягивается вокруг обоих.
    for side in (0, 1):
        for ly in LUG_Y:
            for top in (False, True):
                z0 = H - LUG_H if top else 0
                x0 = -LUG_OUT if side == 0 else W
                lug = Pos(x0, ly - LUG_W / 2, z0) * Box(LUG_OUT, LUG_W, LUG_H, align=MIN)
                if top:
                    # фаска 45° снизу, чтобы печаталось без поддержек
                    cx = x0 if side == 0 else x0 + LUG_OUT
                    lug -= Pos(cx, ly, z0) * Rot(0, 45, 0) * Box(LUG_OUT * 1.42, LUG_W + 2, LUG_OUT * 1.42, align=(Align.CENTER, Align.CENTER, Align.CENTER))
                ex = x0 + (LUG_OUT - EYE_X) / 2 - (0.8 if side == 0 else -0.8)
                lug -= Pos(ex, ly - EYE_Y / 2, z0 - 1) * Box(EYE_X, EYE_Y, LUG_H + 2, align=MIN)
                m += lug
    # треугольные рёбра снаружи у основания стенок: утолщают корень стенки,
    # где она может отогнуться от дна. Внутри места нет (зазор до Spark 1.5 мм).
    for side in (0, 1):
        for gy in GUSSET_Y:
            for k in range(GUSSET_STEPS):
                # ступенчатое приближение треугольника: ниже — шире
                z0 = k * GUSSET_H / GUSSET_STEPS
                w = GUSSET_OUT * (1 - k / GUSSET_STEPS)
                x0 = -w if side == 0 else W
                m += Pos(x0, gy - GUSSET_T / 2, z0) * Box(w, GUSSET_T, GUSSET_H / GUSSET_STEPS + 0.01, align=MIN)
                # v3: такое же ребро сверху стенки, зеркально (выше — шире). На стыке верхнее ребро нижнего блока
                # и нижнее ребро верхнего сходятся в ромб — стенки усилены через стык. Нависание ~16° от вертикали,
                # печатается без поддержек.
                if TOP_GUSSETS:
                    zt = H - (k + 1) * GUSSET_H / GUSSET_STEPS
                    m += Pos(x0, gy - GUSSET_T / 2, zt) * Box(w, GUSSET_T, GUSSET_H / GUSSET_STEPS + 0.01, align=MIN)
    # фаска во внутреннем углу стенка/дно ниже уровня Spark (там, где он не мешает)
    for xs in (T, W - T):
        m += Pos(xs, D / 2, FLOOR) * Rot(0, 45, 0) * Box(2.0, D - 2, 2.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    if THIN:
        for xs in (-0.01, W - (T - THIN)):
            m -= Pos(xs, RIM_Y, RIM_Z) * Box(T - THIN + 0.01, D - 2 * RIM_Y, H - 2 * RIM_Z, align=MIN)
    if HEX:
        r = HEX_F / 3 ** 0.5                       # радиус по вершинам
        # боковины: один ряд крупных сот вершиной вверх (грани 60° — без поддержек), в полосе между ушками
        rw = HEX_WALL_F / 3 ** 0.5
        pw = HEX_WALL_F + HEX_T
        for xs in (0, W - T):
            for k in (-1, 0, 1):
                m -= Pos(xs - 1, D / 2 + k * pw, H / 2) * Rot(0, 90, 0) * extrude(RegularPolygon(rw, 6), T + 2)
        # дно: соты, кроме полос под рельсами и рамки по краю
        R = r + HEX_T / 3 ** 0.5
        dx, dy = 1.5 * R, HEX_F + HEX_T
        j = 0
        x = T + 5 + r
        while x + r <= W - T - 5:
            y = 8 + HEX_F / 2 + (dy / 2 if j % 2 else 0)
            while y + HEX_F / 2 <= D - 8:
                if not any(x + r > a - 2 and x - r < b + 2 for a, b in rails):
                    m -= Pos(x, y, -1) * Rot(0, 0, 0) * extrude(RegularPolygon(r * 1.0, 6), FLOOR + 2)
                y += dy
            x += dx; j += 1
    # отверстия под винты рамки кулера в торцах стенок (спереди и сзади)
    for px in (T / 2, W - T / 2):
        for z in SCREW_Z:
            for y0 in (-0.01, D - 14 + 0.01):
                m -= Pos(px, y0, z) * Rot(-90, 0, 0) * Cylinder(SCREW_PILOT / 2, 14, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return m


def fanframe():
    depth = PLATE + SHROUD
    hgt = 2 * H
    f = Box(W, depth, hgt, align=MIN)
    f -= Pos(T, PLATE, 2) * Box(W_IN, depth, hgt - 4, align=MIN)
    cx, cz = W / 2, hgt / 2
    if DUCT:
        # v4: воздух только через Spark. Щели над и под Spark закрыты:
        # клин за ступицей кулера (между блоками) и скосы сверху/снизу рамки. Грани клина ~18° от оси печати.
        sp_lo, sp_hi = FLOOR + RAIL, FLOOR + RAIL + SP_H           # Spark в нижнем блоке рамки
        mid_lo, mid_hi = sp_hi + 0.5, H + FLOOR - 0.5               # щель над нижним Spark до дна верхнего блока; щель 3 мм под Spark открыта — обдув рельсов и днища
        tip = 3.0
        for (z_lo, z_hi, mode) in ((mid_lo, mid_hi, 'mid'), (H + sp_hi + 0.5, hgt - 2, 'down')):
            zc = (z_lo + z_hi) / 2
            if mode == 'mid':
                prof = [(PLATE, zc - tip / 2), (PLATE, zc + tip / 2), (depth, z_hi), (depth, z_lo)]
            elif mode == 'up':
                prof = [(PLATE, z_lo), (PLATE, z_lo + tip), (depth, z_hi), (depth, z_lo)]
            else:
                prof = [(PLATE, z_hi - tip), (PLATE, z_hi), (depth, z_hi), (depth, z_lo)]
            f += extrude(Plane.YZ.offset(T + W_IN) * Polygon(*prof, align=None), amount=W_IN)  # полигон выдавливается в −X
    f -= Pos(cx, -1, cz) * Rot(-90, 0, 0) * Cylinder(FAN_HOLE / 2, PLATE + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for dx in (-FAN_PITCH / 2, FAN_PITCH / 2):
        for dz in (-FAN_PITCH / 2, FAN_PITCH / 2):
            f -= Pos(cx + dx, -1, cz + dz) * Rot(-90, 0, 0) * Cylinder(FAN_SCREW / 2, PLATE + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # сквозные отверстия M3 в боковинах + потай под головку спереди
    for px in (T / 2, W - T / 2):
        for z in SCREW_Z + [z + H for z in SCREW_Z]:
            f -= Pos(px, -1, z) * Rot(-90, 0, 0) * Cylinder(3.4 / 2, depth + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
            f -= Pos(px, -1, z) * Rot(-90, 0, 0) * Cylinder(6.2 / 2, 4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return f


def cap():
    t = 6.0
    c = Box(W, D, t, align=MIN)
    for px, py in PIN_XY:
        c -= Pos(px, py, -0.01) * Cylinder(HOLE_D / 2, HOLE_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    x = T + 6
    while x + 8 <= W - T - 6:
        c -= Pos(x, 18, -1) * Box(8, D - 36, t + 2, align=MIN)
        x += 13
    return c


def main():
    out = Path(__file__).with_name("out")
    out.mkdir(exist_ok=True)
    mod, fr, cp = module(), fanframe(), cap()
    export_stl(mod, str(out / "module.stl"))
    # рамку кладём передней пластиной на стол
    export_stl(Rot(90, 0, 0) * fr, str(out / "fanframe.stl"))
    export_stl(cp, str(out / "cap.stl"))
    export_stl(fr, str(out / "fanframe_asm.stl"))  # в осях сборки, для 3D-страницы
    depth = PLATE + SHROUD
    parts = [Pos(0, 0, i * H) * mod for i in range(4)]
    parts += [Pos(0, -depth, i * 2 * H) * fr for i in range(2)]
    parts += [Pos(0, 0, 4 * H + PIN_H - HOLE_H + 1) * cp]
    # Spark-болванки для картинки
    sparks = [Pos(T + CLR_SIDE, 1, i * H + FLOOR + RAIL) * Box(SP_W, SP_D, SP_H, align=MIN) for i in range(4)]
    export_stl(Compound(parts), str(out / "assembly.stl"))
    export_stl(Compound(sparks), str(out / "sparks.stl"))
    for n, p in (("module", mod), ("fanframe", fr), ("cap", cp)):
        bb = p.bounding_box()
        print(f"{n:9s} {bb.size.X:.0f} × {bb.size.Y:.0f} × {bb.size.Z:.0f} мм, объём {p.volume/1000:.0f} см³")
    bb = Compound(parts).bounding_box()
    print(f"сборка    {bb.size.X:.0f} × {bb.size.Y:.0f} × {bb.size.Z:.0f} мм")


if __name__ == "__main__":
    main()
