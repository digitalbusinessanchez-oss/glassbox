"""Motor de puntuació (R02, R03, R07). Fórmula definida a l'E2:

    puntuació = 20 × (0,30·E + 0,25·V + 0,20·U + 0,15·A + 0,10·H)

E, V, U, A i H van de 0 a 5, per tant la puntuació va de 0 a 100.
P1 >= 70 (es valida primer) · P2 de 40 a 69 · P3 < 40.
Els pesos són fixos i l'ordre és estable: mateix dataset, mateix resultat.
"""
import hashlib
import json

PESOS = {"E": 0.30, "V": 0.25, "U": 0.20, "A": 0.15, "H": 0.10}
VERSIO_PESOS = "E2-v1"
NOMS = {"E": "exposició sense autenticació", "V": "vulnerabilitat o configuració insegura",
        "U": "entrada controlada per l'usuari", "A": "autenticació feble", "H": "historial d'errors"}


def puntua(criteris):
    for c in PESOS:
        if not 0 <= criteris[c] <= 5:
            raise ValueError(f"{c} ha d'anar de 0 a 5")
    return round(20 * sum(PESOS[c] * criteris[c] for c in PESOS), 1)


def prioritat(punts):
    if punts >= 70:
        return "P1"
    if punts >= 40:
        return "P2"
    return "P3"


def justificacio(vector, punts):
    parts = [f"{c}{vector['criteris'][c]} ({NOMS[c]}: {vector['motius'][c]})" for c in PESOS]
    return f"{punts} punts = 20 × (" + " + ".join(
        f"{PESOS[c]:.2f}·{vector['criteris'][c]}" for c in PESOS) + "). " + "; ".join(parts) + "."


def puntua_dataset(dataset):
    resultats = []
    for v in dataset["vectors"]:
        p = puntua(v["criteris"])
        resultats.append({
            "id": v["id"], "tipus": v["tipus"], "titol": v["titol"], "actiu": v["actiu"],
            "puntuacio": p, "prioritat": prioritat(p), "criteris": v["criteris"],
            "justificacio": justificacio(v, p), "evidencies": v["evidencies"], "estat": v["estat"],
        })
    # Ordre estable: puntuació de més a menys i, si empaten, pel tipus i l'id
    resultats.sort(key=lambda r: (-r["puntuacio"], r["tipus"], r["id"]))
    origen = hashlib.sha256(json.dumps(dataset["vectors"], sort_keys=True).encode()).hexdigest()
    return {"versio_pesos": VERSIO_PESOS, "sha256_vectors_entrada": origen, "resultats": resultats}
