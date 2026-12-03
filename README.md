# divo-sys-agent

> **Fork de [haithamexe/divo-sys](https://github.com/haithamexe/divo-sys)** — todo el credito del disenio, el
> protocolo reverse-engineered y la base del codigo es de Haitham Jalal y los contribuidores originales (MIT).
> This is a maintained fork of divo-sys; the upstream project, its author and its license are preserved.

**divo-sys-agent** converts a Divoom Timebox Evo into the face and voice of a personal AI agent. It started life as
[divo-sys](https://github.com/haithamexe/divo-sys), Haitham's Claude Code status display (forked from upstream
version 0.3.0), and has diverged into a home of its own: our own pixel faces, a Spanish UI, a warm night light,
voice output through the speaker, and courtesy rules for the shared Bluetooth radio. Built and used by the repo owner
and their personal agent (ZERO), on the OpenClaw platform — but the code is plain Python with **no agent framework requirements**:
any process can drive it over its local API, CLI, MCP server or hooks.

If you want *the Claude Code status light* exactly as designed: use the original, it is excellent.
If you want *an agent with a face, a voice and a lamp*: you are in the right fork.

---

## Que es esto (espanol)

Bifurcacion mantenida de **divo-sys** (by Haitham Jalal, MIT): el mismo motor — daemon Bluetooth, panel local,
politicas, hooks, MCP — con nuestras diferencias:

| | divo-sys (original) | divo-sys-agent (este fork) |
|---|---|---|
| Caras | marca Claude (naranja) | 17 caras propias: ojos 6x5, pupila de color por estado, boca, cejas, guiños, corazones (zerofaces.py, revertible) |
| Panel | ingles | es-ES integrado (copia original en index.html.en) |
| CLI | face/text/status | + bright <0-100>, nightlight on/off, validacion de moods |
| Voz | — | el agente habla por el altavoz (A2DP dirigido, cortesia de radio con mando/juegos) |
| Luz | night dimming | **night light**: lampara calida con franja, fundido y pausa de caras (default off) |
| Extras del anfitrion | — | informe diario del tiempo, icono nativo, reloj al apagarse el PC |

Todo lo demas (engine, protocolo, policy, server, seguridad, instalador) sigue siendo el trabajo original y se
respeta tal cual. Las mejoras generalizables se aportan aguas arriba primero (PR#1 en el repo original).

---

## divo-sys (original)

**Put Claude Code's status on a Divoom Timebox Evo.** A 16Ã—16 LED speaker becomes a small status light for your AI
coding sessions: a pixel face in Claude's orange that thinks, works, waves when it needs you, and celebrates when it
finishes. A local control panel lets you decide exactly what Claude is allowed to do on it.

Windows, Python 3.9+, **no third-party packages**. No cloud, no account: everything runs on your machine.

![The dashboard: a live copy of the speaker's screen, here showing three Claude sessions at once](docs/img/dashboard.jpg)

## What it does

- **Shows what the agent is doing, live.** Thinking, working (with a picture of the tool in use), waiting on you, done,
  failed. One face for one session, a small board of faces when several are open.
- **Lets you set the rules.** The agent's tools and hooks go through a permission layer you control: a master switch, a
  switch per tool and per face, rate limits, quiet hours, and a Pin that locks the screen.
- **Does more than status.** Timers with a progress bar, a CPU/RAM meter, a network latency graph, battery and disk
  bars, site uptime monitoring, real weather, reminders, night dimming, and the speaker's own clock, light, effects,
  visualizer and scoreboard.
- **Stays out of the way.** One background service holds the Bluetooth link, restarts itself, and starts with Windows.

## Install

You need a Timebox Evo (or another Divoom speaker that speaks the same protocol, untested) paired in Windows
Bluetooth settings, and **Python 3.9 or newer on your PATH** (in the python.org installer, tick "Add python.exe to
PATH"). Close the Divoom phone app: the speaker takes one controller at a time.

**With the installer (easiest).** Download `divo-sys-setup.exe` from the
[latest release](https://github.com/haithamexe/divo-sys/releases/latest) and double-click it. It asks once, then
installs divo-sys as a real Windows app (listed as "divo-sys" in Startup apps and Installed apps, not as "Python"),
finds your speaker, starts with Windows in the background, adds the Claude Code hooks and MCP server, puts an icon on
your desktop, and opens the panel. Restart Claude Code afterwards. To update, run a newer setup file; it keeps your
settings.

The file is not code-signed (that costs money), so Windows SmartScreen may say "unknown publisher": choose
**More info, Run anyway**. To check what you downloaded, compare it with the `.sha256` file next to it:
`certutil -hashfile divo-sys-setup.exe SHA256`.

**From source.**

```
git clone https://github.com/haithamexe/divo-sys.git
cd divo-sys
python divo.py setup
```

This does the same thing, building the app on your own machine. Then open the panel with the desktop icon, or:

```
python divo.py gui
```

**No speaker yet?** `python divo.py demo` opens the full panel against a pretend speaker with sample sessions.

Details, troubleshooting and manual setup: [docs/setup.md](docs/setup.md). To remove it: **Settings, Apps, Installed
apps, divo-sys, Uninstall**, or `python divo.py uninstall`.

## The panel

| | |
| --- | --- |
| ![Live status](docs/img/live-status.jpg) **Live status.** Your open sessions, what each is doing, and which overlays to show. | ![What the agent may do](docs/img/claude-permissions.jpg) **Agent.** The master switch, the tools and faces the agent may use, limits, quiet hours. |
| ![Faces](docs/img/faces.jpg) **Faces and text.** 17 faces (our own design), scrolling messages in any colour. | ![Speaker modes](docs/img/speaker-modes.jpg) **Speaker modes.** The speaker's own clock, light, effects, visualizer, scoreboard. |
| ![Timers](docs/img/timers.jpg) **Timers and meters.** Countdown and stopwatch, CPU/RAM, network, battery and disk. | ![Monitors](docs/img/monitors.jpg) **Monitors and weather.** Site uptime with alerts, real weather for your city. |

## Reading the screen

| You see | It means |
| --- | --- |
| Thinking face, dots growing | You sent a prompt; the agent is reasoning |
| Working face alternating with a big picture | The tool in use: `>_` terminal, pencil, eyes for Read, magnifier, globe, flask for tests, a branch for git |
| Strip along the bottom | Activity heartbeat: a spark per tool call, one column per 5 seconds |
| Dots at the top left | Running sub-agents |
| Square at the top right | The build after a `git push`: amber running, green passed, red failed |
| Hopping and waving, with yellow sparkles | The agent is waiting on you |
| Cheering face with sparkles | Done |
| Party hat and confetti | A push went through or tests ran. A big number over a bar shows test results |
| Glitch | A tool failed |
| Four small faces | Several sessions are open, each with its own colour stripe |

The full guide, with every option: [docs/live-status.md](docs/live-status.md).
Speaker modes and community animation options (fork guide, Spanish): [docs/modos-altavoz.md](docs/modos-altavoz.md).

## The agent's side (OpenClaw and friends)

Two paths, both through the same permission checks:

- **Hooks** make the screen follow the coding session automatically (payload shape from Claude Code; OpenClaw drives its equivalent from automation lines such as Zero-Face.ps1). Nothing for the agent to call.
- **MCP tools** (`set_face`, `show_text`, `draw_pixels`, `set_brightness`, `set_mode`, `timer`, `divoom_status`)
  let the agent (OpenClaw or any MCP client) choose what to show. If you block something, the agent is told why and does not keep retrying.

## Commands

```
python divo.py setup | uninstall     install or remove the app, hooks, MCP server, startup and icon
python divo.py build-installer       build divo-sys-setup.exe to give to other people
python divo.py gui                   open the panel in its own window (native WebView2, no browser tab)
python divo.py shortcut              put a divo-sys icon on the desktop (or: startmenu, remove)
python divo.py demo                  try it without a speaker
python divo.py discover              list paired Divoom speakers and their Bluetooth addresses
python divo.py start | stop          run or stop the background service
python divo.py face <mood>           one of 17 moods: idle thinking working done attention error
                                     sleep splash party sweat happy angry wink bored tease surprise heart
python divo.py bright <0-100>        screen brightness
python divo.py nightlight <on|off>   warm desk light (fork feature; enable/disable persist it)
python divo.py text HELLO            scroll a message
python divo.py status                what is connected and showing
```

## The fork (GallardoGH/divo-sys-agent)

- **Night light (luz nocturna)**: `divo nightlight on|off|enable|disable` + tarjeta "Luz nocturna" en el panel. Franja horaria o permanente, color/estilo/brillo/fundido configurables (`settings.nightlight`), cero trafico BT mientras dura y pausa caras/escena; al salir de la franja vuelve sleep (noche) o idle.
- Ramas: `main` = estable (la usa el runtime), `DESTROYER` = desarrollo del fork.

Our changes on top of upstream:

- **ZERO faces** (`divosys/zerofaces.py`, override block at the end of `faces.py`): the whole Claude-brand set is replaced by our design â€” two 4x4 white eyes with a **2x2 pupil whose colour marks the mood** (cyan calm Â· amber thinking/attention Â· red error/anger Â· green done/happy Â· magenta hearts/party Â· blue sweat) and an expressive mouth below (grin, frown, zig-zag, yawn, tongue, smirk, open-O). New moods added: `happy, angry, wink, bored, tease, surprise, heart` (17 in total). Revert by deleting the override block; the original `_build()` stays untouched.
- **Spanish UI (es-ES) + English toggle**: panel strings (`web/index.html`), mood/tool descriptions (`server.py`) and clock styles (`protocol.py`). `index.html.en` is the old upstream English copy (kept for reference, no longer served).
- **OpenClaw identity (26-11)**: the permission block is `settings["agent"]` (old `"claude"` files migrate on load), the API path is `/api/agent` (`/api/claude` kept as alias), and every panel string says "el agente" / "the agent" — the integration target is OpenClaw; Claude Code remains only as the shape of the hook payloads and the optional `setup --hooks` path.
- **Panel in its own window (26-11)**: `divo.py gui` opens a native WebView2 window (`divosys/panel.py`, pywebview when present) instead of a browser tab; falls back to Edge/Chrome `--app` and finally to the default browser. The desktop icon points at `gui`, so it behaves like a normal app window with its own taskbar entry.
- Tests in `test_live.py`/`test_app.py`/`test_shortcut.py` updated to assert OUR design invariants (pupil colours, mouth bands, icon pixels) instead of the brand ones.
- After editing Python sources, rebuild the app exe (`python divo.py install`) and restart the daemon â€” the running `divo-sys-agent.exe` embeds a copy of the code.
- **Renamed fork (28-11)**: the app exe, data folder, startup entry and shortcut names are `divo-sys-agent` (upstream called it `divo-sys`). Installing over an old copy migrates the settings from `%LOCALAPPDATA%\divo-sys` once and retires the old program and startup entry.
- **Editable animation library + Divoom cloud (03-12)**: `divosys/arts.py` keeps your pieces in `DATA_DIR/arts.json` (stream to the speaker, GIF import/export via Pillow). The panel's Library has four sources in one grid: your pieces, the Divoom community gallery (anonymous search + server-side 16×16 previews for thumbnails), *My gallery* (your own uploads, needs login) and the EVO internal-memory channel. `divosys/cloud.py` talks to the cloud through the optional [servoom](https://github.com/fabkury/servoom) library (Apache-2.0): point `DIVO_SERVOOM` at its checkout, or vendor it at `third_party/servoom/python`, or keep it beside the repo. **Your Divoom login (email + md5 of the password) is stored only in `DATA_DIR/divoom.json` on your own machine, never in the repo, never in plain text, and only after the credentials successfully log in against the cloud.** Thumbnails/legacy downloads work without an account.
- **Panel is bilingual ES/EN (03-12)**: Spanish is the source of truth; an `EN` button (header) translates live via the `I18N` dictionary in `web/index.html` (persisted in localStorage, auto-detected from `navigator.language`).

## How it works

| File | Role |
| --- | --- |
| `divosys/protocol.py` | The Timebox Evo wire format over Bluetooth RFCOMM (standard-library `socket`) |
| `divosys/engine.py` | Owns what the screen shows; coalesces requests, tracks sessions, runs timers and apps, reconnects |
| `divosys/scene.py`, `faces.py` | Turn sessions into frames: faces, glyphs, board, overlays, meters |
| `divosys/policy.py` | The permission rules, as a pure function |
| `divosys/server.py` | Localhost HTTP: the panel and its JSON API |
| `divosys/hook.py`, `mcp_server.py` | The Claude Code hook script and the stdio MCP server |
| `divosys/monitors.py` | Site checks, GitHub Actions watcher, weather, latency probe |
| `divosys/appinstall.py`, `launch.py` | Builds and installs `divo-sys-agent.exe` (the program in one file, with its own name and icon) |
| `divosys/setup_cmd.py`, `discover.py`, `cli.py` | One-step install, speaker discovery, the command line |

The speaker drops its Bluetooth link if flooded, so only the newest picture is ever sent: requests are coalesced into
one slot instead of queued.

## Privacy and security

The service listens on `127.0.0.1` only and, apart from the opt-in features below, never contacts anything. The
permission switches are **guardrails on the tools this project exposes, not a sandbox**: anything running as you can
read the panel's token. Read [docs/security.md](docs/security.md) for the threat model and the honest limits.

Opt-in network use: sites you list under Monitors, GitHub (through your own `gh` login, only after a `git push`),
Open-Meteo for weather if you switch it on, and `1.1.1.1:443` while the latency graph is running.

## Development

```
python -m unittest discover -s tests
```

The tests need no speaker and no network. See [CONTRIBUTING.md](CONTRIBUTING.md).

El repo abre en VS Code con tareas ya hechas (Ctrl+Shift+P -> "Run Task"): `tests`, `compilar instalador (dist/)` (genera `dist/divo-sys-agent-setup.exe` + sha256), `instalar exe`, `daemon: recargar` (stop+install+start) y `abrir panel`. El ejecutable en marcha NO vive en el repo: se instala en `%LOCALAPPDATA%\Programs\divo-sys-agent\divo-sys-agent.exe`; para que un cambio de codigo se note hay que recargar el daemon (tarea `daemon: recargar`). Los datos (arts.json, config, token) estan en `%LOCALAPPDATA%\divo-sys-agent\`.

## Limits

- Windows is the supported platform. Linux should work with a paired speaker and its address; macOS has no RFCOMM
  sockets in Python, so it can only run the panel (try `demo`).
- The music visualizer's eleven styles are numbered, not named (the protocol does not name them).
- The speaker loops animations it is sent, so live parts (heartbeat, clock) refresh about every 5 seconds.
- The build dot needs the GitHub CLI (`gh`) signed in.
- Uploading your own art and a community gallery are intentionally not included.

## Changes

See [CHANGELOG.md](CHANGELOG.md).

## Credits and license

The Timebox Evo protocol notes come from the reverse-engineering work in
[RomRider/node-divoom-timebox-evo](https://github.com/RomRider/node-divoom-timebox-evo); the pixel packing here is
unit-tested against a port of that library's algorithm. Not affiliated with Divoom or Anthropic.

[MIT](LICENSE)


- **App icon & window chrome (03-12)**: the idle face sits on a dark rounded LED-panel tile (gradient, transparent corners) — stamped into the exe (Explorer, taskbar, Alt+Tab), used by the desktop/Start shortcut, shown as the favicon and brand mark in the panel, and applied to the window title bar via WM_SETICON (BMP-frames .ico, since LoadImageW rejects PNG-ICO frames). The panel title/brand is the neutral divo-sys Panel. CSS refresh: Segoe UI Variable, sticky translucent header, card shadows, pill navigation, hover states.
