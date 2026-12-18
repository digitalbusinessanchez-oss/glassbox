"""Detectors: passen de les observacions als vectors amb els criteris E, V, U, A, H.

Cada tipus de vector té fixats els valors de E, V, U i A (de 0 a 5) i el motiu
de cada valor, perquè la justificació sigui traçable (R03). H (historial
d'errors) es calcula a partir del registre: respostes 5xx del mateix servei.
Tot vector surt amb estat "sospita": només passa a "confirmada" amb una PoC
reproduïda manualment al laboratori.
"""
import json
from urllib.parse import urlparse

# tipus: (E, V, U, A, títol, motius dels criteris)
CATALEG = {
    "escriptura_anonima": (5, 5, 5, 5, "Escriptura anònima a /cataleg", {
        "E": "la base de dades accepta l'escriptura sense credencials",
        "V": "regles obertes (.write: true), configuració insegura coneguda",
        "U": "l'atacant decideix tot el contingut que es desa",
        "A": "no cal cap autenticació"}),
    "lectura_arrel_anonima": (5, 4, 0, 5, "Lectura anònima de tota la base de dades", {
        "E": "l'arrel es pot llegir sense credencials",
        "V": "regla .read a l'arrel; exposa nodes interns com /admins",
        "U": "no hi ha entrada de l'usuari",
        "A": "no cal cap autenticació"}),
    "sink_innerhtml": (5, 3, 4, 0, "Pinta dades amb innerHTML", {
        "E": "l'script es carrega a la web pública",
        "V": "patró conegut d'XSS al DOM",
        "U": "pinta dades que venen de la base de dades",
        "A": "no hi intervé l'autenticació"}),
    "login_contrasenya": (5, 0, 2, 4, "Login d'administrador amb correu i contrasenya", {
        "E": "la pàgina de login és pública",
        "V": "cap vulnerabilitat coneguda per si sola",
        "U": "només hi ha el camp de correu i contrasenya",
        "A": "un sol factor, exposat a pesca i força bruta"}),
    "sense_csp": (5, 3, 0, 0, "Sense capçalera Content-Security-Policy", {
        "E": "afecta totes les pàgines públiques",
        "V": "manca una capçalera de seguretat que frena l'XSS",
        "U": "no hi ha entrada de l'usuari",
        "A": "no hi intervé l'autenticació"}),
    "imatges_externes": (5, 2, 0, 0, "Imatges enllaçades des de dominis externs", {
        "E": "es mostren a qualsevol visitant",
        "V": "el tercer pot canviar o retirar la imatge",
        "U": "no hi ha entrada de l'usuari",
        "A": "no hi intervé l'autenticació"}),
    "fonts_externes": (5, 1, 0, 0, "Fonts carregades de Google Fonts", {
        "E": "es carreguen a cada visita",
        "V": "només privacitat (IP i referer a un tercer)",
        "U": "no hi ha entrada de l'usuari",
        "A": "no hi intervé l'autenticació"}),
}

DOMINIS_FONTS = {"fonts.googleapis.com", "fonts.gstatic.com"}


def _errors_5xx_per_host(ruta_registre):
    compte = {}
    with open(ruta_registre, encoding="utf-8") as f:
        for linia in f:
            e = json.loads(linia)
            if e.get("tipus") == "peticio" and e.get("estat", 0) >= 500:
                host = urlparse(e["url"]).netloc
                compte[host] = compte.get(host, 0) + 1
    return compte


def _valor_h(errors):
    if errors == 0:
        return 0
    return 2 if errors <= 2 else 4


def genera_vectors(obs, ruta_registre):
    errors = _errors_5xx_per_host(ruta_registre)
    trobats = []  # (tipus, actiu, detall, evidencies)

    if not obs["capcaleres_seguretat"].get("content-security-policy"):
        trobats.append(("sense_csp", obs["pagines"][0]["url"], "la portada no envia CSP",
                        [obs["capcaleres_seguretat"]["evidencia"]]))

    imatges = sorted({r["domini"] for r in obs["recursos_externs"] if r["tipus"] == "imatge"})
    if imatges:
        ev = sorted({r["evidencia"] for r in obs["recursos_externs"] if r["tipus"] == "imatge"})
        trobats.append(("imatges_externes", obs["pagines"][0]["url"], "dominis: " + ", ".join(imatges), ev))

    fonts = [r for r in obs["recursos_externs"] if r["domini"] in DOMINIS_FONTS]
    if fonts:
        trobats.append(("fonts_externes", obs["pagines"][0]["url"], "fonts.googleapis.com",
                        sorted({r["evidencia"] for r in fonts})))

    for p in obs["patrons_js"]:
        tipus = "sink_innerhtml" if p["patro"] == "innerhtml" else "login_contrasenya"
        trobats.append((tipus, p["script"], "línies " + ", ".join(map(str, p["linies"])), [p["evidencia"]]))

    bd = obs.get("base_dades") or {}
    if bd.get("lectura_arrel", {}).get("estat") == 200:
        claus = bd["lectura_arrel"]["claus"]
        trobats.append(("lectura_arrel_anonima", "/", "claus visibles: " + ", ".join(claus),
                        [bd["lectura_arrel"]["evidencia"]]))
    if bd.get("escriptura_cataleg", {}).get("estat") == 200:
        trobats.append(("escriptura_anonima", "/cataleg", "PUT anònim acceptat (200) i esborrat després",
                        [bd["escriptura_cataleg"]["evidencia"]]))

    vectors = []
    for i, (tipus, actiu, detall, ev) in enumerate(trobats, start=1):
        E, V, U, A, titol, motius = CATALEG[tipus]
        host = urlparse(actiu).netloc if actiu.startswith("http") else "db"
        H = _valor_h(errors.get(host, 0))
        motius = dict(motius, H=f"{errors.get(host, 0)} respostes 5xx d'aquest servei durant l'execució")
        vectors.append({
            "id": f"V{i:02d}", "tipus": tipus, "titol": titol, "actiu": actiu, "detall": detall,
            "criteris": {"E": E, "V": V, "U": U, "A": A, "H": H},
            "motius": motius, "evidencies": ev, "estat": "sospita",
        })
    return vectors
