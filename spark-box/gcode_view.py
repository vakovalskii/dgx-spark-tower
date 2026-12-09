"""G-code → самодостаточная HTML-страница с 3D-просмотром (three.js), слои и типы линий.
python gcode_view.py in.gcode out.html "Заголовок"
"""
import base64, re, struct, sys, json
from pathlib import Path

TYPES = ["Прочее", "Внешний периметр", "Периметр", "Заполнение", "Сплошное заполнение",
         "Верхний слой", "Мост", "Кайма", "Заполнение щелей", "Нависающий периметр"]
MAP = {"External perimeter": 1, "Perimeter": 2, "Internal infill": 3, "Solid infill": 4,
       "Top solid infill": 5, "Bridge infill": 6, "Skirt/Brim": 7, "Skirt": 7, "Brim": 7,
       "Gap fill": 8, "Overhang perimeter": 9}

def parse(path):
    x = y = z = e = 0.0
    rel_e = False
    typ = 0
    segs = []   # (layer_z, x0,y0,z0,x1,y1,z1,type)
    num = re.compile(r"([XYZEF])(-?[\d.]+)")
    for line in open(path, encoding="utf-8", errors="ignore"):
        if line.startswith(";TYPE:"):
            typ = MAP.get(line[6:].strip(), 0); continue
        if line.startswith("M83"): rel_e = True; continue
        if line.startswith("M82"): rel_e = False; continue
        if line.startswith("G92"):
            for k, v in num.findall(line):
                if k == "E": e = float(v)
            continue
        if not (line.startswith("G1 ") or line.startswith("G0 ") or line.startswith("G1\t")): continue
        code = line.split(";", 1)[0]
        d = dict(num.findall(code))
        nx = float(d.get("X", x)); ny = float(d.get("Y", y)); nz = float(d.get("Z", z))
        extr = False
        if "E" in d:
            ne = float(d["E"])
            de = ne if rel_e else ne - e
            e = e + ne if rel_e else ne
            extr = de > 0 and ("X" in d or "Y" in d)
        if extr:
            segs.append((x, y, z, nx, ny, nz, typ))
        x, y, z = nx, ny, nz
    return segs

def main():
    src, dst, title = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "G-code"
    segs = parse(src)
    zs = sorted({round(s[2], 3) for s in segs})
    zi = {z: i for i, z in enumerate(zs)}
    segs.sort(key=lambda s: zi[round(s[2], 3)])  # уже по порядку печати, но на всякий
    layer_end = [0] * len(zs)
    buf = bytearray()
    tbuf = bytearray()
    for n, s in enumerate(segs):
        layer_end[zi[round(s[2], 3)]] = n + 1
        buf += struct.pack("<6h", *(int(round(v * 50)) for v in s[:6]))  # 0.02 мм
        tbuf.append(s[6])
    for i in range(1, len(layer_end)):
        layer_end[i] = max(layer_end[i], layer_end[i - 1])
    tpl = Path(__file__).with_name("gcode_view.html.tpl").read_text()
    html = (tpl.replace("__TITLE__", title)
               .replace("__SEG__", base64.b64encode(bytes(buf)).decode())
               .replace("__TYP__", base64.b64encode(bytes(tbuf)).decode())
               .replace("__META__", json.dumps({"layers": zs, "ends": layer_end, "types": TYPES})))
    Path(dst).write_text(html)
    print(f"{len(segs)} отрезков, {len(zs)} слоёв, {len(html)//1024} KB")

main()
