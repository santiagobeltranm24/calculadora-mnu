// Controles exclusivos de Series de tiempo.
const formularioSerie = document.getElementById("formulario");
const {metodo, parametro, optimizar, criterio} = formularioSerie.elements;
const manuales = {"promedio-movil": parametro.value, suavizamiento: "0.3"};
let actual = metodo.value;

function configurarSerie() {
  if (metodo.value !== actual) {
    manuales[actual] = parametro.value;
    actual = metodo.value;
    parametro.value = manuales[actual];
  }
  const automatico = optimizar.value === "true";
  parametro.disabled = automatico;
  criterio.disabled = !automatico;
  document.querySelector('label[for="parametro"]').textContent =
    actual === "promedio-movil" ? "Periodos (k)" : "Factor (α)";
}
metodo.addEventListener("change", configurarSerie);
optimizar.addEventListener("change", configurarSerie);
configurarSerie();

function presentarCorrelacion(datos, destino) {
  const panel = document.getElementById("seccion-resultados");
  panel.classList.add("resultado-correlacion");
  const fmt = n => Number(n.toPrecision(9)).toString();
  const crear = (tag, texto) => {
    const el = document.createElement(tag);
    el.textContent = texto;
    return el;
  };
  const mejor = datos.mejor;
  const cabecera = document.createElement("div");
  cabecera.append(crear("span", "Mayor r de Pearson"),
                  crear("strong", mejor ? fmt(mejor.r) : "Indefinida"),
                  crear("p", datos.cantidad + " opciones · Periodos " + datos.inicio + " a " + datos.fin));
  for (const opcion of datos.por_metodo) {
    cabecera.append(crear("p", opcion.etiqueta + "   ·   r = " + fmt(opcion.r)));
  }
  destino.appendChild(cabecera);
  function alternativa(titulo, opcion) {
    const fila = document.createElement("div");
    fila.append(crear("span", titulo), crear("strong", opcion.nombre + " · " + opcion.etiqueta),
                crear("p", "r = " + (opcion.r === null ? "indefinida" : fmt(opcion.r)) + "   ·   MAD = " + fmt(opcion.MAD)),
                crear("p", "Pronóstico para t = " + (datos.fin + 1) + "   →   " + fmt(opcion.siguiente)));
    const boton = crear("button", "Calcular con " + opcion.etiqueta);
    boton.type = "button";
    boton.className = "boton-suave";
    boton.addEventListener("click", () => {
      metodo.value = opcion.metodo;
      optimizar.value = "false";
      configurarSerie();
      parametro.value = opcion.parametro;
      formularioSerie.requestSubmit();
    });
    fila.appendChild(boton);
    destino.appendChild(fila);
  }
  const coinciden = mejor && mejor.MAD === datos.menor_mad.MAD;
  if (mejor) alternativa(coinciden ? "Mayor r y menor MAD" : "Mayor r", mejor);
  if (!coinciden) alternativa("Menor error absoluto medio", datos.menor_mad);
  const enlace = crear("a", "Ver todos los parámetros ↓");
  enlace.href = "#comparacion-r";
  destino.appendChild(enlace);
  destino.appendChild(crear("p", "Al calcular con un parámetro, los indicadores se vuelven a medir en todos sus periodos disponibles."));
}
