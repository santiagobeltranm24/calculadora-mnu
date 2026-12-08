/* Apply the saved preference before rendering. */
try { document.documentElement.dataset.tema = localStorage.getItem("numerix-tema") === "claro" ? "claro" : "oscuro"; } catch (_) { document.documentElement.dataset.tema = "oscuro"; }
