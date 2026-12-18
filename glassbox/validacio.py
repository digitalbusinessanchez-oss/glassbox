"""Compara el que detecta GlassBox amb la llista de referència del laboratori."""


def compara(resultats, esperats):
    detectats = {r["tipus"] for r in resultats["resultats"]}
    esperats = set(esperats)
    return {
        "encerts": sorted(detectats & esperats),
        "falsos_positius": sorted(detectats - esperats),
        "falsos_negatius": sorted(esperats - detectats),
    }
