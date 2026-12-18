"""Servidors HTTP locals per a les proves: un fa de web i un altre imita la
base de dades amb regles obertes o tancades. No substitueixen l'emulador:
només serveixen per comprovar la lògica de GlassBox sense dependre'n."""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _servidor(gestor):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), gestor)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}"


class Web(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path == "/redirigeix":
            self.send_response(302)
            self.send_header("Location", "http://fora-de-llista.example/")
            self.end_headers()
            return
        self.send_response(200 if self.path == "/" else 404)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b"<html><body>prova</body></html>")


def _db(regles_obertes):
    class DB(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _resposta(self, codi, cos):
            self.send_response(codi)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(cos).encode())

        def do_GET(self):
            if regles_obertes:
                self._resposta(200, {"admins": True, "cataleg": True, "events": True})
            else:
                self._resposta(401, {"error": "Permission denied"})

        def do_PUT(self):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if regles_obertes:
                self._resposta(200, {"nom": "prova GlassBox", "preu": 1})
            else:
                self._resposta(401, {"error": "Permission denied"})

        def do_DELETE(self):
            self._resposta(200, None)
    return DB


@pytest.fixture
def web():
    srv, url = _servidor(Web)
    yield url
    srv.shutdown()


@pytest.fixture
def db_oberta():
    srv, url = _servidor(_db(True))
    yield url
    srv.shutdown()


@pytest.fixture
def db_tancada():
    srv, url = _servidor(_db(False))
    yield url
    srv.shutdown()
