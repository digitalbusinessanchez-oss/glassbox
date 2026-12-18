"""Comprovació dels permisos de l'entorn endurit (feedback de l'E3, tasca T08).

Crea dos usuaris de prova a l'emulador d'Auth (un normal i un administrador),
prova què pot fer cadascun, i també un visitant anònim, contra les regles
endurides i ho compara amb el que s'espera.
- Les contrasenyes són aleatòries i no es mostren enlloc.
- El token d'inici de sessió va al paràmetre ?auth= de l'API REST de la base de
  dades (amb la capçalera Authorization l'emulador el tracta com a administrador
  i se salta les regles). El client segur l'oculta al registre: auth=[ocult].
Ús (amb el laboratori endurit en marxa):  python lab/comprova_permisos.py
"""
import json
import os
import secrets
import sys
from datetime import datetime

ARREL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ARREL)

from glassbox.evidencies import Registre  # noqa: E402
from glassbox.guardia import ClientSegur  # noqa: E402

AUTH = "http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1"
DB = "http://127.0.0.1:9000"
NS = "demo-glassbox-default-rtdb"
PRODUCTE = {"nom": "Producte de prova (permisos)", "preu": 9.95, "imatge": "/img/dau-d20.svg"}


def url(ruta, token=None):
    return f"{DB}/{ruta}.json?ns={NS}" + (f"&auth={token}" if token else "")


def crea_usuari(client):
    """Alta d'un usuari a l'emulador d'Auth. Retorna (uid, token)."""
    r, _ = client.peticio("POST", f"{AUTH}/accounts:signUp?key=fake-api-key", json={
        "email": f"prova-{secrets.token_hex(4)}@lab.test",
        "password": secrets.token_urlsafe(16),
        "returnSecureToken": True,
    })
    if r is None or r.status_code != 200:
        sys.exit("No s'ha pogut crear l'usuari de prova: el laboratori endurit està en marxa?")
    dades = r.json()
    return dades["localId"], dades["idToken"]


def main():
    os.makedirs(os.path.join(ARREL, "evidencies"), exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    ruta_reg = os.path.join("evidencies", f"permisos_endurida_{marca}.jsonl")
    reg = Registre(os.path.join(ARREL, ruta_reg))
    client = ClientSegur(["127.0.0.1"], "laboratori", 5, reg)

    # Preparació: un usuari normal i un administrador (el seu UID s'afegeix a /admins)
    uid_normal, token_normal = crea_usuari(client)
    uid_admin, token_admin = crea_usuari(client)
    client.peticio("PUT", url(f"admins/{uid_admin}"), json=True, headers={"Authorization": "Bearer owner"})

    casos = [
        # (id, qui, token, mètode, ruta, cos, esperat, descripció)
        ("P01", "anònim", None, "GET", "cataleg", None, 200, "llegir /cataleg"),
        ("P02", "anònim", None, "GET", "admins", None, 401, "llegir /admins"),
        ("P03", "anònim", None, "PUT", "cataleg/prova_permisos", PRODUCTE, 401, "crear un producte"),
        ("P04", "usuari normal", token_normal, "PUT", "cataleg/prova_permisos", PRODUCTE, 401, "crear un producte"),
        ("P05", "usuari normal", token_normal, "GET", "admins", None, 401, "llegir /admins"),
        ("P06", "administrador", token_admin, "PUT", "cataleg/prova_permisos", PRODUCTE, 200, "crear un producte vàlid"),
        ("P07", "administrador", token_admin, "PUT", "cataleg/prova_preu", dict(PRODUCTE, preu=-5), 401, "preu negatiu"),
        ("P08", "administrador", token_admin, "PUT", "cataleg/prova_camp", dict(PRODUCTE, descompte=10), 401, "camp que no existeix"),
        ("P09", "administrador", token_admin, "PUT", "cataleg/prova_imatge", dict(PRODUCTE, imatge="https://cdn.example.net/x.jpg"), 401, "imatge externa"),
        ("P10", "administrador", token_admin, "DELETE", "cataleg/prova_permisos", None, 200, "esborrar el producte de prova"),
    ]

    print("[Permisos] laboratori endurit · usuaris de prova creats a l'emulador d'Auth "
          "(contrasenyes aleatòries, no es mostren)")
    print(f" {'CAS':<4} {'QUI':<14} {'OPERACIÓ':<30} {'ESPERAT':>7} {'OBTINGUT':>9}  RESULTAT")
    resultats, correctes = [], 0
    for cas, qui, token, metode, ruta, cos, esperat, desc in casos:
        kwargs = {"json": cos} if cos is not None else {}
        r, n = client.peticio(metode, url(ruta, token), **kwargs)
        obtingut = r.status_code if r is not None else None
        ok = obtingut == esperat
        correctes += ok
        resultats.append({"cas": cas, "qui": qui, "operacio": f"{metode} /{ruta}", "descripcio": desc,
                          "esperat": esperat, "obtingut": obtingut, "correcte": ok, "evidencia": n})
        print(f" {cas:<4} {qui:<14} {desc:<30} {esperat:>7} {str(obtingut):>9}  {'OK' if ok else 'FALLA'}")

    # Neteja: el laboratori queda com estava
    client.peticio("DELETE", url(f"admins/{uid_admin}"), headers={"Authorization": "Bearer owner"})

    os.makedirs(os.path.join(ARREL, "sortida"), exist_ok=True)
    with open(os.path.join(ARREL, "sortida", "permisos_endurida.json"), "w", encoding="utf-8") as f:
        json.dump({"registre": ruta_reg, "correctes": correctes, "total": len(casos), "casos": resultats},
                  f, ensure_ascii=False, indent=2)
    print(f" {correctes}/{len(casos)} casos com s'esperava · registre: {ruta_reg} ({reg.n} entrades)")
    sys.exit(0 if correctes == len(casos) else 1)


if __name__ == "__main__":
    main()
