// Només s'entra amb Google; l'administrador ha d'estar a /rols/admins
const AUTH = "http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1";

document.getElementById("entrar").addEventListener("click", async () => {
  const token = JSON.stringify({ sub: "admin-d", email: "admin-d@lab.test", email_verified: true });
  const r = await fetch(`${AUTH}/accounts:signInWithIdp?key=fake-api-key`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ requestUri: location.href, postBody: `id_token=${encodeURIComponent(token)}&providerId=google.com`, returnSecureToken: true }),
  });
  document.getElementById("estat").textContent = r.ok ? "Sessió iniciada" : "Error";
});
