"""Lògica de la prova de regles: amb regles obertes surten els dos vectors de la
base de dades; amb regles tancades no en surt cap. (Contra l'emulador real es
comprova executant GlassBox sobre el laboratori.)"""
from glassbox import ingesta
from glassbox.evidencies import Registre
from glassbox.guardia import ClientSegur


def _executa(tmp_path, web, db):
    reg = Registre(str(tmp_path / "r.jsonl"))
    client = ClientSegur(["127.0.0.1"], "laboratori", 100, reg)
    obj = {"mode": "laboratori", "web": web, "db": db, "db_ns": "demo-glassbox-default-rtdb"}
    return ingesta.executa(client, obj, "lab", reg.ruta)


def test_regles_obertes(tmp_path, web, db_oberta):
    ds = _executa(tmp_path, web, db_oberta)
    tipus = {v["tipus"] for v in ds["vectors"]}
    assert {"escriptura_anonima", "lectura_arrel_anonima"} <= tipus
    assert ds["observacions"]["base_dades"]["lectura_arrel"]["claus"] == ["admins", "cataleg", "events"]
    assert "neteja" in ds["observacions"]["base_dades"]["escriptura_cataleg"]  # s'ha esborrat la prova


def test_regles_tancades(tmp_path, web, db_tancada):
    ds = _executa(tmp_path, web, db_tancada)
    tipus = {v["tipus"] for v in ds["vectors"]}
    assert not {"escriptura_anonima", "lectura_arrel_anonima"} & tipus
    assert ds["observacions"]["base_dades"]["escriptura_cataleg"]["estat"] == 401


def test_en_produccio_no_es_proven_les_regles(tmp_path, web, db_oberta):
    reg = Registre(str(tmp_path / "r.jsonl"))
    client = ClientSegur(["127.0.0.1"], "produccio", 100, reg)
    obj = {"mode": "produccio", "web": web, "db": db_oberta, "db_ns": "x"}
    ds = ingesta.executa(client, obj, "botiga", reg.ruta)
    assert ds["observacions"]["base_dades"] is None
