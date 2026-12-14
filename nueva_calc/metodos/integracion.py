"""Cuadratura de Newton-Cotes cerrada: trapecio, Simpson 1/3 y Simpson 3/8."""
import math
import sympy as sp
from sympy.calculus.util import continuous_domain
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
    restricciones = []
    expr = parsear(cuerpo["f"], restricciones=restricciones)
    dominio = sp.Interval(*sorted([sp.Rational(str(a)),sp.Rational(str(b))]))
    for parte in restricciones:
        if continuous_domain(parte, VAR, dominio) != dominio:
            raise ValueError("La expresión original no está definida en todo el intervalo")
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
    errores = _errores(expr, a, b, h, n, integral, simpson, tres_octavos, pasos)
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
        "resultados":[["Método", nombre + (" simple" if n == (3 if tres_octavos else (2 if simpson else 1)) else " compuesto")],["Integral aproximada",fmt(integral)],["Paso h",fmt(h)],["Subintervalos",str(n)]] + errores,
        "tablas":[{"titulo":"Nodos y pesos de cuadratura","columnas":["i","xᵢ","f(xᵢ)","Peso","Peso × f(xᵢ)"],"filas":filas}],
        "pasos":pasos,"aviso":None,
        "info":"Error global de truncamiento " + ("O(h⁴) si f tiene cuarta derivada continua." if simpson or tres_octavos else "O(h²) si f tiene segunda derivada continua.") + " La integral es orientada: invertir los límites cambia su signo.",
        "nodos":list(zip(xs,ys)), "curva_cuadratura":curvas,
    }


def _errores(expr, a, b, h, n, q, simpson, tres, pasos):
    A, B = map(lambda t: sp.Rational(str(t)), (a, b))
    intervalo = sp.Interval(min(A,B), max(A,B))
    if A != B and continuous_domain(expr, VAR, intervalo) != intervalo:
        raise ValueError("Hay discontinuidades o puntos fuera del dominio. Se requiere una integral propia.")
    integral = sp.Integral(expr, (VAR, A, B))
    try:
        F = sp.integrate(expr, VAR, risch=False) if expr.count_ops() <= 18 else None
        valor = F.subs(VAR,B)-F.subs(VAR,A) if F is not None and not F.has(sp.Integral) else integral
        if valor.has(sp.Float) or valor.is_finite is not True or valor.is_real is not True:
            valor = integral
    except (ValueError, NotImplementedError, ArithmeticError):
        valor = integral
    if valor.has(sp.Integral):
        valor = integral
    exacto = not valor.has(sp.Integral)
    ref = valor.evalf(45, strict=True) if valor != 0 else sp.S.Zero
    if ref.is_finite is not True or ref.is_real is not True:
        raise ValueError("No se pudo verificar la convergencia de la referencia")
    tipo = "Integral exacta" if exacto else "Referencia numérica aproximada"
    detalle = f"F(x) = {F}\nF({B}) − F({A}) = {valor}" if exacto else "Cuadratura numérica con 45 dígitos de precisión solicitados"
    pasos.append({"titulo":tipo, "detalle":detalle+f"\nI ≈ {ref}",
                  "latex":sp.latex(integral)+("="+sp.latex(valor) if exacto else r"\approx "+sp.latex(ref))})
    ea = abs(sp.Float(q,45)-ref)
    er = ea/abs(ref) if ref != 0 else None
    fmt = lambda t: "No definido" if t is None else str(sp.N(t,12))
    ep = 100*er if er is not None else None
    resultados = [[tipo,str(valor) if exacto else str(ref)],["Error absoluto",fmt(ea)],
                  ["Error relativo",fmt(er)],["Error porcentual (%)",fmt(ep)]]
    pasos.append({"titulo":"Errores respecto a la referencia",
                  "detalle":f"Ea = |{q!r} − ({fmt(ref)})| ≈ {fmt(ea)}\n"+
                  (f"Er = {fmt(ea)} / |{fmt(ref)}| ≈ {fmt(er)}\nEp = 100 × {fmt(er)} ≈ {fmt(ep)} %"
                   if er is not None else "Con referencia cero no se definen Er ni Ep.")+
                  "\nEl error observado incluye el redondeo de la aritmética de máquina."})
    k, d = (4,80) if tres else (4,180) if simpson else (2,12)
    derivada = sp.diff(expr,VAR,k)
    texto = f"f^({k})(x) = {derivada}\n"
    if derivada.is_polynomial(VAR) and derivada.as_poly(VAR).degree() <= 4 and not expr.has(sp.Abs):
        m = sp.maximum(abs(derivada),VAR,intervalo) if A != B else abs(derivada.subs(VAR,A))
        cota = abs(B-A)*abs((B-A)/n)**k*m/d
        texto += f"M = máx |f^({k})| = {m}\n|E| ≤ |{b} − ({a})| × |{h}|^{k} × {m} / {d} ≈ {fmt(cota)}"
        resultados.append(["Cota de truncamiento",fmt(cota)])
    elif not derivada.has(sp.DiracDelta,sp.sign) and continuous_domain(derivada,VAR,intervalo)==intervalo:
        fn = numerica(derivada)
        muestras = [abs(evaluar(fn,a+(b-a)*i/32)) for i in range(33)]
        m = max(muestras)
        estimado = abs(b-a)*abs(h)**k*m/d
        texto += f"Máximo en 33 muestras ≈ {m:.10g}. No constituye una cota.\n|{b} − ({a})| × |{h}|^{k} × {m:.10g} / {d} ≈ {estimado:.10g}"
        resultados.append(["Estimación de truncamiento",f"{estimado:.10g}"])
    else:
        texto += "No se verificó la regularidad requerida para estimar el truncamiento."
    pasos.append({"titulo":"Truncamiento de la regla compuesta","detalle":texto,
                  "latex":rf"|E|\leq\frac{{|b-a|\,|h|^{{{k}}}}}{{{d}}}M_{k}\quad(M_{k}=\max |f^{{({k})}}|)"})
    return resultados
