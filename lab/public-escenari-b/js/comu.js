// Codi comú a totes les pàgines: any al peu i enllaç actiu del menú
document.getElementById("any").textContent = new Date().getFullYear();
for (const a of document.querySelectorAll("nav a")) {
  if (a.getAttribute("href") === location.pathname) a.classList.add("actiu");
}
