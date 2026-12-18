# GlassBox (nucli funcional)

Projecte intermodular ASIX · Arnau Paz i Marc Sánchez

GlassBox fa la ingesta d'una web autoritzada, genera un dataset JSON, puntua cada
vector amb la fórmula de l'E2 i deixa un registre d'evidències amb hash encadenat.
Es valida contra un laboratori local amb la Firebase Emulator Suite.

## Windows (com l'executem nosaltres)

Cal tenir Python 3.10+ i Node.js 20+. La resta (Java 21 portable, firebase-tools,
emuladors i llibreries de Python) s'instal·la dins de la carpeta del projecte:

```powershell
powershell -ExecutionPolicy Bypass -File .\eines\prepara.ps1      # només el primer cop
. .\eines\entorn.ps1                                               # a cada terminal nou
.\lab\arrenca.ps1 vulnerable                                       # o: endurida
python -m glassbox recon lab --etiqueta vulnerable
python -m glassbox puntua sortida\dataset_lab_vulnerable.json
python -m glassbox valida sortida\resultats_lab_vulnerable.json --config vulnerable
python -m glassbox verifica evidencies\<registre>.jsonl
python -m pytest -v
.\lab\atura.ps1
```

`eines\fes_captures.ps1` fa tot el recorregut de cop i desa les captures a `captures\`.

## Linux

Requisits: Python 3.10+, Node.js 20+, Java 21+ i `npm install -g firebase-tools`.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
bash lab/arrenca.sh vulnerable     # o: bash lab/arrenca.sh endurida
python -m glassbox recon lab --etiqueta vulnerable
python -m pytest -v
```

El laboratori aixeca Hosting (5000), Auth (9099), Realtime Database (9000) i la UI
(4000), tot a 127.0.0.1, amb el projecte `demo-glassbox` (no toca cap recurs real
de Firebase), i hi carrega les dades de prova.

## Permisos de l'entorn endurit (E4)

Amb el laboratori endurit en marxa (`.\lab\arrenca.ps1 endurida`):

```powershell
python lab\comprova_permisos.py
```

Crea un usuari normal i un administrador a l'emulador d'Auth (contrasenyes
aleatòries que no es mostren) i comprova 10 casos: què pot llegir i escriure un
visitant anònim, un usuari normal i l'administrador, i si les validacions de les
regles rebutgen dades incorrectes. El token va al paràmetre `?auth=` i el client
segur l'oculta al registre (`auth=[ocult]`).

## Validació amb escenaris nous (E4)

Tres botigues noves (B, C i D) que no es van fer servir per definir els
detectors. La seva llista de referència i la justificació són a
`lab/escenaris.md` i `lab/referencia.json`, i es van pujar al repositori abans
d'executar GlassBox sobre elles.

```powershell
.\lab\arrenca.ps1 escenari-b      # i després escenari-c i escenari-d
python -m glassbox recon lab --etiqueta escenari-b
python -m glassbox puntua sortida\dataset_lab_escenari-b.json
python -m glassbox valida sortida\resultats_lab_escenari-b.json --config escenari-b
python lab\resum_validacio.py
```

Resultat (17/12/2026): 19 de 21 decisions correctes. Un fals negatiu a B
(l'escriptura anònima a `/productes`, perquè la prova d'escriptura només mira
`/cataleg`) i un fals positiu a C (`innerHTML` amb text fix). Els detectors no
s'han modificat (són els del commit `a8f755b`); la correcció és la tasca T09.

## Abast del projecte

Tot el projecte es pot acabar només amb el laboratori: GlassBox, la validació i
l'informe final es basen en la Firebase Emulator Suite i en dades inventades.
L'execució sobre una botiga real és opcional i només es farà amb autorització
escrita; per això aquest repositori no anomena cap botiga real.

## Estructura

| Ruta | Què hi ha |
|---|---|
| `scope.json` | llista blanca, objectius, mode i peticions per segon |
| `glassbox/guardia.py` | client segur: llista blanca, només GET/HEAD a producció, ritme, sense redireccions |
| `glassbox/evidencies.py` | registre JSONL amb hash SHA-256 encadenat i verificació |
| `glassbox/ingesta.py` | recollida de dades i proves de regles (només al laboratori) |
| `glassbox/detectors.py` | de les observacions als vectors, amb E, V, U, A, H i el motiu de cada valor |
| `glassbox/puntuacio.py` | fórmula de l'E2, prioritat P1/P2/P3, justificació i ordre estable |
| `schema/dataset.schema.json` | esquema del dataset (R01) |
| `lab/` | configuració vulnerable i endurida, regles, dades de prova i llista de referència |
| `lab/comprova_permisos.py` | comprovació de permisos (anònim, usuari normal, administrador) a l'endurida |
| `lab/escenaris.md`, `lab/resum_validacio.py` | escenaris nous, la seva referència i el resum de la validació |
| `tests/` | proves automàtiques |
| `eines/` | scripts de Windows: preparar l'entorn, generar les evidències i la demostració del vídeo |
| `evidencies/E3`, `evidencies/E4` | captures, dades i registres de cada entrega |
