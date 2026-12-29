"""Genera el video explicativo (en inglés) con el entorno real: nada se escribe a mano.

    pip install playwright && playwright install chromium      # además necesita ffmpeg y jq
    python video/render.py grabar CARPETA           # con el perfil completo y el dashboard en vivo
    python video/render.py montar CARPETA SALIDA    # ya no necesita Docker
"""

import json
import multiprocessing
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
FPS = 30
ESCALA = 4 / 3  # diseño de 1920x1080 -> 2560x1440 píxeles
PROCESOS = 4
GRAFANA = f"http://localhost:{os.environ.get('GRAFANA_PORT', '3000')}/d/bigdata-negocio"


def abrir_navegador(p):
    return p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)


# --- Grabar -----------------------------------------------------------------


def ejecutar_comandos(escenas: list[dict], carpeta: Path) -> None:
    """Reemplaza cada comando de terminal por su salida real."""
    for paso in (paso for escena in escenas for paso in escena.get("terminal", [])):
        if paso.pop("skip_run", False):  # se muestra como instrucción, no como evidencia
            paso["lines"] = []
            continue
        if archivo := paso.pop("from_file", None):  # salida guardada al ejecutarlo antes
            salida, error = (carpeta / archivo).read_text(encoding="utf-8"), ""
        else:
            r = subprocess.run(paso["cmd"], shell=True, check=False, capture_output=True, text=True, cwd=AQUI.parent, timeout=90)
            salida, error = r.stdout, r.stderr
        paso["lines"] = salida.rstrip().split("\n")
        # Un mensaje de error nunca debe terminar en el video como si fuera el resultado.
        if paso.pop("expect") not in salida:
            raise SystemExit(f"Salida inesperada de: {paso['cmd']}\n{salida[-300:]}{error[-300:]}")


def grabar_panel(escenas: list[dict], carpeta: Path) -> None:
    """Fotografía el dashboard real mientras llegan las ventas."""
    with sync_playwright() as p:
        navegador = abrir_navegador(p)
        # Alto suficiente para todo el dashboard: Grafana solo dibuja lo que está a la vista.
        pagina = navegador.new_page(viewport={"width": 1600, "height": 1800}, device_scale_factor=1.5)
        pagina.goto(f"{GRAFANA}?kiosk&theme=dark&from=now-5m&to=now&refresh=5s&timezone=America/Santiago")
        pagina.get_by_text("Tx totales").first.wait_for(timeout=90_000)
        pagina.wait_for_timeout(8_000)
        for n, escena in enumerate(escenas):
            if not (vivo := escena.pop("live", None)):
                continue
            arriba, abajo = (pagina.get_by_text(vivo[k]).first.bounding_box()["y"] for k in ("from", "to"))
            escena["frames"] = []
            for i in range(vivo["frames"]):
                ruta = carpeta / f"panel{n}_{i:03d}.jpg"
                recorte = {"x": 0, "y": arriba - 8, "width": 1600, "height": abajo - arriba}
                pagina.screenshot(path=ruta, type="jpeg", quality=93, clip=recorte)
                escena["frames"].append(ruta.resolve().as_uri())
                time.sleep(vivo["every"])
            if pagina.get_by_text("No data").count() or pagina.get_by_text("Sin datos").count():
                raise SystemExit("Hay paneles sin datos: no se publica el video")
        navegador.close()


def grabar(carpeta: Path) -> None:
    escenas = json.loads((AQUI / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    grabar_panel(escenas, carpeta)
    ejecutar_comandos(escenas, carpeta)
    (carpeta / "grabacion.json").write_text(json.dumps(escenas, ensure_ascii=False), encoding="utf-8")


# --- Montar -----------------------------------------------------------------


def abrir_escenas(navegador, escenas):
    pagina = navegador.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=ESCALA)
    pagina.goto((AQUI / "player.html").as_uri())
    total = pagina.evaluate("data => build(data)", escenas)
    pagina.evaluate("() => Promise.all([...document.images].map(i => i.decode()))")
    return pagina, total


def dibujar_parte(args) -> None:
    escenas, carpeta, proceso = args
    with sync_playwright() as p:
        navegador = abrir_navegador(p)
        pagina, total = abrir_escenas(navegador, escenas)
        for cuadro in range(proceso, round(total * FPS), PROCESOS):
            pagina.evaluate("t => seek(t)", cuadro / FPS)
            pagina.screenshot(path=f"{carpeta}/{cuadro:05d}.jpg", type="jpeg", quality=95)
        navegador.close()


def revisar_diseno(escenas) -> None:
    """Falla si algo se sale del cuadro, en vez de publicar texto cortado."""
    with sync_playwright() as p:
        navegador = abrir_navegador(p)
        pagina, _ = abrir_escenas(navegador, escenas)
        malas = pagina.evaluate(
            """() => scenes.flatMap((s, i) => { seek(s.end - .5);
                const cap = s.root.querySelector('.caption')?.getBoundingClientRect().top ?? 1080;
                return [...s.root.children].filter(n => { const r = n.getBoundingClientRect();
                    return r.top < 20 || r.right > 1900 || (!n.matches('.caption') && r.bottom > cap - 10); })
                    .map(n => `escena ${i + 1}: ${n.className || n.tagName}`)
                    .concat(s.steps.some(x => x.at + (x.typed?.length ?? 0) / 32 + 1 > s.end - s.start) ? [`escena ${i + 1}: dura muy poco`] : []); })"""
        )
        navegador.close()
    if malas:
        raise SystemExit("Problemas de diseño:\n" + "\n".join(malas))


def montar(carpeta: Path, salida: str) -> None:
    escenas = json.loads((carpeta / "grabacion.json").read_text(encoding="utf-8"))
    revisar_diseno(escenas)
    cuadros = carpeta / "cuadros"
    cuadros.mkdir(exist_ok=True)
    with ProcessPoolExecutor(PROCESOS, mp_context=multiprocessing.get_context("spawn")) as grupo:
        list(grupo.map(dibujar_parte, [(escenas, str(cuadros), n) for n in range(PROCESOS)]))
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", f"{cuadros}/%05d.jpg", "-c:v", "libx264",
         "-preset", "slow", "-crf", "17", "-tune", "animation", "-pix_fmt", "yuv420p", "-movflags", "+faststart", salida],
        check=True,
    )


if __name__ == "__main__":
    if sys.argv[1] == "grabar":
        grabar(Path(sys.argv[2]))
    else:
        montar(Path(sys.argv[2]), sys.argv[3])
