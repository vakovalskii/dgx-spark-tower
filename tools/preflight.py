#!/usr/bin/env python3
"""Проверка G-code перед печатью на Kobra 2.

  preflight.py <файл.gcode> [--mesh mesh.txt] [--png out.png]

Ищет, где реально ляжет пластик (первый слой и вся деталь), сверяет со столом
и с областью, которую меряет LeviQ. Рисует контур первого слоя на карте высот.
Код выхода 0 = можно печатать, 1 = нельзя, 2 = можно, но с предупреждением.

Цифры стола (из исходников Anycubic Kobra2, Configuration.h, и M851 принтера):
  стол по прошивке 220x220, лист ~230x230; сопло X -7..224, Y -10..222;
  датчик смещён X+24 Y+13.35, отступ замера 10 мм → сетка X 17..210, Y 10..210.
Если в mesh.txt есть строка 'area x0 x1 y0 y1' — берётся она (реальные точки из лога G29).
"""
import re, sys, argparse

BED = (0.0, 220.0, 0.0, 220.0)
MESH_AREA = (18.2, 220.0, 12.35, 220.0)  # реальные точки G29 этой прошивки (лог 30.11)
EDGE_WARN = 3.0     # мм: сколько можно вылезти за сетку без тревоги (экстраполяция)
EDGE_BAD = 10.0    # мм: дальше — не печатаем (блок 3 прошёл с 9 мм слева, где стол ровный)


def parse(path):
    x = y = z = e = 0.0
    rel_e = False
    first_z = None
    l1 = []          # отрезки первого слоя
    allx, ally = [], []
    l1_min = [1e9, 1e9]; l1_max = [-1e9, -1e9]
    layer = 0        # 0 = стартовый код (линия прочистки), 1 = первый слой детали
    purge = [1e9, -1e9, 1e9, -1e9]
    with open(path, encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.startswith(';LAYER_CHANGE'):
                layer += 1
                continue
            s = line.split(';', 1)[0].strip()
            if not s:
                continue
            if s.startswith('M83'): rel_e = True; continue
            if s.startswith('M82'): rel_e = False; continue
            if s.startswith('G92'):
                m = re.search(r'E(-?[\d.]+)', s)
                if m: e = float(m.group(1))
                continue
            if not (s.startswith('G1') or s.startswith('G0')):
                continue
            nx, ny, nz, ne = x, y, z, None
            for k, v in re.findall(r'([XYZE])(-?[\d.]+)', s):
                v = float(v)
                if k == 'X': nx = v
                elif k == 'Y': ny = v
                elif k == 'Z': nz = v
                else: ne = v
            extr = False
            if ne is not None:
                de = ne if rel_e else ne - e
                if not rel_e: e = ne
                extr = de > 0 and (nx != x or ny != y)
            if extr and layer == 0:
                purge = [min(purge[0], x, nx), max(purge[1], x, nx), min(purge[2], y, ny), max(purge[3], y, ny)]
            elif extr:
                if first_z is None:
                    first_z = nz
                if layer == 1:
                    l1.append((x, y, nx, ny))
                    for px, py in ((x, y), (nx, ny)):
                        l1_min[0] = min(l1_min[0], px); l1_min[1] = min(l1_min[1], py)
                        l1_max[0] = max(l1_max[0], px); l1_max[1] = max(l1_max[1], py)
                allx += [x, nx]; ally += [y, ny]
            x, y, z = nx, ny, nz
    return dict(first_z=first_z, l1=l1, l1_box=(l1_min[0], l1_max[0], l1_min[1], l1_max[1]),
                all_box=(min(allx), max(allx), min(ally), max(ally)), purge=purge)


def load_mesh(path):
    grid, area = [], None
    for line in open(path, encoding='utf-8'):
        m = re.match(r'\s*area\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', line)
        if m: area = tuple(map(float, m.groups())); continue
        nums = re.findall(r'[+-]\d+\.\d+', line)
        if len(nums) >= 3: grid.append([float(n) for n in nums])
    return grid, area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('gcode'); ap.add_argument('--mesh'); ap.add_argument('--png')
    a = ap.parse_args()
    g = parse(a.gcode)
    grid, area = (load_mesh(a.mesh) if a.mesh else ([], None))
    mx0, mx1, my0, my1 = area or MESH_AREA
    bx0, bx1, by0, by1 = g['l1_box']
    ax0, ax1, ay0, ay1 = g['all_box']
    verdict = 0; msgs = []
    print(f'файл: {a.gcode}')
    print(f'первый слой Z{g["first_z"]}: X {bx0:.1f}..{bx1:.1f}, Y {by0:.1f}..{by1:.1f} (ширина {bx1-bx0:.0f} x {by1-by0:.0f} мм)')
    if g['purge'][0] < 1e8:
        p = g['purge']; print(f'линия прочистки (старт): X {p[0]:.1f}..{p[1]:.1f}, Y {p[2]:.1f}..{p[3]:.1f}')
    print(f'вся деталь:            X {ax0:.1f}..{ax1:.1f}, Y {ay0:.1f}..{ay1:.1f}')
    print(f'стол 0..220 x 0..220, сетка LeviQ X {mx0:g}..{mx1:g}, Y {my0:g}..{my1:g}')
    # стол
    for name, v, lim, sign in (('лево', ax0, BED[0], -1), ('право', ax1, BED[1], 1), ('перед', ay0, BED[2], -1), ('зад', ay1, BED[3], 1)):
        over = (v - lim) * sign
        if over > 0.01:
            msgs.append(f'НЕЛЬЗЯ: {name} за краем стола на {over:.1f} мм'); verdict = 1
    # сетка, только первый слой (там важна высота)
    for name, v, lim, sign in (('лево', bx0, mx0, -1), ('право', bx1, mx1, 1), ('перед', by0, my0, -1), ('зад', by1, my1, 1)):
        over = (v - lim) * sign
        if over > EDGE_BAD:
            msgs.append(f'НЕЛЬЗЯ: {name} первого слоя за сеткой на {over:.1f} мм (высота там угадывается)'); verdict = 1
        elif over > EDGE_WARN:
            msgs.append(f'внимание: {name} первого слоя за сеткой на {over:.1f} мм'); verdict = verdict or 2
    if grid:
        flat = [v for r in grid for v in r]
        print(f'сетка: перепад {min(flat):+.3f}..{max(flat):+.3f} = {max(flat)-min(flat):.2f} мм')
        if max(flat) - min(flat) > 0.4:
            msgs.append(f'внимание: перекос стола {max(flat)-min(flat):.2f} мм (> 0.4)'); verdict = verdict or 2
    # центр для симметрии относительно сетки
    cx = (bx0 + bx1) / 2; best = (mx0 + mx1) / 2
    print(f'центр первого слоя X {cx:.1f}; по середине сетки было бы X {best:.1f} (сдвиг {best-cx:+.1f})')
    for m in msgs: print(m)
    print({0: 'ИТОГ: можно печатать', 1: 'ИТОГ: НЕ ПЕЧАТАТЬ', 2: 'ИТОГ: можно, но см. внимание'}[verdict])
    if a.png:
        draw(a.png, g, grid, (mx0, mx1, my0, my1), verdict)
    sys.exit(verdict)


def draw(out, g, grid, area, verdict):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    import numpy as np
    fig, ax = plt.subplots(figsize=(7, 7), dpi=110)
    mx0, mx1, my0, my1 = area
    if grid:
        G = np.array(grid)
        # строки M420 V идут по Y, столбцы по X; строка 0 = передний край (Y мин)
        im = ax.imshow(G, origin='lower', extent=(mx0, mx1, my0, my1), cmap='coolwarm', alpha=.75,
                       vmin=-max(abs(G.min()), abs(G.max())), vmax=max(abs(G.min()), abs(G.max())))
        fig.colorbar(im, ax=ax, shrink=.7, label='высота стола, мм')
        n = G.shape[0]
        for i, yv in enumerate(np.linspace(my0, my1, n)):
            for j, xv in enumerate(np.linspace(mx0, mx1, G.shape[1])):
                ax.text(xv, yv, f'{G[i, j]:+.2f}', ha='center', va='center', fontsize=7)
    ax.add_patch(plt.Rectangle((0, 0), 220, 220, fill=False, lw=2, ec='k', label='стол 220'))
    ax.add_patch(plt.Rectangle((-5, -5), 230, 230, fill=False, lw=1, ls=':', ec='gray', label='лист 230'))
    ax.add_patch(plt.Rectangle((mx0, my0), mx1 - mx0, my1 - my0, fill=False, lw=1.5, ls='--', ec='b', label='сетка LeviQ'))
    ax.add_collection(LineCollection([((a, b), (c, d)) for a, b, c, d in g['l1'][::3]], colors='darkred', lw=.4))
    ax.set_xlim(-10, 235); ax.set_ylim(-10, 235); ax.set_aspect('equal')
    ax.set_xlabel('X, мм (лево → право)'); ax.set_ylabel('Y, мм (перед → зад)')
    ax.set_title(['можно печатать', 'НЕ ПЕЧАТАТЬ', 'можно, но внимание'][verdict] + ' — первый слой на столе')
    ax.legend(loc='upper left', fontsize=7)
    fig.tight_layout(); fig.savefig(out)


if __name__ == '__main__':
    main()
