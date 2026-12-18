# Escenaris nous per validar el motor (E4)

Resposta al comentari de l'E3: validar GlassBox amb escenaris que **no** s'han fet
servir per definir els detectors. Els detectors estan congelats des del commit
`a8f755b` (estat de l'E3) i no es toquen en aquesta validació.

Aquest fitxer i la llista de referència (`referencia.json`) es pugen al
repositori **abans** d'executar GlassBox sobre aquests escenaris. La referència
diu quins dels 7 tipus de vector hi ha de veritat a cada botiga, mirant el seu
codi i les seves regles, no el que faria el detector.

Les tres botigues són inventades, amb dades de prova, i només funcionen dins
del laboratori (Firebase Emulator Suite a 127.0.0.1).

## Escenari B: "Jocs de Taula Montseny"

Botiga de diverses pàgines, amb el codi repartit en fitxers diferents i els
productes a `/productes` (no a `/cataleg`).

| Vector | Hi és? | Per què |
|---|---|---|
| escriptura_anonima | Sí | Les regles deixen escriure sense sessió a `/productes` i `/comandes` |
| lectura_arrel_anonima | Sí | `.read: true` a l'arrel: es pot llegir tota la base de dades, també `/comandes` |
| sink_innerhtml | Sí | `js/cataleg.js` afegeix el títol de cada producte amb `insertAdjacentHTML` |
| login_contrasenya | Sí | `login.html` entra només amb correu i contrasenya |
| sense_csp | Sí | El servidor no envia la capçalera Content-Security-Policy |
| imatges_externes | Sí | El logotip i la imatge de portada vénen de dominis externs |
| fonts_externes | No | Fa servir fonts del sistema |

## Escenari C: "La Llibreta Verda"

Botiga endurida a mitges.

| Vector | Hi és? | Per què |
|---|---|---|
| escriptura_anonima | No | Sense sessió no es pot escriure (cal `auth != null`) |
| lectura_arrel_anonima | No | `.read: false` a l'arrel; només `/cataleg` és públic |
| sink_innerhtml | No | L'únic `innerHTML` escriu un avís fix del codi; les dades de la base de dades es pinten amb `textContent` |
| login_contrasenya | No | L'administració només entra amb Google |
| sense_csp | No | Envia Content-Security-Policy |
| imatges_externes | No | Totes les imatges són pròpies |
| fonts_externes | Sí | Carrega la font Lato de Google Fonts |

Nota: qualsevol usuari amb sessió pot escriure a `/cataleg`. És un problema real,
però no és cap dels 7 tipus de vector que GlassBox busca (tots són sense
credencials), així que no entra a la referència.

## Escenari D: "Ceràmica Riera"

Botiga ben configurada, però amb una estructura diferent de la configuració
endurida original: aplicació d'una sola pàgina, administració a `/admin/` i
administradors a `/rols/admins`.

| Vector | Hi és? | Per què |
|---|---|---|
| tots | No | CSP, imatges pròpies, cap font externa, `textContent`, entrada amb Google i regles restrictives |

El codi té un comentari que parla d'`innerHTML`, però no el fa servir.

## Com es valida

```powershell
.\lab\arrenca.ps1 escenari-b
python -m glassbox recon lab --etiqueta escenari-b
python -m glassbox puntua sortida\dataset_lab_escenari-b.json
python -m glassbox valida sortida\resultats_lab_escenari-b.json --config escenari-b
# ...igual per a escenari-c i escenari-d, i al final:
python lab\resum_validacio.py
```
