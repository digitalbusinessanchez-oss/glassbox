"""R09: el registre és encadenat i qualsevol canvi es detecta."""
import json

from glassbox.evidencies import Registre, verifica


def _registre(tmp_path, n=5):
    reg = Registre(str(tmp_path / "r.jsonl"))
    for i in range(n):
        reg.afegeix({"tipus": "peticio", "metode": "GET", "url": f"http://127.0.0.1/{i}", "estat": 200})
    return reg.ruta


def test_cadena_correcta(tmp_path):
    assert verifica(_registre(tmp_path)) == (True, 5, None)


def test_modificar_una_linia_trenca_la_cadena(tmp_path):
    ruta = _registre(tmp_path)
    linies = open(ruta, encoding="utf-8").read().splitlines()
    e = json.loads(linies[2])
    e["estat"] = 404  # algú canvia el resultat de la tercera prova
    linies[2] = json.dumps(e, sort_keys=True, separators=(",", ":"))
    open(ruta, "w", encoding="utf-8").write("\n".join(linies) + "\n")
    correcte, _, trencada = verifica(ruta)
    assert not correcte and trencada == 3


def test_esborrar_una_linia_trenca_la_cadena(tmp_path):
    ruta = _registre(tmp_path)
    linies = open(ruta, encoding="utf-8").read().splitlines()
    del linies[1]
    open(ruta, "w", encoding="utf-8").write("\n".join(linies) + "\n")
    correcte, _, trencada = verifica(ruta)
    assert not correcte and trencada == 2
