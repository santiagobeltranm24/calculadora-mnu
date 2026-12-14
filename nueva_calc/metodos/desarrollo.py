"""Explicación de las operaciones usando los valores reales del algoritmo."""
import re
import sympy as sp
from .nucleo import VAR, parsear

def fmt(v):
    return "—" if v is None else format(v, ".12g")

def sustituir(expr, x):
    return re.sub(r"\bx\b", lambda _: "(" + fmt(x) + ")", str(expr)).replace("**", "^")

def evaluar_texto(nombre, expr, x, valor):
    return f"{nombre}({fmt(x)}) = {sustituir(expr,x)} ≈ {fmt(valor)}"

def raices(slug, cuerpo, r):
    expr = parsear(cuerpo.get("f", cuerpo.get("g")))
    tol = float(cuerpo.get("tol",1e-6))
    d = sp.diff(expr, VAR)
    d2 = sp.diff(d, VAR)
    pasos = []
    def agregar(titulo, lineas):
        pasos.append({"titulo":titulo,"detalle":"\n".join(lineas)})
    agregar("Función y datos iniciales", [str(expr), "Tolerancia = "+fmt(tol)])
    if slug in ("newton","newton-segundo-orden","punto-fijo"):
        agregar("Derivada simbólica", ["d/dx ["+str(expr)+"] = "+str(d)] + (["d/dx ["+str(d)+"] = "+str(d2)] if slug=="newton-segundo-orden" else []))
    anterior = None
    for i,f in enumerate(r["tabla"],1):
        z=lambda k:fmt(f.get(k))
        if slug in ("newton","newton-segundo-orden","punto-fijo"):
            xi=f["xi"]
            if slug=="punto-fijo":
                nuevo=f["gxi"]
                lineas=[evaluar_texto("g",expr,xi,nuevo),f"x nuevo = g({z('xi')}) = {fmt(nuevo)}"]
            else:
                nuevo=f["xn"]
                a,b=f["fxi"],f["dfxi"]
                lineas=[evaluar_texto("f",expr,xi,a),evaluar_texto("f'",d,xi,b)]
                if slug=="newton":
                    q=a/b
                    lineas += [f"Cociente = {fmt(a)} / ({fmt(b)}) = {fmt(q)}"]
                else:
                    c=f["d2fxi"]; num=a*b; den=b*b-a*c; q=num/den
                    lineas += [evaluar_texto("f''",d2,xi,c),f"Numerador = ({fmt(a)}) × ({fmt(b)}) = {fmt(num)}",f"Denominador = ({fmt(b)})² − ({fmt(a)}) × ({fmt(c)}) = {fmt(den)}",f"Cociente = {fmt(num)} / ({fmt(den)}) = {fmt(q)}"]
                lineas += [f"x nuevo = {fmt(xi)} − ({fmt(q)}) = {fmt(nuevo)}"]
            lineas += [f"Error = |{fmt(nuevo)} − ({fmt(xi)})| = {z('error')}"]
        elif slug in ("biseccion","falsa-posicion"):
            a,b,fa,fb,c,fc=[f[k] for k in ("a","b","fa","fb","c","fc")]
            lineas=[evaluar_texto("f",expr,a,fa),evaluar_texto("f",expr,b,fb)]
            if slug=="biseccion":
                lineas += [f"a + b = {fmt(a)} + ({fmt(b)}) = {fmt(a+b)}",f"c = {fmt(a+b)} / 2 = {fmt(c)}",f"Cota del error = ({fmt(b)} − ({fmt(a)}))/2 = {z('error')}"]
            else:
                num=a*fb-b*fa;den=fb-fa
                lineas += [f"a·f(b) = {fmt(a)} × ({fmt(fb)}) = {fmt(a*fb)}",f"b·f(a) = {fmt(b)} × ({fmt(fa)}) = {fmt(b*fa)}",f"Numerador = {fmt(a*fb)} − ({fmt(b*fa)}) = {fmt(num)}",f"Denominador = {fmt(fb)} − ({fmt(fa)}) = {fmt(den)}",f"c = {fmt(num)} / ({fmt(den)}) = {fmt(c)}",("Primera iteración: aún no existe error entre aproximaciones." if anterior is None else f"Error = |{fmt(c)} − ({fmt(anterior)})| = {z('error')}")]
            lineas += [evaluar_texto("f",expr,c,fc)]
            if fc==0: lineas += ["f(c) = 0: raíz encontrada."]
            elif f["error"] is None or f["error"]>tol or (slug=="falsa-posicion" and abs(fc)>tol):
                lineas += [f"f(a) × f(c) = {fmt(fa)} × ({fmt(fc)}) = {fmt(fa*fc)}",f"Siguiente intervalo: [{fmt(a)}, {fmt(c)}]" if (fa>0)!=(fc>0) else f"Siguiente intervalo: [{fmt(c)}, {fmt(b)}]"]
            anterior=c
        else:
            a,b,fa,fb,nuevo=[f[k] for k in ("xa","xb","fa","fb","xn")]
            dx=b-a; den=fb-fa; num=fb*dx
            lineas=[evaluar_texto("f",expr,a,fa),evaluar_texto("f",expr,b,fb),f"Δx = {fmt(b)} − ({fmt(a)}) = {fmt(dx)}",f"Numerador = {fmt(fb)} × ({fmt(dx)}) = {fmt(num)}",f"Denominador = {fmt(fb)} − ({fmt(fa)}) = {fmt(den)}",f"Cociente = {fmt(num)} / ({fmt(den)}) = {fmt(num/den)}",f"x nuevo = {fmt(b)} − ({fmt(num/den)}) = {fmt(nuevo)}",f"Error = |{fmt(nuevo)} − ({fmt(b)})| = {z('error')}"]
        if f["error"] is not None:
            lineas += [f"Comparación: {z('error')} {'≤' if f['error']<=tol else '>'} {fmt(tol)}"]
        if slug != "biseccion":
            valor = r["puntos"][i + (1 if slug in ("secante","falsa-posicion") else 0)][1]
            if slug == "punto-fijo":
                valor -= nuevo
            residuo = abs(valor)
            etiqueta = "|g(x nuevo) − x nuevo|" if slug == "punto-fijo" else "|f(x nuevo)|"
            lineas.append(f"Residuo {etiqueta} = {fmt(residuo)} {'≤' if residuo<=tol else '>'} {fmt(tol)}")
            if residuo == 0:
                lineas.append("El residuo calculado es cero. Se detiene la iteración.")
        agregar(f"Iteración {i} — desarrollo completo",lineas)
    return pasos
