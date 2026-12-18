"""Resum de la validació a cegues (E4): compara els resultats de GlassBox amb la
llista de referència de cada escenari nou i calcula encerts, falsos positius,
falsos negatius, precisió i sensibilitat.
Ús: python lab/resum_validacio.py            (escenaris nous: escenari-*)
    python lab/resum_validacio.py vulnerable endurida escenari-b ...
"""
import json
import os
import sys

ARREL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ARREL)

from glassbox.detectors import CATALEG  # noqa: E402

TIPUS = sorted(CATALEG)


def llegeix(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def main():
    referencia = llegeix(os.path.join(ARREL, "lab", "referencia.json"))
    escenaris = sys.argv[1:] or sorted(k for k in referencia if k.startswith("escenari-"))
    files, tot = [], {"tp": 0, "fp": 0, "fn": 0, "tn": 0}
    falsos = []
    print(f"[Resum] validació a cegues · {len(TIPUS)} tipus de vector per escenari")
    print(f" {'ESCENARI':<12} {'ESPERATS':>8} {'DETECTATS':>9} {'ENCERTS':>7} {'FALSOS+':>7} {'FALSOS-':>7} {'NEGATIUS OK':>11}")
    for esc in escenaris:
        ruta = os.path.join(ARREL, "sortida", f"resultats_lab_{esc}.json")
        if not os.path.exists(ruta):
            sys.exit(f"Falta {ruta}: executa abans recon i puntua per a {esc}")
        detectats = {r["tipus"] for r in llegeix(ruta)["resultats"]}
        esperats = set(referencia[esc])
        tp, fp = len(detectats & esperats), len(detectats - esperats)
        fn, tn = len(esperats - detectats), len(set(TIPUS) - detectats - esperats)
        for t in sorted(detectats - esperats):
            falsos.append(f"fals positiu a {esc}: {t}")
        for t in sorted(esperats - detectats):
            falsos.append(f"fals negatiu a {esc}: {t}")
        for k, v in (("tp", tp), ("fp", fp), ("fn", fn), ("tn", tn)):
            tot[k] += v
        files.append({"escenari": esc, "esperats": len(esperats), "detectats": len(detectats),
                      "encerts": tp, "falsos_positius": fp, "falsos_negatius": fn, "negatius_correctes": tn})
        print(f" {esc:<12} {len(esperats):>8} {len(detectats):>9} {tp:>7} {fp:>7} {fn:>7} {tn:>11}")
    total_esperats = tot["tp"] + tot["fn"]
    print(f" {'TOTAL':<12} {total_esperats:>8} {tot['tp'] + tot['fp']:>9} {tot['tp']:>7} {tot['fp']:>7} {tot['fn']:>7} {tot['tn']:>11}")
    precisio = tot["tp"] / (tot["tp"] + tot["fp"]) if tot["tp"] + tot["fp"] else 0
    sensibilitat = tot["tp"] / total_esperats if total_esperats else 0
    decisions = len(escenaris) * len(TIPUS)
    encert = (tot["tp"] + tot["tn"]) / decisions
    print(f" precisió {precisio:.0%} · sensibilitat {sensibilitat:.0%} · "
          f"decisions correctes {tot['tp'] + tot['tn']}/{decisions} ({encert:.0%})")
    for linia in falsos:
        print(f"  - {linia}")
    os.makedirs(os.path.join(ARREL, "sortida"), exist_ok=True)
    with open(os.path.join(ARREL, "sortida", "resum_validacio.json"), "w", encoding="utf-8") as f:
        json.dump({"escenaris": files, "total": tot, "precisio": round(precisio, 3),
                   "sensibilitat": round(sensibilitat, 3), "decisions_correctes": tot["tp"] + tot["tn"],
                   "decisions": decisions, "errors": falsos}, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
