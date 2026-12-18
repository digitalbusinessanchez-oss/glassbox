const DB = "http://127.0.0.1:9000";
const NS = "demo-glassbox-default-rtdb";

// Avís fix de la portada: és text nostre, no ve de la base de dades
document.getElementById("avis").innerHTML = "<strong>Novetat:</strong> enviament gratuït a partir de 30 €";

// Catàleg: les dades de la base de dades es pinten amb textContent
fetch(`${DB}/cataleg.json?ns=${NS}`)
  .then((r) => (r.ok ? r.json() : {}))
  .then((cataleg) => {
    const main = document.getElementById("cataleg");
    for (const p of Object.values(cataleg || {})) {
      const fitxa = document.createElement("article");
      const nom = document.createElement("h2");
      nom.textContent = p.nom;
      const preu = document.createElement("p");
      preu.textContent = `${p.preu} €`;
      fitxa.append(nom, preu);
      main.append(fitxa);
    }
  });
