"""Monitor en vivo del collar simulado, directo desde Ovenbird Cloud.

Lee las credenciales de ../backend/.env y el dispositivo de .bridge.env.
Uso:  python3 monitor.py          (se actualiza cada 2 s, Ctrl+C para salir)
      python3 monitor.py --once   (imprime una sola vez)
"""
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def load_env(path):
    out = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    out[k.strip()] = v.strip()
    return out


backend = load_env(os.path.join(HERE, "..", "backend", ".env"))
bridge = load_env(os.path.join(HERE, ".bridge.env"))
BASE_URL = backend.get("OVENBIRD_URL", "https://iotplatform.ovenbirdconsulting.com.ar").rstrip("/")
DEVICE_ID = bridge.get("DEVICE_ID")
if not DEVICE_ID or "OVENBIRD_CLIENT_ID" not in backend:
    sys.exit("Falta .bridge.env (corre emparejar_simulador.py) o backend/.env")


def request(path, body=None, token=None):
    headers = {}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(
        BASE_URL + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers=headers,
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def get_token():
    return request("/v1/auth/token", {
        "grantType": "client_credentials",
        "clientId": backend["OVENBIRD_CLIENT_ID"],
        "clientSecret": backend["OVENBIRD_CLIENT_SECRET"],
    })["accessToken"]


def show(status):
    dps = status.get("dps", {})
    loc = dps.get("location", {}).get("value", {})
    bat = dps.get("battery_pct", {}).get("value", "N/A")
    print("=" * 50)
    print("  MONITOR EN VIVO - COLLAR SIMULADO")
    print("=" * 50)
    print(f"  Dispositivo : {DEVICE_ID}")
    print(f"  Estado      : {'EN LINEA' if status.get('online') else 'DESCONECTADO'}")
    print(f"  Bateria     : {bat}%")
    print(f"  Latitud     : {loc.get('lat')}")
    print(f"  Longitud    : {loc.get('lon')}")
    print(f"  Fix GPS     : {loc.get('fix')}")
    print(f"  Hora pos.   : {dps.get('location', {}).get('ts', 'N/A')}")
    print(f"  Ultima vez  : {status.get('lastSeenAt', 'N/A')}")
    print("=" * 50)


if __name__ == "__main__":
    token = get_token()
    once = "--once" in sys.argv
    try:
        while True:
            try:
                status = request(f"/v1/devices/{DEVICE_ID}/status", token=token)
            except Exception:
                token = get_token()
                status = request(f"/v1/devices/{DEVICE_ID}/status", token=token)
            if not once:
                os.system("cls" if os.name == "nt" else "clear")
            show(status)
            if once:
                break
            print("Ctrl+C para salir.")
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nMonitor detenido.")
