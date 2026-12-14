const formulasNumerix = {
  biseccion: "c=\\frac{a+b}{2}",
  "falsa-posicion":"c=\\frac{af(b)-bf(a)}{f(b)-f(a)}",
  newton:"x_{n+1}=x_n-\\frac{f(x_n)}{f'(x_n)}",
  "newton-segundo-orden":"x_{n+1}=x_n-\\frac{f f'}{(f')^2-f f''}\\bigg|_{x_n}",
  secante:"x_{n+1}=x_n-\\frac{f(x_n)(x_n-x_{n-1})}{f(x_n)-f(x_{n-1})}",
  "punto-fijo":"x_{n+1}=g(x_n)",
  "newton-sistemas":"J_F(X_k)\\Delta X=-F(X_k),\\quad X_{k+1}=X_k+\\lambda_k\\Delta X",
  gauss:"[A\\mid b]\\longrightarrow[U\\mid c]",
  "gauss-jordan":"[A\\mid b]\\longrightarrow[I\\mid x]",
  jacobi:"x_i^{(k+1)}=\\frac{b_i-\\sum_{j\\ne i}a_{ij}x_j^{(k)}}{a_{ii}}",
  "gauss-seidel":"x_i^{(k+1)}=\\frac{b_i-\\sum_{j<i}a_{ij}x_j^{(k+1)}-\\sum_{j>i}a_{ij}x_j^{(k)}}{a_{ii}}",
  trapecio:"T_n=\\frac h2\\left(f_0+2\\sum_{i=1}^{n-1}f_i+f_n\\right)",
  "simpson-13":"S_n=\\frac h3\\sum_{j=0}^{n/2-1}(f_{2j}+4f_{2j+1}+f_{2j+2})",
  "simpson-38":"S_n=\\frac{3h}8\\sum_{j=0}^{n/3-1}(f_{3j}+3f_{3j+1}+3f_{3j+2}+f_{3j+3})",
  "diferenciacion-numerica":"f'(x)=\\lim_{h\\to0}\\frac{f(x+h)-f(x)}h",
  "redondeo-truncamiento":"E_a=|x-\\hat x|,\\quad E_r=\\frac{E_a}{|x|}\\;(x\\ne0)",
  taylor:"P_n(x)=\\sum_{k=0}^n\\frac{f^{(k)}(a)}{k!}(x-a)^k",
  lagrange:"P(x)=\\sum_i y_i\\prod_{j\\ne i}\\frac{x-x_j}{x_i-x_j}",
  "interpolacion-lineal":"y=y_0+\\frac{x-x_0}{x_1-x_0}(y_1-y_0)",
  "newton-adelante":"P(x)=\\sum_{k=0}^n\\binom{(x-x_0)/h}{k}\\Delta^k y_0",
  "diferencias-divididas":"P(x)=\\sum_{k=0}^nf[x_0,\\ldots,x_k]\\prod_{j=0}^{k-1}(x-x_j)",
  "regresion-lineal":"\\hat y=a+bx",
  "regresion-potencial":"\\hat y=ax^b",
  "regresion-exponencial":"\\hat y=ae^{bx}",
  "regresion-cuadratica":"\\hat y=a+bx+cx^2",
  "series-de-tiempo":"\\mathrm{MAD}=\\frac{\\sum|e_t|}{m},\\quad\\mathrm{MSE}=\\frac{\\sum e_t^2}{m}"
};
function matematica(host, tex){
  if(!tex || !window.katex)return;
  const box=document.createElement("div");
  box.className="formula-numerix";
  try{
    katex.render(tex,box,{displayMode:true,trust:false,throwOnError:true});
    host.appendChild(box);
  }catch{ /* El procedimiento textual sigue disponible. */ }
}
// Tutorial paso a paso reutilizable para todos los métodos.
function crearTutorPasos(contenedor, pasos) {
  if (!contenedor) return;
  contenedor.replaceChildren();
  if (!Array.isArray(pasos) || pasos.length===0) return;
  const guia=document.createElement("section");guia.className="tutorial-activo";
  const encabezado=document.createElement("div");encabezado.className="tutorial-cabecera";
  const rotulo=document.createElement("strong");rotulo.textContent="Desarrollo completo";
  const progreso=document.createElement("span");progreso.className="tutorial-progreso";encabezado.append(rotulo,progreso);guia.appendChild(encabezado);
  const barra=document.createElement("div");barra.className="tutorial-barra";
  const relleno=document.createElement("div");relleno.className="tutorial-relleno";barra.appendChild(relleno);guia.appendChild(barra);
  const tarjeta=document.createElement("article");tarjeta.className="tutorial-tarjeta";guia.appendChild(tarjeta);
  const controles=document.createElement("div");controles.className="tutorial-controles";
  const anterior=document.createElement("button");anterior.type="button";anterior.className="boton-suave";anterior.textContent="← Anterior";
  const siguiente=document.createElement("button");siguiente.type="button";siguiente.className="boton";siguiente.textContent="Siguiente →";
  const todo=document.createElement("button");todo.type="button";todo.className="boton-suave";todo.textContent="Ver todos";
  controles.append(anterior,siguiente,todo);guia.appendChild(controles);
  let indice=0;let todos=true;
  const pintar=()=>{
    tarjeta.replaceChildren();
    const visible=todos?pasos:[pasos[indice]];
    visible.forEach((paso,j)=>{
      const d=document.createElement("div");d.className="tutorial-paso";
      const h=document.createElement("h3");h.textContent="Paso "+(todos?j+1:indice+1)+" · "+paso.titulo;
      d.appendChild(h);
      matematica(d,paso.latex || (/Fórmula/.test(paso.titulo) && formulasNumerix[location.pathname.split("/").pop()]));
      String(paso.detalle||"").split("\n").filter(Boolean).forEach(linea=>{
        const p=document.createElement("p");p.className="operacion-numerix";p.textContent=linea;d.appendChild(p);
      });
      if(Array.isArray(paso.matriz)){
        if(paso.matriz.length<=6 && paso.matriz.flat().every(Number.isFinite)){
          matematica(d,"\\begin{bmatrix}"+paso.matriz.map(row=>row.map(v=>Number(v.toPrecision(8))).join("&")).join("\\\\")+"\\end{bmatrix}");
        }
        const tabla=document.createElement("table");tabla.className="matriz";
        paso.matriz.forEach(fila=>{const tr=document.createElement("tr");fila.forEach(v=>{const td=document.createElement("td");td.textContent=typeof v==="number"?Number(v.toPrecision(10)):String(v);tr.appendChild(td);});tabla.appendChild(tr);});
        const wrap=document.createElement("div");wrap.className="tabla-envoltura";wrap.appendChild(tabla);d.appendChild(wrap);
      }
      tarjeta.appendChild(d);
    });
    progreso.textContent=todos?"Todos los pasos":(indice+1)+" / "+pasos.length;
    relleno.style.width=(todos?100:(indice+1)/pasos.length*100)+"%";
    anterior.disabled=todos||indice===0;
    siguiente.disabled=todos||indice===pasos.length-1;
    todo.textContent=todos?"Ver uno a uno":"Ver todos";
  };
  anterior.addEventListener("click",()=>{indice=Math.max(0,indice-1);pintar();});
  siguiente.addEventListener("click",()=>{indice=Math.min(pasos.length-1,indice+1);pintar();});
  todo.addEventListener("click",()=>{todos=!todos;pintar();});
  contenedor.appendChild(guia);
  pintar();
}
