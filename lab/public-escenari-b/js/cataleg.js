// Carrega els productes de la base de dades i els afegeix a la llista
const BASE = "http://127.0.0.1:9000";
const NS = "demo-glassbox-default-rtdb";

async function carregaProductes() {
  const resposta = await fetch(`${BASE}/productes.json?ns=${NS}`);
  const productes = (await resposta.json()) || {};
  const llista = document.querySelector("#llista");
  Object.values(productes).forEach((p) => {
    llista.insertAdjacentHTML("beforeend", `<li><h3>${p.titol}</h3><span>${p.preu} €</span></li>`);
  });
}

carregaProductes();
