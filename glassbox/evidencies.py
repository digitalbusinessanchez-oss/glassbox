"""Registre d'evidències (R09).

Cada línia del fitxer JSONL és una prova (petició feta o bloquejada).
Cada entrada guarda el hash de l'anterior, de manera que si algú modifica
o esborra una línia, la cadena deixa de quadrar a partir d'aquell punt.
"""
import hashlib
import json
from datetime import datetime, timezone

GENESI = "0" * 64  # hash "anterior" de la primera entrada


def _canonic(dades: dict) -> str:
    # Sempre el mateix text per al mateix contingut (claus ordenades, sense espais)
    return json.dumps(dades, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def calcula_hash(anterior: str, dades: dict) -> str:
    return hashlib.sha256((anterior + _canonic(dades)).encode("utf-8")).hexdigest()


class Registre:
    def __init__(self, ruta: str):
        self.ruta = ruta
        self.n = 0
        self.ultim_hash = GENESI
        open(self.ruta, "w", encoding="utf-8").close()  # un fitxer nou per execució

    def afegeix(self, dades: dict) -> int:
        self.n += 1
        entrada = {"n": self.n, "data": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        entrada.update(dades)
        entrada["anterior"] = self.ultim_hash
        entrada["hash"] = calcula_hash(self.ultim_hash, entrada)
        with open(self.ruta, "a", encoding="utf-8") as f:
            f.write(_canonic(entrada) + "\n")
        self.ultim_hash = entrada["hash"]
        return self.n


def verifica(ruta: str):
    """Recalcula la cadena. Retorna (correcte, línies_llegides, línia_on_es_trenca)."""
    anterior = GENESI
    n = 0
    with open(ruta, encoding="utf-8") as f:
        for n, linia in enumerate(f, start=1):
            entrada = json.loads(linia)
            hash_desat = entrada.pop("hash")
            if entrada.get("anterior") != anterior or calcula_hash(anterior, entrada) != hash_desat:
                return False, n, n
            anterior = hash_desat
    return True, n, None
