"""Ingesta (R01, R06): recull dades de l'objectiu i genera el dataset JSON.

Fonts que fem servir:
- portada i pàgines enllaçades del mateix domini (només GET);
- capçaleres HTTP de seguretat;
- recursos i enllaços externs (es registren, però no s'hi fa cap petició);
- scripts propis (es descarreguen i es busquen patrons insegurs);
- rutes comunes (robots.txt, sitemap.xml, admin.html, /__/firebase/init.json...);
- regles de la base de dades: NOMÉS en mode laboratori.
"""
import hashlib
import re
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from . import detectors
from .guardia import PeticioBloquejada

CAPCALERES_SEGURETAT = [
    "content-security-policy", "strict-transport-security", "x-content-type-options",
    "x-frame-options", "referrer-policy",
]
RUTES_COMUNES = [
    "/robots.txt", "/sitemap.xml", "/admin.html", "/admin", "/login.html",
    "/__/firebase/init.json", "/firebase.json", "/database.rules.json",
]
MAX_PAGINES = 20

PATRONS_JS = {
    "innerhtml": re.compile(r"\.innerHTML\s*\+?=|insertAdjacentHTML\s*\("),
    "login_contrasenya": re.compile(r"signInWithEmailAndPassword|accounts:signInWithPassword"),
}


def _domini(url):
    return urlparse(url).hostname or ""


def _linies(text, patro):
    # Es salten les línies de comentari (// o *) perquè no compten com a codi
    return [i for i, l in enumerate(text.splitlines(), start=1)
            if not l.strip().startswith(("//", "*", "/*")) and patro.search(l)]


def executa(client, objectiu, nom_objectiu, ruta_registre):
    web = objectiu["web"].rstrip("/")
    host_web = _domini(web)
    obs = {  # observacions: el que hem vist, tal qual
        "pagines": [], "scripts": [], "recursos_externs": [], "enllacos_externs": [],
        "capcaleres_seguretat": {}, "rutes_comunes": [], "config_firebase": None,
        "patrons_js": [], "base_dades": None,
    }

    # 1. Portada: capçaleres i hash per detectar respostes "falses" (soft 404)
    portada, n_portada = client.get(web + "/")
    if portada is None:
        raise SystemExit(f"No s'ha pogut connectar amb {web}")
    hash_portada = hashlib.sha256(portada.content).hexdigest()
    for c in CAPCALERES_SEGURETAT:
        obs["capcaleres_seguretat"][c] = portada.headers.get(c)
    obs["capcaleres_seguretat"]["evidencia"] = n_portada

    # 2. Rutes comunes. Les pàgines HTML que existeixen s'afegeixen al rastreig
    pendents = [web + "/"]
    ja_demanades = {web + "/": (portada, n_portada)}
    for ruta in RUTES_COMUNES:
        r, n = client.get(web + ruta)
        if r is None:
            continue
        ja_demanades[web + ruta] = (r, n)
        igual_portada = hashlib.sha256(r.content).hexdigest() == hash_portada
        obs["rutes_comunes"].append(
            {"ruta": ruta, "estat": r.status_code, "igual_que_portada": igual_portada, "evidencia": n})
        if r.status_code == 200 and not igual_portada and "html" in r.headers.get("content-type", ""):
            pendents.append(web + ruta)
        if ruta == "/__/firebase/init.json" and r.status_code == 200:
            try:
                cfg = r.json()
                obs["config_firebase"] = {
                    "projectId": cfg.get("projectId"),
                    "databaseURL": cfg.get("databaseURL"),
                    "authDomain": cfg.get("authDomain"),
                    "apiKey_present": bool(cfg.get("apiKey")),  # pública per disseny: no la desem
                    "evidencia": n,
                }
            except ValueError:
                pass

    # 3. Rastreig del mateix domini (amplada, màxim MAX_PAGINES)
    vistes = set()
    while pendents and len(vistes) < MAX_PAGINES:
        url = pendents.pop(0)
        if url in vistes:
            continue
        vistes.add(url)
        r, n = ja_demanades[url] if url in ja_demanades else client.get(url)
        if r is None:
            continue
        obs["pagines"].append({"url": url, "estat": r.status_code, "evidencia": n})
        if "html" not in r.headers.get("content-type", ""):
            continue
        sopa = BeautifulSoup(r.text, "html.parser")
        for etiqueta, atribut, tipus in [("img", "src", "imatge"), ("script", "src", "script"),
                                          ("link", "href", "full_estil_o_font")]:
            for el in sopa.find_all(etiqueta):
                src = el.get(atribut)
                if not src:
                    continue
                absoluta = urljoin(url, src)
                if _domini(absoluta) != host_web:
                    obs["recursos_externs"].append(
                        {"url": absoluta, "domini": _domini(absoluta), "tipus": tipus, "pagina": url, "evidencia": n})
                elif tipus == "script" and absoluta not in obs["scripts"]:
                    obs["scripts"].append(absoluta)
        for a in sopa.find_all("a", href=True):
            absoluta = urljoin(url, a["href"]).split("#")[0]
            if _domini(absoluta) == host_web:
                pendents.append(absoluta)
            elif absoluta.startswith("http"):
                # Enllaç extern (p. ex. wa.me): es desa però NO es demana mai
                obs["enllacos_externs"].append({"url": absoluta, "pagina": url})

    # 4. Scripts propis: es descarreguen i es busquen patrons insegurs
    for url in obs["scripts"]:
        r, n = client.get(url)
        if r is None or r.status_code != 200:
            continue
        for nom, patro in PATRONS_JS.items():
            linies = _linies(r.text, patro)
            if linies:
                obs["patrons_js"].append({"patro": nom, "script": url, "linies": linies, "evidencia": n})

    # 5. Regles de la base de dades: només al laboratori
    if objectiu["mode"] == "laboratori" and objectiu.get("db"):
        obs["base_dades"] = _prova_regles(client, objectiu)

    vectors = detectors.genera_vectors(obs, client.registre.ruta)
    return {
        "versio": "0.1",
        "objectiu": nom_objectiu,
        "mode": objectiu["mode"],
        "web": web,
        "data": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "registre": ruta_registre,
        "observacions": obs,
        "vectors": vectors,
    }


def _prova_regles(client, objectiu):
    db, ns = objectiu["db"].rstrip("/"), objectiu["db_ns"]
    res = {}
    # Lectura anònima de l'arrel (shallow: només les claus de primer nivell)
    r, n = client.get(f"{db}/.json?shallow=true&ns={ns}")
    res["lectura_arrel"] = {"estat": getattr(r, "status_code", None), "evidencia": n,
                            "claus": sorted(r.json().keys()) if r is not None and r.status_code == 200 and r.json() else []}
    # Escriptura anònima d'un node de prova nou a /cataleg (no toca cap producte)
    url = f"{db}/cataleg/glassbox_prova.json?ns={ns}"
    try:
        r, n = client.peticio("PUT", url, json={"nom": "prova GlassBox", "preu": 1})
        res["escriptura_cataleg"] = {"estat": getattr(r, "status_code", None), "evidencia": n}
        if r is not None and r.status_code == 200:
            _, n_del = client.peticio("DELETE", url)  # deixem el laboratori com estava
            res["escriptura_cataleg"]["neteja"] = n_del
    except PeticioBloquejada as e:
        res["escriptura_cataleg"] = {"estat": None, "bloquejada": str(e)}
    return res
