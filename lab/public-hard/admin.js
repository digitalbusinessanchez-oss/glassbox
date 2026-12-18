// Laboratori GlassBox - versió ENDURIDA.
// Només login amb el proveïdor de Google (a producció: signInWithPopup amb GoogleAuthProvider
// i clau d'accés al compte de Google). L'emulador d'Auth accepta un token de Google
// simulat, de manera que aquí es pot provar el flux sense cap compte real.
const AUTH = "http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key=fake-api-key";

document.getElementById("google").addEventListener("click", async () => {
  const tokenSimulat = JSON.stringify({ sub: "admin-lab-1", email: "admin@lab.test", email_verified: true });
  const r = await fetch(AUTH, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      requestUri: "http://127.0.0.1:5000/admin.html",
      postBody: `id_token=${encodeURIComponent(tokenSimulat)}&providerId=google.com`,
      returnSecureToken: true,
    }),
  });
  document.getElementById("estat").textContent = r.ok ? "Sessió iniciada amb Google" : "Error d'inici de sessió";
});
