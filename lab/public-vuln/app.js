// Laboratori GlassBox - versió VULNERABLE. Reprodueix el comportament observat:
// el JS buida el contenidor i el torna a pintar des de la base de dades amb innerHTML.
const DB = "http://127.0.0.1:9000";
const NS = "demo-glassbox-default-rtdb";

fetch(`${DB}/cataleg.json?ns=${NS}`)
  .then((r) => r.json())
  .then((cataleg) => {
    const contenidor = document.getElementById("cataleg");
    contenidor.innerHTML = "";
    for (const id in cataleg) {
      const p = cataleg[id];
      contenidor.innerHTML += `<article>
        <img src="${p.imatge}" alt="">
        <h2>${p.nom}</h2>
        <p>${p.preu} €</p>
        <a href="https://wa.me/34600000000?text=${encodeURIComponent("Vull " + p.nom)}">Demanar</a>
      </article>`;
    }
  });
