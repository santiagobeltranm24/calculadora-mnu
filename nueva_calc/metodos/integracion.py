"""Cuadratura de Newton-Cotes cerrada: trapecio y Simpson 1/3."""
import math
from .nucleo import VAR, parsear, numerica, evaluar
from .desarrollo import evaluar_texto


def trapecio(cuerpo):
    return _resolver(cuerpo, False)


def simpson(cuerpo):
    return _resolver(cuerpo, True)


def simpson38(cuerpo):
    return _resolver(cuerpo, False, tres_octavos=True)


def _resolver(cuerpo, simpson, tres_octavos=False):
    a, b = float(cuerpo["a"]), float(cuerpo["b"])
    n_val = float(cuerpo["n"])
    if not math.isfinite(n_val) or not n_val.is_integer() or not 1 <= n_val <= 200:
        raise ValueError("n debe ser un entero entre 1 y 200")
    n = int(n_val)
    if tres_octavos and n % 3:
        raise ValueError("Simpson 3/8 requiere n múltiplo de 3 (3, 6, 9, ...)")
    if simpson and n % 2:
        raise ValueError("Simpson 1/3 requiere n par (2, 4, 6, ...)")
    if not math.isfinite(a) or not math.isfinite(b):
        raise ValueError("Los límites deben ser finitos")
    h = (b-a)/n
    if not math.isfinite(h) or (a != b and h == 0):
        raise ValueError("Intervalo fuera de rango")
    expr = parsear(cuerpo["f"])
    if expr.free_symbols - {VAR}:
        raise ValueError("La función solo puede depender de x")
    fn = numerica(expr)
    xs = [a+i*h for i in range(n)] + [b]
    if a != b and any(x == y for x,y in zip(xs,xs[1:])):
        raise ValueError("Subintervalos demasiado pequeños para la precisión disponible")
    ys = [evaluar(fn,x) for x in xs]
    pesos = [1 if i in (0,n) else (4 if simpson and i%2 else 2) for i in range(n+1)]
    if tres_octavos:
        pesos = [1 if i in (0,n) else (2 if i%3 == 0 else 3) for i in range(n+1)]
    terminos = [w*y for w,y in zip(pesos,ys)]
    suma = math.fsum(terminos)
    divisor = 3 if simpson else 2
    integral = (3*h/8 if tres_octavos else h/divisor)*suma
    if not math.isfinite(integral):
        raise ValueError("Resultado no finito")
    fmt = lambda v: format(v, ".12g")
    filas = [[i,fmt(x),fmt(y),w,fmt(t)] for i,(x,y,w,t) in enumerate(zip(xs,ys,pesos,terminos))]
    nombre = "Simpson 3/8" if tres_octavos else ("Simpson 1/3" if simpson else "Trapecio")
    factor = f"3 × {fmt(h)}/8" if tres_octavos else f"{fmt(h)}/{divisor}"
    regla_pesos = "Los múltiplos de 3 interiores tienen peso 2 y los demás peso 3." if tres_octavos else ("Los interiores impares tienen peso 4 y los pares peso 2." if simpson else "Los interiores tienen peso 2.")
    pasos = [
        {"titulo":"Tamaño del paso", "detalle":f"h = ({fmt(b)} − ({fmt(a)})) / {n} = {fmt(h)}"},
        {"titulo":"Evaluación y ponderación", "detalle":"Los extremos tienen peso 1. " + regla_pesos + " Consulta cada sustitución en la tabla."},
        *[{"titulo":f"Nodo {i}: evaluación y peso", "detalle":f"x_{i} = {fmt(a)} + {i} × ({fmt(h)}) ≈ {fmt(x)}\n"+evaluar_texto("f",expr,x,y)+f"\n{w} × ({fmt(y)}) = {fmt(t)}"} for i,(x,y,w,t) in enumerate(zip(xs,ys,pesos,terminos))],
        {"titulo":"Suma ponderada", "detalle": " + ".join(fmt(t) for t in terminos) + " = " + fmt(suma)},
        {"titulo":"Integral aproximada", "detalle":f"I ≈ ({factor}) × ({fmt(suma)}) = {fmt(integral)}"},
    ]
    curvas = []
    if tres_octavos:
        for i in range(0,n,3):
            for j in range(25):
                if i and j == 0:
                    continue
                t = j/8
                x = xs[i]+(xs[i+3]-xs[i])*t/3
                y = math.fsum(ys[i+k]*math.prod((t-m)/(k-m) for m in range(4) if m != k) for k in range(4))
                if math.isfinite(x) and math.isfinite(y):
                    curvas.append([x,y])
    elif simpson:
        for i in range(0,n,2):
            y0,y1,y2 = ys[i:i+3]
            puntos = []
            for j in range(17):
                t = j/8
                x = xs[i]+(xs[i+2]-xs[i])*t/2
                y = y0*(t-1)*(t-2)/2 - y1*t*(t-2) + y2*t*(t-1)/2
                if math.isfinite(x) and math.isfinite(y):
                    puntos.append([x,y])
            curvas.extend(puntos if i == 0 else puntos[1:])
    else:
        curvas = list(zip(xs,ys))
    return {
        "resultados":[["Método", nombre + (" simple" if n == (3 if tres_octavos else (2 if simpson else 1)) else " compuesto")],["Integral aproximada",fmt(integral)],["Paso h",fmt(h)],["Subintervalos",str(n)]],
        "tablas":[{"titulo":"Nodos y pesos de cuadratura","columnas":["i","xᵢ","f(xᵢ)","Peso","Peso × f(xᵢ)"],"filas":filas}],
        "pasos":pasos,"aviso":None,
        "info":"Error global de truncamiento " + ("O(h⁴) si f tiene cuarta derivada continua." if simpson or tres_octavos else "O(h²) si f tiene segunda derivada continua.") + " La integral es orientada: invertir los límites cambia su signo.",
        "nodos":list(zip(xs,ys)), "curva_cuadratura":curvas,
    }
