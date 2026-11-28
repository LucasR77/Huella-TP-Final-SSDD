"""Empareja un collar simulado en el proyecto de backend/.env y guarda su bridgeToken.

Usa solo endpoints documentados: POST /v1/auth/token, POST /v1/pairing/codes
y POST /v1/app/pair. Lee las credenciales de ../backend/.env (no las imprime).
Guarda DEVICE_ID y BRIDGE_TOKEN en .bridge.env (no subir al repo).
"""
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(HERE, "..", "backend", ".env")
OUT_PATH = os.path.join(HERE, ".bridge.env")
CTX = ssl._create_unverified_context()


def load_env(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


def post(base, path, body, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(
        base + path, data=json.dumps(body).encode(), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=15) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw


env = load_env(ENV_PATH)
base = env.get("OVENBIRD_URL", "https://iotplatform.ovenbirdconsulting.com.ar").rstrip("/")

st, res = post(base, "/v1/auth/token", {
    "grantType": "client_credentials",
    "clientId": env["OVENBIRD_CLIENT_ID"],
    "clientSecret": env["OVENBIRD_CLIENT_SECRET"],
})
if st != 200:
    sys.exit(f"[ERROR] auth -> {st}: {res}")
access = res["accessToken"]
print("[ok] credenciales validas")

st, res = post(base, "/v1/pairing/codes", {"label": "Simulador recorrido"}, access)
if st not in (200, 201):
    sys.exit(f"[ERROR] pairing/codes -> {st}: {res}")
code = res["code"]
print("[ok] codigo de emparejamiento generado")

uid = "SIM00000G5A1"
st, res = post(base, "/v1/app/pair", {
    "code": code,
    "productId": "ob.lora.unit",
    "uid": uid,
    "name": "Collar Simulado G5",
})
if st not in (200, 201):
    sys.exit(f"[ERROR] app/pair -> {st}: {res}")

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(f"DEVICE_ID={res['deviceId']}\nBRIDGE_TOKEN={res['bridgeToken']}\n")
os.chmod(OUT_PATH, 0o600)
print(f"[ok] dispositivo emparejado: {res['deviceId']}")
print(f"[ok] guardado en {OUT_PATH}")

