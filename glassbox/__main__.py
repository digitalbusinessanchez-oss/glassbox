"""Ús:
  python -m glassbox recon <objectiu> --etiqueta <nom>     ingesta -> dataset + registre
  python -m glassbox puntua <dataset.json>                 puntuació i prioritat
  python -m glassbox valida <resultats.json> --config <configuració de lab/referencia.json>
  python -m glassbox verifica <registre.jsonl>             comprova la cadena de hash
"""
import argparse
import json
import os
import sys
from datetime import datetime

import jsonschema

from . import evidencies, ingesta, puntuacio, validacio
from .guardia import ClientSegur

ARREL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _llegeix(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def _desa(dades, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(dades, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


def recon(args):
    scope = _llegeix(os.path.join(ARREL, "scope.json"))
    if args.objectiu not in scope["objectius"]:
        sys.exit(f"Objectiu desconegut: {args.objectiu}")
    obj = scope["objectius"][args.objectiu]
    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    ruta_reg = os.path.join("evidencies", f"{args.objectiu}_{args.etiqueta}_{marca}.jsonl")
    os.makedirs("evidencies", exist_ok=True)
    reg = evidencies.Registre(ruta_reg)
    client = ClientSegur(scope["llista_blanca"], obj["mode"], obj["peticions_per_segon"], reg)

    print(f"[GlassBox] objectiu={args.objectiu} mode={obj['mode']} web={obj['web']} "
          f"ritme={obj['peticions_per_segon']} peticions/s")
    dataset = ingesta.executa(client, obj, args.objectiu, ruta_reg)
    jsonschema.validate(dataset, _llegeix(os.path.join(ARREL, "schema", "dataset.schema.json")))

    ruta_ds = os.path.join("sortida", f"dataset_{args.objectiu}_{args.etiqueta}.json")
    _desa(dataset, ruta_ds)
    o = dataset["observacions"]
    print(f"  pàgines: {len(o['pagines'])} · scripts propis: {len(o['scripts'])} · "
          f"recursos externs: {len(o['recursos_externs'])} · enllaços externs (no demanats): "
          f"{len(o['enllacos_externs'])}")
    bd = o.get("base_dades")
    if bd:
        lect, escr = bd["lectura_arrel"]["estat"], bd["escriptura_cataleg"]["estat"]
        print(f"  base de dades (laboratori): lectura anònima de l'arrel -> {lect or 'sense connexió'} · "
              f"escriptura anònima a /cataleg -> {escr or 'sense connexió'}")
    print(f"  vectors sospitosos: {len(dataset['vectors'])}")
    print(f"  dataset: {ruta_ds} (vàlid segons schema/dataset.schema.json)")
    print(f"  registre: {ruta_reg} ({reg.n} entrades, últim hash {reg.ultim_hash[:16]}...)")


def puntua(args):
    dataset = _llegeix(args.dataset)
    res = puntuacio.puntua_dataset(dataset)
    ruta = args.dataset.replace("dataset_", "resultats_")
    _desa(res, ruta)
    print(f"{'PRIOR.':<7}{'PUNTS':>6}  {'ID':<4} {'E V U A H':<10} TÍTOL")
    for r in res["resultats"]:
        c = r["criteris"]
        print(f"{r['prioritat']:<7}{r['puntuacio']:>6}  {r['id']:<4} "
              f"{c['E']} {c['V']} {c['U']} {c['A']} {c['H']}  {r['titol']}")
    if not res["resultats"]:
        print("(cap vector sospitós)")
    print(f"resultats: {ruta} · pesos {res['versio_pesos']} · "
          f"sha256 de l'entrada {res['sha256_vectors_entrada'][:16]}...")


def valida(args):
    ref = _llegeix(os.path.join(ARREL, "lab", "referencia.json"))
    r = validacio.compara(_llegeix(args.resultats), ref[args.config])
    print(f"Configuració {args.config}: {len(ref[args.config])} vectors esperats")
    print(f"  encerts ({len(r['encerts'])}): {', '.join(r['encerts']) or '-'}")
    print(f"  falsos positius ({len(r['falsos_positius'])}): {', '.join(r['falsos_positius']) or '-'}")
    print(f"  falsos negatius ({len(r['falsos_negatius'])}): {', '.join(r['falsos_negatius']) or '-'}")


def verifica(args):
    ok, linies, trencada = evidencies.verifica(args.registre)
    if ok:
        print(f"Cadena correcta: {linies} entrades verificades")
    else:
        print(f"CADENA TRENCADA a la línia {trencada}")
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(prog="glassbox")
    sub = p.add_subparsers(dest="ordre", required=True)
    s = sub.add_parser("recon"); s.add_argument("objectiu"); s.add_argument("--etiqueta", default="exec")
    s.set_defaults(f=recon)
    s = sub.add_parser("puntua"); s.add_argument("dataset"); s.set_defaults(f=puntua)
    s = sub.add_parser("valida"); s.add_argument("resultats")
    s.add_argument("--config", choices=sorted(_llegeix(os.path.join(ARREL, "lab", "referencia.json"))), required=True)
    s.set_defaults(f=valida)
    s = sub.add_parser("verifica"); s.add_argument("registre"); s.set_defaults(f=verifica)
    args = p.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
