"""Собирает out/spark-box.html: 3D-сборка коробки с встроенными STL (без сервера)."""
import base64
from pathlib import Path
import spark_box as sb

out = Path(__file__).with_name("out")
def b64(n):
    return base64.b64encode((out / n).read_bytes()).decode()

P = dict(W=sb.W, D=sb.D, H=sb.H, T=sb.T, FLOOR=sb.FLOOR, RAIL=sb.RAIL, CLR=sb.CLR_SIDE,
         SPW=sb.SP_W, SPD=sb.SP_D, SPH=sb.SP_H, FD=sb.PLATE + sb.SHROUD, FAN=sb.FAN,
         FANHOLE=sb.FAN_HOLE, PITCH=sb.FAN_PITCH, LUGY=sb.LUG_Y, LUGOUT=sb.LUG_OUT, LUGH=sb.LUG_H,
         PINH=sb.PIN_H, HOLEH=sb.HOLE_H)

html = (Path(__file__).with_name("viewer.html.tpl").read_text()
        .replace("__PARAMS__", __import__("json").dumps(P))
        .replace("__MODULE__", b64("module.stl"))
        .replace("__FRAME__", b64("fanframe_asm.stl"))
        .replace("__CAP__", b64("cap.stl")))
(out / "spark-box.html").write_text(html)
print("ok", len(html) // 1024, "KB")
