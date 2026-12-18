# Evidències de l'E4 (17/12/2026)

Captures reals del portàtil (Windows 11) generades amb `eines/fes_evidencies_e4.ps1`.
Les dades i els registres de cada execució són a `dades/`.

| ID | Fitxer | Què demostra |
|---|---|---|
| EV01 | EV01_permisos_endurida.png, dades/permisos_endurida.json | Permisos de l'entorn endurit: 10 de 10 casos com s'esperava |
| EV02 | EV02_escenari-b.png, dades/resultats_lab_escenari-b.json | Escenari B: 5 encerts, 0 falsos positius, 1 fals negatiu (escriptura a /productes) |
| EV03 | EV03_escenari-c.png, dades/resultats_lab_escenari-c.json | Escenari C: 1 encert i 1 fals positiu (innerHTML de text fix) |
| EV04 | EV04_escenari-d.png, dades/resultats_lab_escenari-d.json | Escenari D (ben configurat): cap vector i cap fals positiu |
| EV05 | EV05_resum_validacio.png, dades/resum_validacio.json | Resum: 19 de 21 decisions correctes i cadenes de hash correctes |
| EV06 | EV06_pytest.png | 24 proves automàtiques correctes |
| EV07 | historial_git.txt | Còpia de l'historial del repositori original: la referència (16:40) es va pujar abans de generar els resultats (16:47-16:49) |
| - | registre_execucio.txt | Transcripció de PowerShell de tota l'execució (sense la capçalera amb les dades de l'equip) |

Els usuaris de prova de la comprovació de permisos es creen a l'emulador amb
correus `@lab.test` i contrasenyes aleatòries que no es mostren ni es desen.
Els tokens no surten als registres (`auth=[ocult]`).
