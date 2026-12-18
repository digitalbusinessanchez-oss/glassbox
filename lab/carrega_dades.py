"""Carrega les dades de prova al laboratori (no forma part de GlassBox).

Fa servir el token "owner" de l'emulador, que actua com a administrador i
salta les regles. Només funciona contra l'emulador local, mai contra Firebase.
Ús: python3 lab/carrega_dades.py vulnerable|endurida
"""
import json
import os
import sys

import requests

DB = "http://127.0.0.1:9000/.json?ns=demo-glassbox-default-rtdb"

config = sys.argv[1] if len(sys.argv) > 1 else "vulnerable"
ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seed", f"dades.{config}.json")
with open(ruta, encoding="utf-8") as f:
    dades = json.load(f)

sessio = requests.Session()
sessio.trust_env = False  # directe a 127.0.0.1, sense proxy del sistema
r = sessio.put(DB, json=dades, headers={"Authorization": "Bearer owner"}, timeout=10)
print(f"Dades de prova ({config}) carregades: HTTP {r.status_code}")
r.raise_for_status()
