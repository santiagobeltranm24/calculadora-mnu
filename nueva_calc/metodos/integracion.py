"""Cuadratura de Newton-Cotes cerrada: trapecio, Simpson 1/3 y Simpson 3/8."""
import math
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import sympy as sp
from sympy.calculus.util import continuous_domain
from .nucleo import VAR, funcion_real, numerica, evaluar
from .desarrollo import evaluar_texto


@dataclass(frozen=True)
class Regla:
    nombre: str
    pesos: tuple
    numerador: int
    divisor: int
    orden: int
    divisor_error: int

    @property
    def paso(self):
        return len(self.pesos) - 1

    @property
    def maximo(self):
        return 200 - 200 % self.paso

    @property
    def requisito(self):
        return f"n entero de {2*self.paso} a {self.maximo}" + (
            "" if self.paso == 1 else f", múltiplo de {self.paso}")


REGLAS = {
    "trapecio": Regla("Trapecio", (1, 1), 1, 2, 2, 12),
    "simpson-13": Regla("Simpson 1/3", (1, 4, 1), 1, 3, 4, 180),
    "simpson-38": Regla("Simpson 3/8", (1, 3, 3, 1), 3, 8, 4, 80),
}


# Las llamadas originales siguen admitiendo ambas variantes según n.
def trapecio(cuerpo):
    return resolver(cuerpo, REGLAS["trapecio"])


def simpson(cuerpo):
    return resolver(cuerpo, REGLAS["simpson-13"])


def simpson38(cuerpo):
    return resolver(cuerpo, REGLAS["simpson-38"])


def _subintervalos(cuerpo, regla, variante):
    if variante not in (None, "simple", "compuesto"):
        raise ValueError("Variante de integración desconocida")
    if variante == "simple" and "n" not in cuerpo:
        return regla.paso
    try:
        n = Decimal(str(cuerpo.get("n", "")))
    except InvalidOperation:
        raise ValueError("Introduce un número entero de subintervalos")
    if not n.is_finite() or not 1 <= n <= 200 or n != n.to_integral_value():
        raise ValueError("n debe ser un entero entre 1 y 200")
    n = int(n)
    if variante == "simple" and n != regla.paso:
        raise ValueError(f"{regla.nombre} simple usa n = {regla.paso}. Para repetir la regla elige la versión compuesta.")
    if n % regla.paso or (variante == "compuesto" and n < 2*regla.paso):
        raise ValueError(f"{regla.nombre} compuesto requiere {regla.requisito}.")
    return n


def resolver(cuerpo, regla, variante=None):
    n = _subintervalos(cuerpo, regla, variante)
    p = regla.paso
    simple = n == p
    nombre = regla.nombre + (" simple" if simple else " compuesto")
    try:
        a, b = float(cuerpo["a"]), float(cuerpo["b"])
    except (KeyError, ValueError, TypeError):
        raise ValueError("Introduce los dos límites de integración")
    if not math.isfinite(a) or not math.isfinite(b):
        raise ValueError("Los límites deben ser finitos")
    h = (b-a)/n
    if not math.isfinite(h) or (a != b and h == 0):
        raise ValueError("Intervalo fuera de rango")
    expr, fn = funcion_real(cuerpo.get("f"), (a, b))
    xs = [a+i*h for i in range(n)] + [b]
    if a != b and any(x == y for x,y in zip(xs,xs[1:])):
        raise ValueError("Subintervalos demasiado pequeños para la precisión disponible")
    ys = [evaluar(fn,x) for x in xs]
    # Al unir dos aplicaciones, el nodo compartido recibe 1 + 1.
    pesos = [0] * (n + 1)
    for inicio in range(0, n, p):
        for j, w in enumerate(regla.pesos):
            pesos[inicio+j] += w
    terminos = [w*y for w,y in zip(pesos,ys)]
    suma = math.fsum(terminos)
    factor = regla.numerador*h/regla.divisor
    integral = factor*suma
    if not math.isfinite(integral):
        raise ValueError("Resultado no finito")
    fmt = lambda v: format(v, ".12g")
    filas = [[i,fmt(x),fmt(y),w,fmt(t)] for i,(x,y,w,t) in enumerate(zip(xs,ys,pesos,terminos))]
    factor_texto = ("3 × " if regla.numerador == 3 else "") + f"({fmt(h)})/{regla.divisor}"
    pesos_texto = ", ".join(map(str, regla.pesos))
    if simple:
        detalle = f"Una aplicación en [{fmt(a)}, {fmt(b)}] con n = {p} y {p+1} nodos. Pesos en orden de recorrido ({pesos_texto})."
    else:
        detalle = (f"{n} / {p} = {n//p} aplicaciones de la regla. Cada grupo usa los pesos ({pesos_texto}). "
                   "En cada extremo compartido se suman los pesos 1 + 1 = 2.")
    pasos = [
        {"titulo":nombre, "detalle":detalle},
        {"titulo":"Tamaño del paso", "detalle":f"h = ({fmt(b)} − ({fmt(a)})) / {n} = {fmt(h)}"},
        *[{"titulo":f"Nodo {i}: evaluación y peso", "detalle":f"x_{i} = {fmt(a)} + {i} × ({fmt(h)}) ≈ {fmt(x)}\n"+evaluar_texto("f",expr,x,y)+f"\n{w} × ({fmt(y)}) = {fmt(t)}"} for i,(x,y,w,t) in enumerate(zip(xs,ys,pesos,terminos))],
        {"titulo":"Suma ponderada", "detalle": " + ".join(fmt(t) for t in terminos) + " = " + fmt(suma)},
        {"titulo":"Integral aproximada", "detalle":f"I ≈ ({factor_texto}) × ({fmt(suma)}) = {fmt(integral)}"},
    ]
    tablas = [{"titulo":"Nodos y pesos de cuadratura","columnas":["i","xᵢ","f(xᵢ)","Peso","Peso × f(xᵢ)"],"filas":filas}]
    if not simple:
        grupos = []
        for i in range(0, n, p):
            parcial = math.fsum(w*ys[i+j] for j,w in enumerate(regla.pesos))
            grupos.append([i//p+1, fmt(xs[i]), fmt(xs[i+p]), fmt(parcial), fmt(factor*parcial)])
        tablas.append({"titulo":"Aporte de cada aplicación de la regla",
                       "columnas":["Grupo","Desde","Hasta","Suma ponderada local","Integral parcial"],
                       "filas":grupos})
        pasos.append({"titulo":"Comprobación por grupos", "detalle":
                      " + ".join(f"({fila[-1]})" for fila in grupos) + f" ≈ {fmt(integral)}. El total usa los valores sin redondear."})
    errores = _errores(expr, a, b, h, n, integral, regla, pasos)
    curvas = []
    if p == 3:
        for i in range(0,n,3):
            for j in range(25):
                if i and j == 0:
                    continue
                t = j/8
                x = xs[i]+(xs[i+3]-xs[i])*t/3
                y = math.fsum(ys[i+k]*math.prod((t-m)/(k-m) for m in range(4) if m != k) for k in range(4))
                if math.isfinite(x) and math.isfinite(y):
                    curvas.append([x,y])
    elif p == 2:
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
    orden = ("O(h³)" if simple else "O(h²)") if p == 1 else ("O(h⁵)" if simple else "O(h⁴)")
    regularidad = "segunda" if p == 1 else "cuarta"
    tipo_error = "por aplicación" if simple else "global"
    info = (f"Error de truncamiento {tipo_error} {orden} si f tiene {regularidad} derivada continua. "
            "Invertir los límites cambia el signo de la integral.")
    if errores[-1] == ["Cota de truncamiento", "0"] and dict(errores)["Error absoluto"] != "0":
        info += " La regla es exacta en este caso. La diferencia observada se debe al redondeo numérico."
    return {
        "metodo":nombre, "subintervalos_por_grupo":p,
        "resultados":[["Método", nombre],["Integral aproximada",fmt(integral)],["Paso h",fmt(h)],["Subintervalos",str(n)]] + errores,
        "tablas":tablas, "pasos":pasos, "aviso":None,
        "info":info,
        "nodos":list(zip(xs,ys)), "curva_cuadratura":curvas,
    }


def _errores(expr, a, b, h, n, q, regla, pasos):
    A, B = map(lambda t: sp.Rational(str(t)), (a, b))
    intervalo = sp.Interval(min(A,B), max(A,B))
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
    k, d = regla.orden, regla.divisor_error
    simple = n == regla.paso
    # |b−a| = p |h| en una sola aplicación de p subintervalos.
    if simple:
        coef = Fraction(regla.paso, d)
        num = str(coef.numerator) if coef.numerator != 1 else ""
        latex = rf"\frac{{{num}|h|^{{{k+1}}}}}{{{coef.denominator}}}"
        sustitucion = f"({coef}) × |{h}|^{k+1}"
    else:
        latex = rf"\frac{{|b-a|\,|h|^{{{k}}}}}{{{d}}}"
        sustitucion = f"|{b} − ({a})| × |{h}|^{k} / {d}"
    titulo = "Truncamiento de la regla " + ("simple" if simple else "compuesta")
    derivada = sp.diff(expr,VAR,k)
    formula_error = rf"|E|\leq {latex}M_{k}\quad(M_{k}=\max |f^{{({k})}}|)"
    texto = f"f^({k})(x) = {derivada}\n"
    if derivada.is_polynomial(VAR) and derivada.as_poly(VAR).degree() <= 4 and not expr.has(sp.Abs):
        m = sp.maximum(abs(derivada),VAR,intervalo) if A != B else abs(derivada.subs(VAR,A))
        cota = abs(B-A)*abs((B-A)/n)**k*m/d
        texto += f"M = máx |f^({k})| = {m}\n|E| ≤ {sustitucion} × {m} ≈ {fmt(cota)}"
        resultados.append(["Cota de truncamiento",fmt(cota)])
    elif not derivada.has(sp.DiracDelta,sp.sign) and continuous_domain(derivada,VAR,intervalo)==intervalo:
        fn = numerica(derivada)
        muestras = [abs(evaluar(fn,a+(b-a)*i/32)) for i in range(33)]
        m = max(muestras)
        estimado = abs(b-a)*abs(h)**k*m/d
        texto += f"Máximo en 33 muestras ≈ {m:.10g}. No constituye una cota.\n{sustitucion} × {m:.10g} ≈ {estimado:.10g}"
        resultados.append(["Estimación de truncamiento",f"{estimado:.10g}"])
    else:
        formula_error = None
        texto += "No se verificó la regularidad requerida para estimar el truncamiento."
    pasos.append({"titulo":titulo, "detalle":texto, "latex":formula_error})
    return resultados
