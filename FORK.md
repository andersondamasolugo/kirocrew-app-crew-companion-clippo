# Crew Companion Clippo

Fork de [KiroCrewCaptain/kirocrew-app-crew-companion](https://github.com/KiroCrewCaptain/kirocrew-app-crew-companion)
(base `e84d688`, v1.0.2) publicado como **una app aparte**, `crew-companion-clippo`, para instalarla junto a la original sin
chocar con su confianza de ejecución, su página ni sus datos.

## Qué añade
- **Paseo autónomo**: el fantasma camina a un punto aleatorio de su pantalla cada N segundos (10-3600, por defecto 120, ±30 %,
  ×4 de noche; apagado de inicio) y a veces hace un gesto al llegar. Se configura en Ajustes (`roamEnabled`, `roamEverySec`).
- **Notificaciones del Mac** (macOS): lista las apps con insignia en el Dock, permite marcar las "de interés" (solo esas hacen hablar
  al fantasma) y, de forma opcional, guarda título y texto leyendo la base de Notification Center. Comprueba y pide los permisos
  de Accesibilidad y Acceso total al disco. El texto solo se entrega al propietario y nunca se escribe en logs.

## Qué cambia respecto a la original
Nombre `crew-companion-clippo`, versión `1.0.2-clippo.1`, página `/apps/crew-companion-clippo`, API `/api/apps/crew-companion-clippo`,
evento `crew-companion-clippo:fire`, archivo de datos `crew-companion-clippo-reminders.json`. Los cambios en archivos de la
original llevan la marca `local-fork` (`// local-fork` o `# local-fork`). Detalle en `CHANGELOG.md`.

## Remotos y ramas
| Remoto | Uso |
|---|---|
| `origin` | este repositorio (rama `main`) |
| `upstream` | https://github.com/KiroCrewCaptain/kirocrew-app-crew-companion |

Trabajo en `local/alive` (= `main`).

## Instalación
```
kirocrew app install https://github.com/andersondamasolugo/kirocrew-app-crew-companion-clippo.git
```
Luego **Apps → Library → Enable**: la app ejecuta su propio código (`backend.hooks`), por lo que Kiro Crew pide confiar en ella
(*Trust this app and enable*). Conviene desactivar Crew Companion antes, para que no haya dos fantasmas.
Para macOS, concede **Accesibilidad** (y **Acceso total al disco** solo si activas "Mostrar contenido") a `KiroCrew.app`:
el permiso lo tiene la aplicación, no esta app.

## Datos
Esta app usa su propio directorio de datos. Para llevar los recordatorios de Crew Companion, con ambas apps desactivadas, copia
`~/.kiro/crew/apps/crew-companion/data/crew-companion-reminders.json` a
`~/.kiro/crew/apps/crew-companion-clippo/data/crew-companion-clippo-reminders.json`. El esquema es el mismo.

## Seguir a la original
1. `git fetch upstream` y revisa `git log --oneline main..upstream/main`.
2. `git checkout -b sync-upstream && git rebase upstream/main` (o `git merge upstream/main`) y resuelve conflictos; los archivos
   propios (`useRoaming.ts`, `roamGestures.ts`, `RoamingSettings.tsx`, `NotificationsSection.tsx`, `backend/{dock_ax,notif_db,
   notifications,permissions}.py`) no existen en la original.
3. Reaplica el renombrado si la original cambia `app.json` o las constantes, sube `version`, reconstruye `ui/dist`
   (`cd ui && npm ci && npm run build`, y hay que confirmar `ui/dist` porque la app se instala sin compilar) y corre las pruebas.

## Pruebas
- UI: `cd ui && npm ci --registry https://registry.npmjs.org/ && npm run typecheck && TZ=UTC npm test`
  (algunas pruebas de fechas de la original asumen UTC).
- Backend: `python -m pip install -r tests/requirements.txt && python -m pytest`.
  Las pruebas nuevas también corren con `python -m unittest tests.test_notifications tests.test_notification_routes tests.test_roam_config`.

## Estado verificado
UI: 78 archivos / 1419 pruebas correctas con `TZ=UTC`, `tsc` limpio, build correcto. Backend: 301 pruebas correctas con pytest.
No probado en ejecución real: lectura del Dock, base de Notification Center, diálogo de Accesibilidad y apertura de Ajustes en macOS,
ni el comportamiento del fantasma en pantalla.

Licencia Apache-2.0 de la original (`LICENSE`, `NOTICE`).
