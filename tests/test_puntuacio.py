"""R02, R03 i R07: fórmula, prioritats, justificació i determinisme."""
import json
import random

import pytest

from glassbox import puntuacio


def criteris(E, V, U, A, H):
    return {"E": E, "V": V, "U": U, "A": A, "H": H}


def test_exemples_de_l_e2():
    # Regles que accepten escriptures sense login: E5 V5 U5 A5 H0 = 90 (P1)
    assert puntuacio.puntua(criteris(5, 5, 5, 5, 0)) == 90
    # Login amb només correu i contrasenya: E5 V0 U2 A4 H0 = 50 (P2)
    assert puntuacio.puntua(criteris(5, 0, 2, 4, 0)) == 50


@pytest.mark.parametrize("c, punts, prioritat", [
    (criteris(5, 5, 3, 1, 0), 70, "P1"),   # límit inferior de P1
    (criteris(5, 5, 3, 0, 1), 69, "P2"),   # just per sota
    (criteris(5, 2, 0, 0, 0), 40, "P2"),   # límit inferior de P2
    (criteris(5, 1, 1, 0, 0), 39, "P3"),   # just per sota
])
def test_llindars_de_prioritat(c, punts, prioritat):
    p = puntuacio.puntua(c)
    assert p == punts
    assert puntuacio.prioritat(p) == prioritat


def test_criteri_fora_de_rang():
    with pytest.raises(ValueError):
        puntuacio.puntua(criteris(6, 0, 0, 0, 0))


def _dataset_coneguts():
    motius = {c: "prova" for c in "EVUAH"}
    tipus = [("escriptura_anonima", (5, 5, 5, 5, 0)), ("lectura_arrel_anonima", (5, 4, 0, 5, 0)),
             ("sink_innerhtml", (5, 3, 4, 0, 0)), ("login_contrasenya", (5, 0, 2, 4, 0)),
             ("sense_csp", (5, 3, 0, 0, 0)), ("imatges_externes", (5, 2, 0, 0, 0)),
             ("fonts_externes", (5, 1, 0, 0, 0))]
    return [{"id": f"V{i:02d}", "tipus": t, "titol": t, "actiu": "/", "criteris": criteris(*c),
             "motius": motius, "evidencies": [1], "estat": "sospita"} for i, (t, c) in enumerate(tipus, 1)]


def test_ordre_esperat_amb_vectors_coneguts():
    res = puntuacio.puntua_dataset({"vectors": _dataset_coneguts()})["resultats"]
    assert [r["tipus"] for r in res] == ["escriptura_anonima", "lectura_arrel_anonima", "sink_innerhtml",
                                        "login_contrasenya", "sense_csp", "imatges_externes", "fonts_externes"]
    assert [r["puntuacio"] for r in res] == [90, 65, 61, 50, 45, 40, 35]


def test_cada_resultat_porta_justificacio_amb_els_cinc_criteris():
    for r in puntuacio.puntua_dataset({"vectors": _dataset_coneguts()})["resultats"]:
        for c in ["E", "V", "U", "A", "H"]:
            assert f"{c}{r['criteris'][c]} (" in r["justificacio"]


def test_determinisme_mateix_input_mateix_output():
    vectors = _dataset_coneguts()
    a = json.dumps(puntuacio.puntua_dataset({"vectors": vectors}), sort_keys=True)
    b = json.dumps(puntuacio.puntua_dataset({"vectors": vectors}), sort_keys=True)
    assert a == b
    # L'ordre dels resultats no depèn de l'ordre en què arriben els vectors
    barrejats = vectors[:]
    random.Random(1).shuffle(barrejats)
    ordre_a = [r["id"] for r in puntuacio.puntua_dataset({"vectors": vectors})["resultats"]]
    ordre_b = [r["id"] for r in puntuacio.puntua_dataset({"vectors": barrejats})["resultats"]]
    assert ordre_a == ordre_b
