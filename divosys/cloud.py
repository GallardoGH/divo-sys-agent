"""Puente con la nube Divoom (usa servoom en tools/servoom, clon local Apache-2.0).

- credenciales: /api/divoom op=auth guarda email + md5(password) en
  tools/servoom/python/credentials.py (git-ignorado por servoom; 0600 en unix;
  NUNCA la contrasena en claro, solo su hash; nunca a git ni a logs).
- search: listado anonimo de la galeria (sin cuenta).
- fetch: descarga un diseno por GalleryId (pide login) y lo mete en la biblioteca
  del panel (arts) listo para ver, editar y enviar al EVO.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

_CANDS = [
    Path(__file__).resolve().parent.parent.parent / "divo-cloud.py",          # checkout junto al paquete
    Path.home() / ".openclaw/workspace/tools/divo-cloud.py",                 # desplegado estándar del workspace
    Path("/workspace/tools/divo-cloud.py"),                                   # arranque desde repo clonado
]


def _bridge():
    env = __import__("os").environ.get("DIVO_CLOUD_BRIDGE")
    if env and Path(env).is_file():
        return Path(env)
    for c in _CANDS:
        if c.is_file():
            return c
    raise ValueError("no encuentro divo-cloud.py (esperado en workspace/tools)")


def _creds_path():
    b = _bridge().parent
    return b / "servoom" / "python" / "credentials.py"


def auth(email: str, password: str):
    email = str(email or "").strip()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        raise ValueError("email invalido")
    if not password or len(password) < 4:
        raise ValueError("password demasiado corto")
    md5 = hashlib.md5(password.encode("utf-8")).hexdigest()
    creds = _creds_path()
    creds.write_text(
        "# generado por divo-sys-agent (login Divoom); NO subir a git\n"
        f"CONFIG_EMAIL = {email!r}\n"
        f"CONFIG_MD5_PASSWORD = {md5!r}\n",
        encoding="utf-8",
    )
    r = _run(["login"], timeout=60)  # login real contra la nube: si falla, no dejamos credenciales
    if not r.get("ok"):
        try:
            creds.unlink()
        except OSError:
            pass
        return {"ok": False, "error": "Divoom rechazo las credenciales: " + str(r.get("error") or r.get("raw") or "")[:120]}
    return {"ok": True, "email": email}


def logged_in():
    try:
        txt = _creds_path().read_text(encoding="utf-8")
        return "CONFIG_EMAIL" in txt and "CONFIG_MD5_PASSWORD" in txt
    except OSError:
        return False


def logout():
    try:
        _creds_path().unlink()
    except OSError:
        pass
    return {"ok": True}


def _run(args, timeout=90):
    py = sys.executable
    if py.lower().endswith("pythonw.exe"):  # el daemon arranca sin consola: usar el python de verdad
        alt = Path(py).with_name("python.exe")
        if alt.is_file():
            py = str(alt)
    r = subprocess.run([py, str(_bridge())] + [str(a) for a in args],
                       capture_output=True, text=True, encoding="utf-8",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}, timeout=timeout)
    out = (r.stdout or "").strip().splitlines()
    last = out[-1] if out else (r.stderr or "").strip()[:200]
    try:
        return json.loads(last)
    except ValueError:
        return {"ok": r.returncode == 0, "raw": out[:40], "err": (r.stderr or "")[:200]}


def search(category="ANIMAL", limit=12, sort="popular"):
    res = _run(["search", category, "--limit", limit, "--sort", sort])
    return res


def mine(limit=20):
    return _run(["mine", "--limit", limit], timeout=150)


def fetch(gallery_id, name=""):
    args = ["fetch", gallery_id]
    if name:
        args += ["--name", name]
    return _run(args, timeout=150)
