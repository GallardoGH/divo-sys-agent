"""Biblioteca de animaciones propia (forro del panel): master en DATA_DIR/arts.json.

Fase 4 (03-12): clonar desde moods del engine (wx_ -> editable), importar GIF (Pillow),
exportar GIF. Formato interno: hex = 1536 chars (256 px RRGGBB).

Cada arte: {name, frames:[{hex: 1536 chars (256 px RGB), delay: ms}], notes}
Se usa por el canal `frames` (stream 0x49, sin tocar la memoria del EVO) y lo gestiona
la pestaia "Animaciones" del panel. La memoria del EVO (disenos de la app Divoom) NO se
puede listar: el protocolo es de escritura; aqui solo vive lo nuestro.
"""
import json
import re
import threading

from .config import DATA_DIR

MAX_FRAMES = 32
NAME_RE = re.compile(r"^[A-Za-z0-9_\- ]{1,24}$")
_LOCK = threading.Lock()


def path():
    return DATA_DIR / "arts.json"


def load():
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def save(items):
    path().parent.mkdir(parents=True, exist_ok=True)
    tmp = path().with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path())


def catalog():
    """Para /api/meta: resumen ligero (previsualiza el primer frame)."""
    out = []
    for it in load():
        fr = it.get("frames") or []
        out.append({"name": it["name"], "frames": len(fr), "delay": fr[0]["delay"] if fr else 300,
                    "first": fr[0]["hex"] if fr else "", "notes": it.get("notes", "")})
    return out


def get(name):
    for it in load():
        if it["name"] == name:
            return it
    return None


def clean_frames(frames):
    if not isinstance(frames, list) or not 1 <= len(frames) <= MAX_FRAMES:
        raise ValueError(f"entre 1 y {MAX_FRAMES} frames")
    out = []
    for f in frames:
        if not isinstance(f, dict):
            raise ValueError("frame sin hex/delay")
        hx = str(f.get("hex", ""))
        if len(hx) != 1536 or re.search(r"[^0-9a-fA-F]", hx):
            raise ValueError("hex debe ser 1536 caracteres (256 px RGB)")
        delay = max(50, min(5000, int(f.get("delay", 300))))
        out.append({"hex": hx.lower(), "delay": delay})
    return out


def put(name, frames, notes=""):
    name = str(name).strip()
    if not NAME_RE.match(name):
        raise ValueError("nombre: 1-24 letras, numeros, espacio, _ o -")
    frames = clean_frames(frames)
    with _LOCK:
        items = load()
        item = {"name": name, "frames": frames, "notes": str(notes or "")[:120]}
        for i, it in enumerate(items):
            if it["name"] == name:
                items[i] = item
                break
        else:
            items.append(item)
        save(items)
    return item


def remove(name):
    with _LOCK:
        items = load()
        keep = [it for it in items if it["name"] != name]
        if len(keep) == len(items):
            return False
        save(keep)
    return True


def px_to_hex(px):
    """256 tuples (r,g,b) -> 1536 chars hex."""
    out = []
    for r, g, b in px:
        out.append("%02x%02x%02x" % (int(r) & 255, int(g) & 255, int(b) & 255))
    return "".join(out)


def from_mood(mood, new_name=None):
    """Clona una cara del engine (p.ej. wx_lluvia) a la biblioteca editable."""
    from . import faces
    if mood not in faces.FACES:
        raise ValueError(f"mood desconocido {mood!r}")
    frames = [{"hex": px_to_hex(px), "delay": max(50, min(5000, int(d)))} for px, d in faces.FACES[mood]]
    return put(new_name or mood, frames, notes=f"clon de {mood}")


def import_gif(name, raw, notes=""):
    """Convierte bytes de un GIF/imagen animada a frames 16x16 (nearest, RGB)."""
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(raw))
    frames = []
    try:
        while True:
            rgb = im.convert("RGB").resize((16, 16), Image.NEAREST)
            px = list(rgb.getdata())
            if len(px) != 256:
                raise ValueError("imagen sin 256 px tras redimensionar")
            delay = int(im.info.get("duration") or 300)
            frames.append({"hex": px_to_hex(px), "delay": max(50, min(5000, delay))})
            if len(frames) >= MAX_FRAMES:
                break
            im.seek(im.tell() + 1)
    except EOFError:
        pass
    if not frames:
        raise ValueError("el fichero no tiene frames legibles")
    return put(name, frames, notes=notes or "importado")


def export_gif_b64(name):
    """Devuelve (filename, b64) del GIF de una arte de la biblioteca."""
    import base64
    import io
    from PIL import Image
    it = get(name)
    if not it:
        raise ValueError("no existe")
    imgs = []
    durations = []
    for fr in it["frames"]:
        hx = fr["hex"]
        px = [(int(hx[i:i+2], 16), int(hx[i+2:i+4], 16), int(hx[i+4:i+6], 16)) for i in range(0, 1536, 6)]
        imgs.append(Image.new("RGB", (16, 16)))
        imgs[-1].putdata(px)
        durations.append(fr["delay"])
    buf = io.BytesIO()
    imgs[0].save(buf, format="GIF", save_all=True, append_images=imgs[1:],
                 duration=durations, loop=0, disposal=2)
    return f"{name}.gif", base64.b64encode(buf.getvalue()).decode()
