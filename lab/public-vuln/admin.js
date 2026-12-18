// Laboratori GlassBox - versió VULNERABLE.
// Login amb correu i contrasenya contra l'emulador d'Auth. És la mateixa crida REST
// que fa signInWithEmailAndPassword de l'SDK de Firebase (un sol factor).
const AUTH = "http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=fake-api-key";

document.getElementById("login").addEventListener("submit", async (e) => {
  e.preventDefault();
  const r = await fetch(AUTH, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      email: document.getElementById("correu").value,
      password: document.getElementById("contrasenya").value,
      returnSecureToken: true,
    }),
  });
  document.getElementById("estat").textContent = r.ok ? "Sessió iniciada" : "Error d'inici de sessió";
});
