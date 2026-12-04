# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y este proyecto adhiere a [Versionamiento Semántico](https://semver.org/lang/es/).

## [No publicado]

### Agregado
- Se agregó el paseo autónomo del fantasma (`ui/src/useRoaming.ts`): cada cierto tiempo, con variación de ±30 %, camina a un punto aleatorio de su pantalla cuando no hay bubble, panel, galería ni menú abiertos, y se detiene si alguno aparece. De noche (23:00-07:00) el intervalo se multiplica por 4 y respeta Reducir movimiento.
- Se agregaron gestos al llegar (`ui/src/roamGestures.ts`): gafas, mirar alrededor, café, gorro y cabezada nocturna, solo con el fantasma por defecto y sin pisar un accesorio ya elegido.
- Se agregaron en Ajustes el interruptor "Paseo autónomo" y el campo "Paseo cada (segundos)" (10 a 3600, por defecto 120, apagado de inicio), guardados en la configuración del backend junto al intervalo de descansos (`roamEnabled`, `roamEverySec`, ruta `POST /reminders/config`), con textos en español e inglés.

### Cambiado
- Se actualizaron las pruebas existentes de `SettingsSection` y de la página para contar el interruptor de paseo autónomo.
