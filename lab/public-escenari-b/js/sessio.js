// Inici de sessió de la botiga amb correu i contrasenya (emulador d'Auth)
const SERVEI = "http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1";

async function iniciaSessio(correu, clau) {
  const r = await fetch(`${SERVEI}/accounts:signInWithPassword?key=fake-api-key`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: correu, password: clau, returnSecureToken: true }),
  });
  return r.ok;
}

document.getElementById("acces").addEventListener("submit", async (e) => {
  e.preventDefault();
  const ok = await iniciaSessio(document.getElementById("usuari").value, document.getElementById("clau").value);
  document.getElementById("missatge").textContent = ok ? "Dins" : "Dades incorrectes";
});
