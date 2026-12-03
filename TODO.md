# TODO â€” divo-sys-agent (aplicacion)

Roadmap del fork como aplicacion propia.rama de trabajo: `DESTROYER`; `main` = estable.

## Identidad y empaquetado
- [x] Ventana nativa del panel: `divo.py gui` abre ventana WebView2 propia (`divosys/panel.py`, 26-11; fallback Edge/Chrome --app).
- [x] Renombrado interno completo divo-sys -> **divo-sys-agent** (28-11): exe `divo-sys-agent.exe`, carpeta de datos
  `%LOCALAPPDATA%\divo-sys-agent` (migraciÃ³n Ãºnica desde la antigua en `install()`, la vieja se conserva como backup),
  entrada de inicio `divo-sys-agent` (la antigua se borra al renombregar), clave de desinstalaciÃ³n, acceso directo
  `divo-sys-agent.lnk`, registro MCP, server header, USAGE/mensajes. `contrib/cli` sigue reconociendo `divo-sys.exe`
  en hooks (retrocompatible). Version del fork: agent2. Tests 183 OK (+3 migracion).
- [x] `divo.py install` desde el worktree runtime ya instala el exe renombrado y retira el viejo (pendiente: deploy en
  ZERO y ZERO-2, repuntar `ZERO EVO Panel.lnk`, actualizar scripts Zero-*.ps1 a la carpeta de datos nueva).
- [ ] `divo-sys-agent-setup.exe` publicable: **el workflow de release (`.github/workflows/release.yml`) ya espera el
  nombre nuevo**. Falta:push DESTROYER+main con OK del maintainer, tag (p.ej. `v0.3.0-agent2`) y release en el fork
  `GallardoGH/divo-sys-agent` (la release del fork se construye all; upstream no tiene nuestros cambios).
  Nota: release.yml se disparaba por `release: published` â€” vale para el fork. Decidir Changelog del tag.

## Panel
- [x] Identidad del fork en el panel: clave `agent` (migrada desde `claude`), `/api/agent` (alias `/api/claude`), textos es/en "el agente"; Claude solo como forma de payloads de hook (26-11). Pendiente retocar descripciones sueltas de paginas si algo chirria (cata por el maintainer).
- [ ] Cata "Modos del altavoz" + animaciones de la comunidad: guia preparada en `docs/modos-altavoz.md` (tabla de modos nativos, como configurar cada uno, limitacion de un solo controlador BT para la app del movil, pipeline propio PNG/GIFâ†’frames). Decision del maintainer tras la cata: que merece tarjeta rapida/rotacion y si se prueba el flujo app-movil.
- [ ] Tarjeta "Audio": exposicion de las palancas del pipeline de voz por altavoz (segmentacion en silencios, gaps, filtro, compresor, normalizacion, umbral de verificacion) + boton "test de audio" que mide el enlace y saca verde/rojo.
- [ ] Selector de "agente" (OpenClaw principal, Opencode opcional; Claude Code queda fuera de la integracion por defecto, hooks off).

## Caras
- [ ] Galeria/gestion de caras del fork (17 moods) accesible y editable via ficheros JSON de arte (editor in-app NO: se recomendara pipeline PNG externo -> conversor `--imagen`, media hora de trabajo).
- [ ] Modo "boca al hablar" (animacion talkin en bucle local durante locucion) documentado en la UI.

## Comportamiento (vigilancia, no sobrecarga)
- [ ] El panel debe dejar configurar sin fichas tecnicas: umbrales de fase (idle/bored/sleep, brillo por tramo) ya viven en settings; exponerlos con sliders.
- [ ] "Notificaciones de automatizaciones" (gateway/crons) como tarjeta de estado dentro del panel, leyendo el registro del engine (no anadir trafico nuevo: el watchdog ya existe como script externo).

## Calidad
- [ ] Cada bloque entra por rama, tests (stdlib-only, sin altavoz), merge a main del runtime, reinstall, demo. Lo generalizable se ofrece a upstream como PR (regla del proyecto: nada se publica sin aprobacion humana previa).

## Parked / descartados
- Editor de pixeles in-app (mejor herramientas externas).
- Temporizador de cocina por voz (funcion muy especifica, probable descarte).
- Huevos de pascua por fechas (reserva de comportamiento, futuro).
- Puente ESP32 BLE-WiFi (fase 3, hardware).
