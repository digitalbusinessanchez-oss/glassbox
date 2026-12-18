// Ceràmica Riera: aplicació d'una sola pàgina
// Per evitar XSS no fem servir innerHTML: tot es crea amb createElement i textContent
const DB = "http://127.0.0.1:9000";
const NS = "demo-glassbox-default-rtdb";
const vista = document.getElementById("vista");

function titol(text) {
  const h = document.createElement("h1");
  h.textContent = text;
  return h;
}

async function peces() {
  const r = await fetch(`${DB}/cataleg.json?ns=${NS}`);
  const dades = r.ok ? await r.json() : {};
  const llista = document.createElement("ul");
  for (const p of Object.values(dades || {})) {
    const li = document.createElement("li");
    li.textContent = `${p.nom} · ${p.preu} €`;
    llista.append(li);
  }
  return llista;
}

async function mostra() {
  vista.replaceChildren();
  if (location.hash === "#peces") {
    vista.append(titol("Peces"), await peces());
  } else {
    vista.append(titol("Taller de ceràmica"));
  }
}

window.addEventListener("hashchange", mostra);
mostra();
