# Emulador de collar - demo

Simula el collar GPS enviando una ruta por la costa de Mar del Plata a Ovenbird Cloud.

| Archivo | Para que sirve |
| --- | --- |
| `simulador_collar.py` | Transmite la ruta (un punto cada 4 s, en bucle). |
| `ruta-mar-del-plata.gpx` | Ruta: Torreon del Monje - Playa Varese - Playa Grande, ida y vuelta. |
| `monitor.py` | Muestra el estado en vivo del collar en la terminal (opcional). |
| `emparejar_simulador.py` | Solo se usa una vez para crear el collar y su token. |
| `.bridge.env` | `DEVICE_ID` y `BRIDGE_TOKEN` (secreto, no se sube al repo). |

## Demo

1. Backend: `cd backend && npm run start:dev`
2. Frontend: `cd "frontend v1.0" && npm run dev` y abrir http://localhost:3000
3. Simulador: `cd "emulador recorrido" && python3 simulador_collar.py`
4. (Opcional) otra terminal: `python3 monitor.py`

En `/mascotas` el collar aparece en linea y el rastro se dibuja sobre la costa.

## Si hay que armar todo de cero

Con el backend y el front corriendo:

1. En la web: Luna - **Vincular collar** (deja el modal abierto).
2. `python3 emparejar_simulador.py`
3. Elegir el collar en el modal y tocar **Vincular**.

Requisito: `backend/.env` con las credenciales del proyecto y `http://localhost:3000` como origen autorizado.

