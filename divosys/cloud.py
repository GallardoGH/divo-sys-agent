"""Divoom cloud integration (uses the optional `servoom` library, Apache-2.0).

Credentials: op=auth validates a REAL login against the Divoom cloud before storing
anything, then keeps email + md5(password) — never the plain password — in
DATA_DIR/divoom.json (owner-only on unix, git-ignored by being outside the repo).
op=logout deletes the file. Nothing personal ships in the code: servoom is found via

  1. environment variable DIVO_SERVOOM (folder with the `python/` package dir, or the package parent)
  2. <repo>/third_party/servoom/python   (vendored; see README)
  3. <repo>/../servoom/python            (sibling checkout)
  4. ~/.openclaw/workspace/tools/servoom/python  (OpenClaw convention)

- search: gallery listing works anonymously.
- preview: GET_LEGACY_PREVIEW returns decoded 16x16 frames for classic formats
  (also anonymous) — thumbnails and quick imports need no account.
- fetch: preview first; full download+decode as fallback (needs login for some formats).
- mine: artworks uploaded by the logged-in user.
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from .config import DATA_DIR

CREDS = DATA_DIR / "divoom.json"


def servoom_dir():
    env = os.environ.get("DIVO_SERVOOM")
    cands = []
    if env:
        p = Path(env)
        cands.append(p / "python" if (p / "python" / "servoom").is_dir() else p)
    here = Path(__file__).resolve().parent.parent  # repo root (divosys/../)
    cands += [
        here / "third_party" / "servoom" / "python",
        here.parent / "servoom" / "python",
        Path.home() / ".openclaw" / "workspace" / "tools" / "servoom" / "python",
    ]
    for c in cands:
        if (c / "servoom").is_dir():
            return c
    return None


def _client(**kw):
    d = servoom_dir()
    if not d:
        raise ValueError("servoom library not found: install it or set DIVO_SERVOOM "
                         "(see README, Divoom cloud section)")
    sp = str(d)
    if sp not in sys.path:
        sys.path.insert(0, sp)
    from servoom import DivoomClient
    return DivoomClient(**kw)


def _stored():
    try:
        j = json.loads(CREDS.read_text(encoding="utf-8"))
        if j.get("email") and j.get("md5"):
            return j
    except (OSError, ValueError):
        pass
    # one-time migration from the old location (credentials.py beside servoom)
    d = servoom_dir()
    if d:
        try:
            txt = (Path(d) / "credentials.py").read_text(encoding="utf-8")
            em = re.search(r"CONFIG_EMAIL\s*=\s*'([^']+)'", txt)
            md = re.search(r"CONFIG_MD5_PASSWORD\s*=\s*'([^']+)'", txt)
            if em and md:
                DATA_DIR.mkdir(parents=True, exist_ok=True)
                CREDS.write_text(json.dumps({"email": em.group(1), "md5": md.group(1)}), encoding="utf-8")
                try:
                    (Path(d) / "credentials.py").unlink()
                    os.chmod(CREDS, 0o600)
                except OSError:
                    pass
                return {"email": em.group(1), "md5": md.group(1)}
        except (OSError, ValueError):
            pass
    return None


def _authed_client():
    s = _stored()
    if not s:
        raise ValueError("no Divoom account connected (use Connect first)")
    return _client(email=s["email"], md5_password=s["md5"])


def auth(email: str, password: str):
    email = str(email or "").strip()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        raise ValueError("invalid email")
    if not password or len(password) < 4:
        raise ValueError("password too short")
    md5 = hashlib.md5(password.encode("utf-8")).hexdigest()
    c = _client(email=email, md5_password=md5)  # validate FIRST; never store bad input
    if not c.login():  # servoom returns False on rejection (it does not raise)
        raise ValueError("Divoom rejected these credentials")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    CREDS.write_text(json.dumps({"email": email, "md5": md5}), encoding="utf-8")
    try:
        os.chmod(CREDS, 0o600)
    except OSError:
        pass
    return {"ok": True, "email": email}


def logged_in():
    return bool(_stored())


def logout():
    try:
        CREDS.unlink()
    except OSError:
        pass
    return {"ok": True}


def clean_name(raw, fallback="cloud"):
    n = re.sub(r"[^A-Za-z0-9_\- ]", "", str(raw or "")).strip().replace(" ", "_")[:24]
    return n or fallback


def _preview_frames(c, gallery_id):
    """16x16 RGB frames decoded server-side (GET_LEGACY_PREVIEW). [] when not applicable."""
    try:
        r = c.fetch_legacy_preview(gallery_id=gallery_id)
    except Exception:
        return []
    if not r or not r.get("FileData") or int(r.get("PicCount") or 0) < 1:
        return []
    data = r["FileData"]
    fs = 16 * 16 * 3
    n = min(int(r.get("PicCount") or 1), len(data) // fs, 32)
    speed = int(r.get("Speed") or 300)
    out = []
    for i in range(n):
        hx = "".join("%02x" % (v & 0xFF) for v in data[i * fs:(i + 1) * fs])
        out.append({"hex": hx, "delay": max(50, min(5000, speed))})
    return out


def _thumb_dataurl(frames):
    """First frames -> small animated GIF as a data URL (grid preview)."""
    import base64
    import io
    try:
        from PIL import Image
    except ImportError:
        return ""
    imgs = []
    for fr in frames[:12]:
        raw = bytes.fromhex(fr["hex"])
        imgs.append(Image.frombytes("RGB", (16, 16), raw).resize((96, 96), Image.NEAREST))
    if not imgs:
        return ""
    buf = io.BytesIO()
    imgs[0].save(buf, format="GIF", save_all=True, append_images=imgs[1:],
                 duration=[f["delay"] for f in frames[:12]], loop=0)
    return "data:image/gif;base64," + base64.b64encode(buf.getvalue()).decode()


def _bean_frames(bean):
    from PIL import Image
    frames = []
    for arr in bean.frames_data or []:
        img = Image.fromarray(arr.astype("uint8"), "RGB")
        if img.size != (16, 16):
            img = img.resize((16, 16), Image.NEAREST)
        hx = "".join("%02x%02x%02x" % p for p in img.getdata())
        frames.append({"hex": hx, "delay": max(50, min(5000, int(bean.speed or 300)))})
        if len(frames) >= 32:
            break
    return frames


def search(category="ANIMAL", limit=12, sort="popular"):
    c = _client(anonymous=True)   # also puts servoom on sys.path
    from servoom.const import GalleryCategory, GallerySort
    cat = getattr(GalleryCategory, str(category).upper(), None) or GalleryCategory.ANIMAL
    order = GallerySort.POPULAR if sort == "popular" else GallerySort.LATEST
    arts = c.fetch_category_files(cat, limit=int(limit), FileSort=order)
    items = []
    for it in arts:
        gid = it.get("GalleryId")
        pf = _preview_frames(c, gid)
        items.append({"id": gid, "name": clean_name(it.get("FileName")),
                      "raw": (it.get("FileName") or "")[:40], "type": it.get("FileType"),
                      "frames": len(pf), "thumb": _thumb_dataurl(pf)})
    return {"ok": True, "items": items}


def mine(limit=20):
    c = _authed_client()
    if not c.login():
        raise ValueError("login failed (reconnect your Divoom account)")
    items = []
    for it in c.fetch_my_arts(limit=int(limit)) or []:
        gid = it.get("GalleryId")
        pf = _preview_frames(c, gid)
        items.append({"id": gid, "name": clean_name(it.get("FileName")),
                      "raw": (it.get("FileName") or "")[:40], "type": it.get("FileType"),
                      "frames": len(pf), "thumb": _thumb_dataurl(pf)})
    return {"ok": True, "items": items}


def fetch(gallery_id, name=""):
    from . import arts
    c = _client(anonymous=True)
    frames = _preview_frames(c, int(gallery_id))  # classic formats: server decodes, no account
    label = str(name or "")
    if not frames:
        c = _authed_client()
        if not c.login():
            raise ValueError("Divoom rejected the stored credentials")
        import tempfile
        from servoom.pixel_bean import PixelBeanState
        from servoom.pixel_bean_decoder import PixelBeanDecoder
        tmp = tempfile.mkdtemp(prefix="divosys_")
        bean, path = c.download_art_by_id(int(gallery_id), tmp)
        if bean.state != PixelBeanState.COMPLETE:
            bean = PixelBeanDecoder.decode_file(path)
        frames = _bean_frames(bean)
        label = label or clean_name(Path(path).stem, f"cloud{gallery_id}")
    if not frames:
        raise ValueError("artwork not decodable (unsupported format)")
    label = label or f"cloud{gallery_id}"
    item = arts.put(label, frames, notes=f"Divoom cloud #{gallery_id}")
    return {"ok": True, "name": item["name"], "frames": len(item["frames"])}
