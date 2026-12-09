"""Primera derivada mediante diferencias finitas."""
import math
import sympy as sp
from .nucleo import VAR, parsear, numerica, evaluar
from .desarrollo import evaluar_texto

def resolver(cuerpo):
    x, h = float(cuerpo["x"]), float(cuerpo["h"])
    if not math.isfinite(x) or not math.isfinite(h) or h <= 0:
        raise ValueError("x debe ser finito y h debe ser positivo y finito")
    metodo = cuerpo.get("metodo", "todos")
    opciones = {
        "progresiva": ("Progresiva", 0, 1, "O(h)"),
        "regresiva": ("Regresiva", -1, 0, "O(h)"),
        "central": ("Central", -1, 1, "O(h²)"),
    }
    if metodo != "todos" and metodo not in opciones:
        raise ValueError("Método desconocido")
    restricciones = []
    expr = parsear(cuerpo["f"], restricciones=restricciones)
    for parte in restricciones:
        evaluar(numerica(parte),x)
    if expr.free_symbols - {VAR}:
        raise ValueError("La función solo puede depender de x")
    fn = numerica(expr)
    y0 = evaluar(fn,x)
    derivada = sp.diff(expr, VAR)
    try:
        exacta = evaluar(numerica(derivada), x)
        if expr.has(sp.Abs) or expr.has(sp.Pow) and any(p.exp.is_integer is not True for p in expr.atoms(sp.Pow)):
            t = sp.Rational(str(x))
            cociente = (expr-expr.subs(VAR,t))/(VAR-t)
            izq, der = [sp.limit(cociente,VAR,t,dir=l) for l in ("-","+")]
            if izq != der or der.is_real is not True or der.is_finite is not True:
                raise ValueError("No hay derivada bilateral")
            exacta = float(der)
    except (ValueError, TypeError, NotImplementedError):
        exacta = None
    fmt = lambda v: "—" if v is None else format(v, ".12g")
    resultados = [["Derivada simbólica evaluada (referencia)", fmt(exacta)]]
    pasos = [{"titulo": "Datos", "detalle": f"x = {fmt(x)}; h = {fmt(h)}; f(x) = {expr}"}]
    filas, puntos, secantes, avisos = [], {}, [], []
    pasos.append({"titulo":"Derivación simbólica", "latex":sp.latex(sp.Eq(sp.Derivative(expr,VAR,evaluate=False),derivada,evaluate=False)),
                  "detalle":f"f′(x) = {derivada}\nf′({x}) ≈ {fmt(exacta)}"})
    if exacta is None:
        avisos.append("No se pudo verificar una derivada bilateral finita. Las secantes no prueban derivabilidad.")
    else:
        secantes.append({"nombre":"Tangente","tipo":"linea","puntos":[[x+s*h,y0+s*h*exacta] for s in (-1,1)]})
    for clave, (nombre, i, j, orden) in opciones.items():
        if metodo not in ("todos", clave):
            continue
        try:
            a, b = x+i*h, x+j*h
            if not math.isfinite(a) or not math.isfinite(b) or a == b or (i and a == x) or (j and b == x):
                raise ValueError("Paso fuera de rango o demasiado pequeño")
            ya, yb = evaluar(fn, a), evaluar(fn, b)
            divisor = (j-i)*h
            d = (yb-ya)/divisor
            if not math.isfinite(d):
                raise ValueError("Resultado no finito")
            ea = abs(d-exacta) if exacta is not None else None
            er = ea/abs(exacta)*100 if exacta not in (None,0) else None
            resultados.append([nombre, fmt(d)])
            relativo = ea/abs(exacta) if exacta not in (None,0) else None
            k, factor = (3,h*h/6) if clave=="central" else (2,h/2)
            estimacion = "Sin estimación local de truncamiento."
            if exacta is not None and not expr.has(sp.Abs):
                superior = sp.diff(expr, VAR, k)
                try:
                    valor = evaluar(numerica(superior),x)
                    estimacion = f"Término principal (si f es suave): f^({k}) = {superior}, |{fmt(valor)}| × {fmt(factor)} ≈ {fmt(abs(valor)*factor)}"
                except (ValueError, TypeError):
                    pass
            filas.append([nombre, fmt(d), fmt(ea), fmt(relativo), fmt(er), orden])
            pasos.append({"titulo": nombre, "latex":r"f'(x)\approx\frac{f(b)-f(a)}{b-a}", "detalle": "\n".join([
                f"a = {fmt(x)} + ({i}) × {fmt(h)} = {fmt(a)}",
                f"b = {fmt(x)} + ({j}) × {fmt(h)} = {fmt(b)}",
                evaluar_texto("f",expr,a,ya), evaluar_texto("f",expr,b,yb),
                f"Numerador = {fmt(yb)} − ({fmt(ya)}) = {fmt(yb-ya)}",
                f"Denominador = ({j} − ({i})) × {fmt(h)} = {fmt(divisor)}",
                f"f'(x) ≈ {fmt(yb-ya)} / {fmt(divisor)} = {fmt(d)}",
                f"Error absoluto = |{fmt(d)} − ({fmt(exacta)})| = {fmt(ea)}" if exacta is not None else "Referencia no disponible.",
                f"Er = {fmt(ea)} / |{fmt(exacta)}| = {fmt(relativo)}, Ep = 100 × Er = {fmt(er)} %" if relativo is not None else "Er y Ep no definidos.",
                estimacion
            ])})
            puntos[a], puntos[b] = ya, yb
            secantes.append({"nombre": nombre, "tipo": "linea", "puntos": [[a,ya],[b,yb]]})
        except (ValueError, OverflowError) as err:
            if metodo != "todos":
                raise
            avisos.append(f"{nombre}: {err}")
    if not filas:
        raise ValueError("; ".join(avisos))
    return {"resultados": resultados, "pasos": pasos,
            "tablas": [{"titulo": "Comparación de derivadas", "columnas": ["Método", "Aproximación", "Error absoluto", "Error relativo", "Error porcentual (%)", "Orden de truncamiento"], "filas": filas}],
            "aviso": "; ".join(avisos) or None,
            "info": "La diferencia central tiene error de truncamiento O(h²) para funciones suficientemente suaves. Un h excesivamente pequeño puede aumentar el error de redondeo. La referencia simbólica no garantiza que exista la derivada en puntos no suaves.",
            "puntos_diferencias": sorted(puntos.items()), "secantes": secantes}
