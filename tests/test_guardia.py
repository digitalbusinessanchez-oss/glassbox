"""R06 i R08: llista blanca, només lectura a producció, sense redireccions i ritme."""
import json
import time

import pytest

from glassbox.evidencies import Registre
from glassbox.guardia import ClientSegur, PeticioBloquejada


def _entrades(reg):
    with open(reg.ruta, encoding="utf-8") as f:
        return [json.loads(l) for l in f]


def test_url_fora_de_la_llista_blanca_no_es_demana(tmp_path):
    reg = Registre(str(tmp_path / "r.jsonl"))
    client = ClientSegur(["127.0.0.1"], "produccio", 100, reg)
    with pytest.raises(PeticioBloquejada):
        client.get("https://un-altre-domini.example/")
    e = _entrades(reg)[0]
    assert e["tipus"] == "bloquejada" and "llista blanca" in e["motiu"]


@pytest.mark.parametrize("metode", ["POST", "PUT", "PATCH", "DELETE"])
def test_escriptures_bloquejades_en_produccio(tmp_path, web, metode):
    reg = Registre(str(tmp_path / "r.jsonl"))
    client = ClientSegur(["127.0.0.1"], "produccio", 100, reg)
    with pytest.raises(PeticioBloquejada):
        client.peticio(metode, web + "/")
    assert _entrades(reg)[0]["tipus"] == "bloquejada"


def test_escriptura_de_laboratori_nomes_contra_local(tmp_path):
    reg = Registre(str(tmp_path / "r.jsonl"))
    client = ClientSegur(["127.0.0.1", "botiga.example"], "laboratori", 100, reg)
    with pytest.raises(PeticioBloquejada):
        client.peticio("PUT", "https://botiga.example/cataleg.json")


def test_no_segueix_redireccions(tmp_path, web):
    reg = Registre(str(tmp_path / "r.jsonl"))
    client = ClientSegur(["127.0.0.1"], "produccio", 100, reg)
    r, _ = client.get(web + "/redirigeix")
    assert r.status_code == 302
    entrades = _entrades(reg)
    assert len(entrades) == 1  # no s'ha fet cap petició al domini de la redirecció
    assert entrades[0]["capcaleres"]["location"] == "http://fora-de-llista.example/"


def test_ritme_maxim(tmp_path, web):
    reg = Registre(str(tmp_path / "r.jsonl"))
    client = ClientSegur(["127.0.0.1"], "produccio", 2, reg)  # 2 peticions per segon
    inici = time.monotonic()
    for _ in range(3):
        client.get(web + "/")
    assert time.monotonic() - inici >= 1.0


def test_els_tokens_no_es_desen_al_registre(tmp_path, web):
    reg = Registre(str(tmp_path / "r.jsonl"))
    client = ClientSegur(["127.0.0.1"], "laboratori", 100, reg)
    client.get(web + "/?ns=x&auth=eyJsecret.token.valor")
    with open(reg.ruta, encoding="utf-8") as f:
        text = f.read()
    assert "eyJsecret" not in text and "auth=[ocult]" in text
