# Portal Frontend — Sistema IoT de Seguimiento de Mascotas (Grupo 5)

Aplicación web en **Next.js (App Router)** para el TP Final de Sistemas Distribuidos.
Implementa el contrato común interoperable entre todos los grupos y la **Variante 5 (`history-routes`)**: historial persistido de recorridos, trazado en mapa y totales diarios/semanales.

---

## Arquitectura

```text
Navegador (React 18 + TanStack Query + Formik/Zod + @ovenbird/react)
   │
   ├── /api/auth/* y /api/bff/*  ──►  Next.js BFF (cookie httpOnly + allowlist + CSRF)
   │                                       │
   │                                       └──►  Backend NestJS (/api/v1) ──► DB / @ovenbird/node
   │
   └── @ovenbird/react (embed token) ─────────►  Ovenbird IoT Cloud (mapa y estado en vivo)
```

### Compatibilidad de versiones del SDK

El paquete entregado por la cátedra (`ovenbird-react-1.0.0.tgz` → `@ovenbird/react@1.0.0`) declara:
- `peerDependencies`: `react: ^18.0.0`, `react-dom: ^18.0.0`
- `dependencies`: `leaflet: 1.9.4`

Por eso este proyecto fija:
- **Node.js 24 LTS** (ver `.nvmrc` y `Dockerfile`)
- **Next.js 14.2.x** + **React 18.3.1** (compatibilidad comprobada sin conflictos de peer dependencies)
- **Una única instalación de `leaflet@1.9.4`** provista por `@ovenbird/react` y reutilizada por `TripMap` (sin duplicar la librería; solo se agrega `@types/leaflet` como `devDependency`).

---

## Variables de entorno

Copiar `.env.example` a `.env.local` y ajustar las URLs según el backend y la instancia de Ovenbird disponibles:

| Variable | Uso | Ejemplo |
| --- | --- | --- |
| `NEXT_PUBLIC_MOCK_MODE` | Activa (`true`) o desactiva (`false`) el modo mock en memoria para probar toda la interfaz sin backend NestJS ni Ovenbird Cloud. | `false` |
| `API_URL` | URL base del backend NestJS con `/api/v1` (usada por el BFF en servidor). También se acepta `NEXT_PUBLIC_API_URL` como fallback para pruebas cruzadas. | `http://localhost:3001/api/v1` |
| `NEXT_PUBLIC_OVENBIRD_URL` | URL base de Ovenbird IoT Cloud para `OvenbirdProvider` (`@ovenbird/react`). | `http://localhost:4000` |
| `NEXT_PUBLIC_PAIRING_CODES_PATH` | Ruta de generación de códigos de emparejamiento (`/pairing-codes` o `/pairingcodes`, según acuerdo de la sección 11). | `/pairing-codes` |
| `COOKIE_SECURE` | Opcional. Por defecto se detecta automáticamente por protocolo HTTPS / `x-forwarded-proto`. | `false` |

> **Seguridad:** nunca colocar `OVENBIRD_CLIENT_SECRET` ni `JWT_SECRET` en variables del frontend. El JWT de sesión se guarda únicamente en una cookie `httpOnly` gestionada por el BFF.

---

## Ejecución local

```bash
# 1. Copiar variables de entorno y editar las URLs del backend/Ovenbird
cp .env.example .env.local

# 2. Instalar dependencias (incluye ./ovenbird-react-1.0.0.tgz)
npm install

# 3. Desarrollo local
npm run dev
# Disponible en http://localhost:3000

# 4. Build y ejecución en modo producción local
npm run build
npm start
```

## Ejecución con Docker

```bash
# Levantar el frontend en http://localhost:3000
docker compose up --build
```

Si el backend corre en tu máquina host en el puerto `3001`, el `docker-compose.yml` ya apunta `API_URL` a `http://host.docker.internal:3001/api/v1`. Recordá registrar `http://localhost:3000` en `allowedOrigins` del tenant de Ovenbird.

---

## Cómo probar los flujos

### 1. Flujo común obligatorio
1. Ir a `/registro`, crear una cuenta (nombre, email y contraseña ≥ 8 caracteres). Al registrarse, se guarda la cookie `httpOnly` y redirige a `/mascotas`.
2. En `/mascotas`, crear una mascota con **Agregar mascota**.
3. Hacer clic en **Vincular collar** en la tarjeta de la mascota:
   - Se solicita el código de emparejamiento (`POST /pairing-codes`) y se muestra con su vencimiento e instrucciones para **Ovenbird Smart**.
   - Mientras el código sigue vigente, la app consulta `GET /devices` cada 5 segundos hasta detectar un collar disponible (`petId = null`).
   - Al elegir **Vincular**, se ejecuta `PUT /pets/{petId}/device` y se invalidan las queries de mascotas y dispositivos.
4. Con al menos un collar vinculado se montan `OvenbirdProvider` y `DeviceMap` (`POST /embed-token` sin cuerpo) y `useDeviceStatus` para la mascota seleccionada (mostrando conexión con `OnlineBadge`, batería con `BatteryIndicator` y última vez visto).
5. Entrar a **Detalle** (`/mascotas/[petId]`) para editar, desvincular collar o eliminar la mascota.

### 2. Variante Grupo 5 (`history-routes`)
- Al cargar la aplicación se consulta `GET /api/v1/capabilities`.
- Solo si `variants` incluye `"history-routes"` se habilitan los accesos a **Recorridos** y **Estadísticas** en el detalle de cada mascota:
  - `/mascotas/[petId]/recorridos`: listado paginado (últimos 30 días por defecto), distancia, duración y estado (`En curso` / `Finalizado`).
  - `/mascotas/[petId]/recorridos/[tripId]`: mapa histórico (`TripMap`, cargado solo en cliente) con polyline, marcadores de inicio/fin y `fitBounds`.
  - `/mascotas/[petId]/estadisticas`: selector **Día / Semana**, filtro de fechas, envío automático de zona horaria del navegador (fallback `America/Argentina/Buenos_Aires`) y tabla/resumen incluyendo períodos en cero.

### 3. Prueba cruzada con otro backend (interoperabilidad)
1. Cambiar únicamente `API_URL` en `.env.local` a la URL `/api/v1` del otro grupo (y `NEXT_PUBLIC_OVENBIRD_URL` si corresponde).
2. Verificar login, CRUD de mascotas, pairing y mapa en vivo.
3. Si el backend del otro grupo no anuncia `"history-routes"` en `/capabilities` (o responde `404`), el frontend oculta automáticamente las pantallas de la variante y funciona en modo base.

---

## Pruebas automatizadas

```bash
# Pruebas unitarias (URLs, allowlist BFF, errores RFC 9457, validaciones Zod, formatos)
npm test

# Verificación de tipos y linter
npm run typecheck
npm run lint

# Prueba E2E con Playwright (modo simulado por defecto)
npm run test:e2e

# Prueba E2E contra backend real
E2E_LIVE=true E2E_EMAIL=usuario@mail.com E2E_PASSWORD=tu_clave npm run test:e2e
```

---

## Decisiones técnicas clave

- **BFF en Next.js (`/api/auth/*`, `/api/bff/[...path]`)**: guarda el JWT en cookie `httpOnly` (`SameSite=Lax`, `Path=/`, `Secure` en HTTPS) para que el JavaScript del navegador no pueda leer el token (`localStorage` descartado). Incluye una allowlist estricta de rutas del contrato y validación de `Origin` contra CSRF en operaciones mutantes. La autorización real siempre la hace NestJS.
- **TanStack Query vs. Context**: todos los datos remotos (mascotas, dispositivos, recorridos, estadísticas, capabilities) viven en TanStack Query con invalidación en `onSuccess`. `Context` se reserva únicamente para notificaciones globales de UI (`ToastContext`).
- **Formik + Zod**: Formik gestiona estado, `touched`, errores y envío; Zod declara las reglas de validación reutilizables. NestJS revalida siempre en el servidor.
- **`DeviceMap` + `TripMap`**: `DeviceMap` (`@ovenbird/react`) resuelve la ubicación y estado en vivo desde Ovenbird; `TripMap` (Leaflet cliente) dibuja las polylines históricas persistidas por el backend del Grupo 5.

---

## Documentación de referencia

Los documentos originales de especificación y consigna se encuentran en [`docs/`](./docs/).

