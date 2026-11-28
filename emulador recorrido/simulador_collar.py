import urllib.request
import json
import ssl
import time
import re
import os
import sys

ctx = ssl._create_unverified_context()

BASE_URL = "https://iotplatform.ovenbirdconsulting.com.ar"
_env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".bridge.env")
if os.path.exists(_env_file):
    with open(_env_file, encoding="utf-8") as _f:
        for _line in _f:
            if "=" in _line and not _line.startswith("#"):
                _k, _v = _line.strip().split("=", 1)
                os.environ.setdefault(_k, _v)

BRIDGE_TOKEN = os.environ.get("BRIDGE_TOKEN", "")
DEVICE_ID = os.environ.get("DEVICE_ID", "f182a567-846c-4c87-80c8-e8dac6d13889")
if not BRIDGE_TOKEN:
    sys.exit("Falta BRIDGE_TOKEN. Ejecutalo asi: BRIDGE_TOKEN=xxxx python3 simulador_collar.py")
GPX_FILE = os.environ.get("GPX_FILE", "ruta-mar-del-plata.gpx")

def parse_gpx(file_path):
    if not os.path.exists(file_path):
        print(f"Error: no se encuentra el archivo {file_path}")
        sys.exit(1)
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Extraer pares de lat y lon del GPX
    points = re.findall(r'<trkpt\s+lat="([^"]+)"\s+lon="([^"]+)"', content)
    return [(float(lat), float(lon)) for lat, lon in points]

def send_telemetry(seq, lat, lon, battery_pct):
    url = f"{BASE_URL}/v1/ingest"
    payload = {
        "reports": [
            {
                "seq": seq,
                "ts": int(time.time()),
                "dps": {
                    "location": {
                        "lat": lat,
                        "lon": lon,
                        "fix": "3d",
                        "hdop": 1.1
                    },
                    "battery_pct": battery_pct,
                    "collar_online": True,
                    "link_rssi_dbm": -68,
                    "link_snr_db": 9
                }
            }
        ]
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {BRIDGE_TOKEN}"
        }
    )
    with urllib.request.urlopen(req, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8"))

if __name__ == "__main__":
    print("==================================================")
    print("  SIMULADOR DEL COLLAR EN MOVIMIENTO (LADO IZQ)  ")
    print("==================================================")
    print(f"Dispositivo : {DEVICE_ID} (Collar Simulado G5)")
    print(f"Cargando ruta desde {GPX_FILE}...")
    route = parse_gpx(GPX_FILE)
    print(f"[✓] {len(route)} puntos de GPS cargados con éxito.\n")
    print("Iniciando transmisión de telemetría...")
    print("Presiona Ctrl + C para detener el paseo.\n")

    seq = int(time.time())  # creciente entre ejecuciones: el cloud descarta seq repetidos
    battery = 95
    idx = 0

    try:
        while True:
            lat, lon = route[idx]
            res = send_telemetry(seq, lat, lon, battery)
            
            print(f"[Paso {idx + 1:02d}/{len(route)}] Telemetría #{seq:03d} enviada -> Lat: {lat:.6f}, Lon: {lon:.6f} | Bat: {battery}% | Status: OK")
            
            seq += 1
            idx = (idx + 1) % len(route) # Vuelve al inicio del paseo al terminar
            if seq % 5 == 0 and battery > 10:
                battery -= 1 # Simula un consumo paulatino de batería

            # Pausa de 4 segundos entre puntos para que se aprecie el movimiento
            time.sleep(4)
    except KeyboardInterrupt:
        print("\n[!] Simulación detenida.")
