(() => {
"use strict";
const root=document.documentElement;
const theme=document.getElementById("tema-numerix");
function syncTheme(){const dark=root.dataset.tema!=="claro";theme.textContent=dark?"☀ Claro":"☾ Oscuro";theme.setAttribute("aria-label",dark?"Activar tema claro":"Activar tema oscuro");}
theme.addEventListener("click",()=>{root.dataset.tema=root.dataset.tema==="claro"?"oscuro":"claro";try{localStorage.setItem("numerix-tema",root.dataset.tema);}catch(_){}syncTheme();});
syncTheme();
const present=document.getElementById("presentar-numerix");
function setPresent(active){document.body.classList.toggle("numerix-presentacion",active);present.setAttribute("aria-pressed",String(active));present.querySelector("span").textContent=active?"Salir":"Presentar";}
present.addEventListener("click",()=>setPresent(!document.body.classList.contains("numerix-presentacion")));
const dialog=document.getElementById("buscador-global"), input=document.getElementById("consulta-global");
const links=[...document.querySelectorAll("#resultados-globales a")];
const norm=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
function filter(){const q=norm(input.value);let count=0;links.forEach(a=>{a.hidden=!norm(a.dataset.terminos).includes(q);if(!a.hidden)count++;});document.getElementById("busqueda-vacia").hidden=count>0;}
function open(){if(!dialog.open){dialog.showModal();input.value="";filter();input.focus();}}
document.getElementById("abrir-buscador").addEventListener("click",open);
document.getElementById("cerrar-buscador").addEventListener("click",()=>dialog.close());
input.addEventListener("input",filter);
input.addEventListener("keydown",e=>{if(e.key==="Enter"){const first=links.find(a=>!a.hidden);if(first){e.preventDefault();first.click();}}});
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();open();}if(e.key==="Escape"&&!dialog.open)setPresent(false);});
})();
