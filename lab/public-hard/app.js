// Laboratori GlassBox - versió ENDURIDA.
// Només substitueix el catàleg pre-renderitzat si rep dades vàlides i no buides,
// i crea els elements amb textContent perquè cap text de la base de dades s'executi.
const DB = "http://127.0.0.1:9000";
const NS = "demo-glassbox-default-rtdb";
const TELEFON = "34600000000"; // número fix al codi

function valid(p) {
  return p && typeof p.nom === "string" && typeof p.preu === "number" &&
    typeof p.imatge === "string" && p.imatge.startsWith("/img/");
}

fetch(`${DB}/cataleg.json?ns=${NS}`)
  .then((r) => (r.ok ? r.json() : null))
  .then((cataleg) => {
    const productes = Object.values(cataleg || {}).filter(valid);
    if (productes.length === 0) return; // es queda el catàleg pre-renderitzat
    const contenidor = document.getElementById("cataleg");
    contenidor.replaceChildren();
    for (const p of productes) {
      const article = document.createElement("article");
      const img = document.createElement("img");
      img.src = p.imatge;
      img.alt = "";
      const h2 = document.createElement("h2");
      h2.textContent = p.nom;
      const preu = document.createElement("p");
      preu.textContent = `${p.preu} €`;
      const enllac = document.createElement("a");
      enllac.href = `https://wa.me/${TELEFON}?text=${encodeURIComponent("Vull " + p.nom)}`;
      enllac.textContent = "Demanar";
      article.append(img, h2, preu, enllac);
      contenidor.append(article);
    }
  })
  .catch(() => {}); // si la base de dades falla, es queda el catàleg pre-renderitzat
