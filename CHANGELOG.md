# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y este proyecto adhiere a [Versionamiento Semántico](https://semver.org/lang/es/).

## [No publicado]

### Agregado
- Se agregó el gorro de Navidad automático (`ui/src/seasonalAccessory.ts`): el fantasma por defecto lo lleva del 1 al 31 de diciembre (hora local) sin que el usuario lo elija y se lo quita el 1 de enero a las 00:00 sin recargar. Un accesorio elegido por el usuario siempre tiene prioridad y los gestos temporales lo reemplazan mientras duran.
- Se agregó el accesorio "Gorro de Navidad" (`santahat`, `ui/src/assets/props/santahat.svg`) para el fantasma por defecto, seleccionable en la galería junto a los demás, y el gesto de paseo "ponerse el gorro de Navidad" (~5 s), cuatro veces más probable en diciembre.
- Se agregó el paseo autónomo del fantasma (`ui/src/useRoaming.ts`): cada cierto tiempo, con variación de ±30 %, camina a un punto aleatorio de su pantalla cuando no hay bubble, panel, galería ni menú abiertos, y se detiene si alguno aparece. De noche (23:00-07:00) el intervalo se multiplica por 4 y respeta Reducir movimiento.
- Se agregaron gestos al llegar (`ui/src/roamGestures.ts`): gafas, mirar alrededor, café, gorro y cabezada nocturna, solo con el fantasma por defecto y sin pisar un accesorio ya elegido.
- Se agregaron en Ajustes el interruptor "Paseo autónomo" y el campo "Paseo cada (segundos)" (10 a 3600, por defecto 120, apagado de inicio), guardados en la configuración del backend junto al intervalo de descansos (`roamEnabled`, `roamEverySec`, ruta `POST /reminders/config`), con textos en español e inglés.
- Se agregó el panel "Notificaciones del Mac" (`ui/src/NotificationsSection.tsx`, `backend/notifications.py`): lista las apps con insignia en el Dock, permite marcar cuáles son "De interés" (solo esas hacen hablar al fantasma, como máximo una vez cada 30 s por app y solo cuando el conteo sube), marcar como leídas, limpiar el historial (200 entradas / 72 h, configurable) y activar de forma opcional "Mostrar contenido".
- Se agregó la lectura de las insignias del Dock con `ctypes` (`backend/dock_ax.py`, sin `osascript`) y, de forma opcional y apagada por defecto, la lectura de solo lectura de la base de Notification Center (`backend/notif_db.py`).
- Se agregó la comprobación de permisos de Accesibilidad y Acceso total al disco (`backend/permissions.py`), con aviso en el panel, diálogo nativo de macOS para Accesibilidad y enlace a Ajustes del Sistema; rutas nuevas `GET /notifications` (el título y cuerpo solo se entregan al propietario), `POST /notifications/interest|clear|config`, `POST /permissions/request-accessibility` y `POST /permissions/open-settings` (abre Ajustes con una lista fija de destinos).

### Cambiado
- Se renombró la app a `crew-companion-clippo` (nombre "Crew Companion Clippo", versión `1.0.2-clippo.1`) para poder instalarla junto a Crew Companion: ruta de la página `/apps/crew-companion-clippo`, rutas de API `/api/apps/crew-companion-clippo`, evento `crew-companion-clippo:fire` y archivo de datos `crew-companion-clippo-reminders.json`. Se adaptaron las pruebas del manifiesto.
- Se agregó `node_modules/` a `.gitignore`.
- Se actualizaron las pruebas existentes de `SettingsSection` y de la página para contar el interruptor de paseo autónomo, y `tests/test_routes.py` para incluir las rutas nuevas.
