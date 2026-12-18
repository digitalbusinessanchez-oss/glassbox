"""Client HTTP segur de GlassBox (R06, R08, RISC 9 de l'E2).

Totes les peticions de GlassBox passen per aquí:
- només a hosts de la llista blanca;
- en mode producció, només GET i HEAD;
- les escriptures només es permeten en mode laboratori i a 127.0.0.1/localhost;
- un màxim de N peticions per segon;
- no segueix redireccions (una redirecció podria portar fora de la llista blanca).
Tant les peticions fetes com les bloquejades queden al registre d'evidències.
"""
import hashlib
import re
import time
from urllib.parse import urlparse

import requests

METODES_LECTURA = {"GET", "HEAD"}
HOSTS_LABORATORI = {"127.0.0.1", "localhost"}
CAPCALERES_A_DESAR = [
    "content-type", "content-security-policy", "strict-transport-security",
    "x-content-type-options", "x-frame-options", "referrer-policy", "location",
]


# Els tokens d'inici de sessió (?auth=, ?access_token=) mai no es desen al registre
_TOKEN_A_LA_URL = re.compile(r"([?&](?:auth|access_token)=)[^&]+")


def url_per_registre(url):
    return _TOKEN_A_LA_URL.sub(r"\1[ocult]", url)


class PeticioBloquejada(Exception):
    pass


class ClientSegur:
    def __init__(self, llista_blanca, mode, peticions_per_segon, registre):
        self.llista_blanca = set(llista_blanca)
        self.mode = mode  # "laboratori" o "produccio"
        self.interval = 1.0 / peticions_per_segon
        self.registre = registre
        self._ultima = 0.0
        self.sessio = requests.Session()
        self.sessio.trust_env = False  # cap proxy del sistema: les peticions van directes
        self.sessio.headers["User-Agent"] = "GlassBox/0.1 (projecte ASIX - auditoria autoritzada)"

    def _comprova(self, metode, url):
        host = urlparse(url).hostname or ""
        if host not in self.llista_blanca:
            return f"host fora de la llista blanca: {host}"
        if metode not in METODES_LECTURA:
            if self.mode != "laboratori":
                return f"{metode} no permès en mode {self.mode}"
            if host not in HOSTS_LABORATORI:
                return f"{metode} només es permet contra el laboratori local"
        return None

    def peticio(self, metode, url, **kwargs):
        metode = metode.upper()
        motiu = self._comprova(metode, url)
        if motiu:
            self.registre.afegeix({"tipus": "bloquejada", "metode": metode, "url": url_per_registre(url), "motiu": motiu})
            raise PeticioBloquejada(motiu)

        espera = self.interval - (time.monotonic() - self._ultima)
        if espera > 0:
            time.sleep(espera)
        self._ultima = time.monotonic()

        try:
            r = self.sessio.request(metode, url, timeout=10, allow_redirects=False, **kwargs)
        except requests.RequestException as e:
            n = self.registre.afegeix({"tipus": "error", "metode": metode, "url": url_per_registre(url), "error": type(e).__name__})
            return None, n

        n = self.registre.afegeix({
            "tipus": "peticio",
            "metode": metode,
            "url": url_per_registre(url),
            "estat": r.status_code,
            "mida": len(r.content),
            "sha256_cos": hashlib.sha256(r.content).hexdigest(),
            "capcaleres": {k: r.headers[k] for k in CAPCALERES_A_DESAR if k in r.headers},
        })
        return r, n

    def get(self, url, **kw):
        return self.peticio("GET", url, **kw)
