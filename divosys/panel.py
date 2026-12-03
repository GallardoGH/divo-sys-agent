"""The divo-sys control panel in its own window: native WebView2, with browser app-mode as fallback.

The daemon owns the speaker; this module only shows the panel. Closing the window leaves the
service running (it is what keeps the Bluetooth link alive). Standard library only at import:
pywebview is used when present and every fallback keeps the panel reachable.
"""
import os
import subprocess
import webbrowser

from .config import DATA_DIR, HOST, PORT

TITLE = "divo-sys \u00b7 Panel"
WIDTH, HEIGHT = 1280, 860


def _url():
    return f"http://{HOST}:{PORT}/"


def _taskbar_identity():
    """Own the taskbar entry: group the panel window under its own AppUserModelID.

    Without it a pywebview window can group with unrelated Python windows. The window icon
    is applied separately (_set_window_icon): from the installed exe the window inherits the
    exe's stamped icon, but when running from a checkout the host is pythonw.exe, whose
    generic snake icon would otherwise show in the title bar and taskbar."""
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("divosys.Panel")
    except Exception:
        pass


def _set_window_icon(hwnd):
    """Replace the generic pythonw icon with ours (WM_SETICON, big + small).

    LoadImageW cannot read PNG-compressed ICO frames (error 1813), so the file used here is
    the classic BMP-frames variant, regenerated every time (the exe's stamped icon may be
    the PNG one Explorer prefers)."""
    try:
        import ctypes
        import os
        from ctypes import wintypes
        from . import icon

        ico = DATA_DIR / "panel-window.ico"
        icon.write_bmp_icon(ico)
        IMAGE_ICON, LR_LOADFROMFILE, LR_DEFAULTSIZE = 1, 0x10, 0x40
        user32 = ctypes.windll.user32
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.SendMessageW.restype = ctypes.c_void_p
        user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        big = user32.LoadImageW(0, str(ico), IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE)
        small = user32.LoadImageW(0, str(ico), IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
        if not small and not big:
            return
        if small:
            user32.SendMessageW(hwnd, 0x0080, 0, small)   # ICON_SMALL
        if big:
            user32.SendMessageW(hwnd, 0x0080, 1, big)     # ICON_BIG
    except Exception:
        pass  # cosmetic only: never break the panel for an icon


def _native():
    """A real window through pywebview (WebView2 runtime, present on every Windows 10/11).

    private_mode=False keeps the panel theme in localStorage under our data folder, so the
    window remembers itself between opens. Returns True if the window ran to close."""
    if os.name != "nt":
        return False
    try:
        import webview  # optional by design: the fallbacks below cover machines without it
    except Exception:
        return False
    try:
        storage = DATA_DIR / "webview"
        storage.mkdir(parents=True, exist_ok=True)
        win = webview.create_window(TITLE, _url(), width=WIDTH, height=HEIGHT, min_size=(900, 600), text_select=True)
        _taskbar_identity()
        _icon_later(win)
        webview.start(storage_path=str(storage), private_mode=False)
        return True
    except Exception:
        return False


def _find_hwnd():
    """Top-level window of THIS process whose title matches, via EnumWindows.

    pywebview's winforms backend exposes its .NET form as window.native, not an int handle;
    finding the HWND ourselves is stable across pywebview versions."""
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        EnumWindows = user32.EnumWindows
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        out = []

        def _cb(hwnd, lparam):
            buf = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, buf, 256)
            wpid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
            if buf.value == TITLE and wpid.value == os.getpid():
                out.append(hwnd)
            return True
        EnumWindows(WNDENUMPROC(_cb), 0)
        return out[0] if out else None
    except Exception:
        return None


def _icon_later(win):
    """Set our icon on the window as soon as its handle exists (polled: pywebview's events
    are not reliable here). Reapplies once after the window settles, in case the toolkit
    paints its own default icon late."""
    import threading
    import time

    def _job():
        for i in range(40):
            time.sleep(0.4)
            hwnd = _find_hwnd()
            if hwnd:
                _set_window_icon(hwnd)
                time.sleep(2.5)
                _set_window_icon(hwnd)
                return
    t = threading.Thread(target=_job, daemon=True)
    t.start()


def _app_mode():
    """Fallback: Edge/Chrome --app. A dedicated window with its own taskbar entry, no browser chrome."""
    candidates = (
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
    )
    for exe in candidates:
        if exe and os.path.isfile(exe):
            subprocess.Popen([exe, f"--app={_url()}", f"--window-size={WIDTH},{HEIGHT}",
                              "--window-position=80,60", "--app-user-model-id=divosys.Panel"],
                             creationflags=0x00000008 if os.name == "nt" else 0)  # detached from our console
            return True
    return False


def open_panel():
    """Show the panel: native window first, then browser app-mode, then the default browser."""
    if _native():
        return True
    if _app_mode():
        return True
    return bool(webbrowser.open(_url()))
