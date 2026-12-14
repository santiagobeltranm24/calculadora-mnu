import math

from fractions import Fraction

from .nucleo import f6, leer_filas, polinomio_texto


def _puntos(cuerpo, minimo=2):
    filas = leer_filas(cuerpo, 2, minimo)
    if len(filas)>60:
        raise ValueError("Usa hasta 60 nodos para el desarrollo de interpolación")
    filas.sort(key=lambda p: p[0])
    xs = [p[0] for p in filas]
    ys = [p[1] for p in filas]
    if len(set(xs)) != len(xs):
        raise ValueError("Los valores de x deben ser distintos")
    return xs, ys


def _objetivo(cuerpo):
    try:
        x = float(cuerpo["x"])
        if not math.isfinite(x):
            raise ValueError
        return x
    except (KeyError, ValueError):
        raise ValueError("Escribe el valor de x a interpolar")


def _fuera_de_rango(xs, x):
    if x < xs[0] or x > xs[-1]:
        return "El valor x está fuera del rango de los datos: es extrapolación y la estimación es menos confiable"
    return None


def lineal(cuerpo):
    xs, ys = _puntos(cuerpo)
    x = _objetivo(cuerpo)

    i = 0
    for k in range(len(xs) - 1):
        if xs[k] <= x <= xs[k + 1]:
            i = k
            break
    else:
        i = 0 if x < xs[0] else len(xs) - 2

    x0, x1, y0, y1 = xs[i], xs[i + 1], ys[i], ys[i + 1]
    m = (y1 - y0) / (x1 - x0)
    y = y0 + m * (x - x0)

    return {
        "resultados": [
            ["x a interpolar", f6(x)],
            ["pendiente m", f6(m)],
            ["y interpolado", repr(y)],
        ],
        "tablas": [{
            "titulo": "Puntos utilizados",
            "columnas": ["punto", "x", "y"],
            "filas": [["(x0, y0)", f6(x0), f6(y0)], ["(x1, y1)", f6(x1), f6(y1)]],
        }],
        "pasos": [
            {"titulo": "Pendiente", "detalle": f"m = (y1 − y0) / (x1 − x0) = ({f6(y1)} − {f6(y0)}) / ({f6(x1)} − {f6(x0)}) = {f6(m)}"},
            {"titulo": "Valor interpolado", "detalle": f"y = y0 + m·(x − x0) = {f6(y0)} + {f6(m)}·({f6(x)} − {f6(x0)}) = {f6(y)}"},
        ],
        "aviso": _fuera_de_rango(xs, x),
        "info": "Se usa el tramo correspondiente o el tramo extremo más cercano para extrapolar.",
    }


def newton_adelante(cuerpo):
    xs, ys = _puntos(cuerpo)
    x = _objetivo(cuerpo)
    n = len(xs)

    h = xs[1] - xs[0]
    for i in range(1, n):
        if not math.isclose(xs[i] - xs[i - 1], h, rel_tol=1e-8, abs_tol=min(abs(h)*1e-5, 2*math.ulp(xs[i]))):
            raise ValueError("Los valores de x deben estar igualmente espaciados")

    columnas = [ys[:]]
    desarrollo = []
    for k in range(1,n):
        previa = columnas[-1]
        columna = [previa[i+1]-previa[i] for i in range(len(previa)-1)]
        columnas.append(columna)
        desarrollo.extend({"titulo":f"Diferencia de orden {k}, fila {i}","detalle":f"{previa[i+1]:.12g} − ({previa[i]:.12g}) = {v:.12g}"} for i,v in enumerate(columna))

    s = (x - xs[0]) / h
    suma = 0.0
    coef_s = 1.0
    filas_terminos = []
    for k in range(n):
        if k > 0:
            coef_s *= (s - (k - 1)) / k
        delta = columnas[k][0]
        termino = coef_s * delta
        suma += termino
        filas_terminos.append([str(k), f6(delta), f6(coef_s), f6(termino), f6(suma)])

    cabecera = ["x", "y"] + [f"Δ^{k}y" if k > 1 else "Δy" for k in range(1, n)]
    filas_dif = []
    for i in range(n):
        fila = [f6(xs[i])]
        for k in range(n):
            fila.append(f6(columnas[k][i]) if i < len(columnas[k]) else None)
        filas_dif.append(fila)

    return {
        "resultados": [
            ["paso h", f6(h)],
            ["s = (x − x0) / h", f6(s)],
            ["P(x) interpolado", repr(suma)],
        ],
        "tablas": [
            {"titulo": "Tabla de diferencias finitas", "columnas": cabecera, "filas": filas_dif},
            {"titulo": "Términos de la fórmula", "columnas": ["k", "Δ^k y0", "s(s−1)…(s−k+1) / k!", "término", "suma parcial"], "filas": filas_terminos},
        ],
        "pasos": [
            {"titulo": "Paso 1. Separación uniforme", "detalle": f"h = x1 − x0 = {f6(xs[1])} − {f6(xs[0])} = {f6(h)}"},
            {"titulo": "Paso 2. Variable normalizada", "detalle": f"s = (x − x0) / h = ({f6(x)} − {f6(xs[0])}) / {f6(h)} = {f6(s)}"},
            {"titulo": "Paso 3. Diferencias finitas", "detalle": "Cada columna Δ^k se forma restando valores consecutivos de la columna anterior. Los resultados completos están en la tabla."},
            *desarrollo,
            *[{"titulo":f"Término de orden {fila[0]}","detalle":f"({fila[1]}) × ({fila[2]}) = {fila[3]}\nSuma parcial = {fila[4]}"} for fila in filas_terminos],
            {"titulo":"Suma final","detalle":f"P(x) ≈ {suma:.12g}"},
        ],
        "aviso": _fuera_de_rango(xs, x),
        "info": "Requiere x igualmente espaciados; es más preciso cuando x está cerca del inicio de la tabla.",
    }


def _polinomio_resultante(xs, ys):
    """Desarrolla en aritmética racional los nodos decimales para el informe."""
    # Una expansión muy larga es menos legible que la combinación de bases.
    def por_bases():
        terminos = [f"({y})·L_{i}(x)" for i,y in enumerate(ys)]
        return ("P(x) = " + " + ".join(terminos) +
                "\nL_i(x) = Π_(j≠i) (x−x_j)/(x_i−x_j), con los nodos de la tabla.")

    if len(xs) > 20:
        return por_bases()
    nodos = [Fraction(str(x)) for x in xs]
    tabla = [Fraction(str(y)) for y in ys]
    coef = [tabla[0]]
    for k in range(1, len(xs)):
        tabla = [(tabla[i+1]-tabla[i])/(nodos[i+k]-nodos[i]) for i in range(len(xs)-k)]
        coef.append(tabla[0])
    # Horner para la forma de Newton. Cada paso multiplica por (x − x_i).
    pol = [coef[-1]]
    for t, c in zip(reversed(nodos[:-1]), reversed(coef[:-1])):
        pol = [pol[0]] + [a-t*b for a,b in zip(pol[1:], pol)] + [c-t*pol[-1]]
    if any(max(c.numerator.bit_length(), c.denominator.bit_length()) > 160 for c in pol):
        return por_bases()
    return "P(x) = " + polinomio_texto(pol)


def lagrange(cuerpo):
    xs, ys = _puntos(cuerpo)
    x = _objetivo(cuerpo)
    n = len(xs)

    filas = []
    suma = 0.0
    detalles = []
    for i in range(n):
        numerador = 1.0
        denominador = 1.0
        for j in range(n):
            if j != i:
                numerador *= (x - xs[j])
                denominador *= (xs[i] - xs[j])
        li = numerador / denominador
        suma += ys[i] * li
        filas.append([str(i), f6(xs[i]), f6(ys[i]), f6(li), f6(ys[i] * li)])
        num_factores = " · ".join(f"({f6(x)} − {f6(xs[j])})" for j in range(n) if j != i) or "1"
        den_factores = " · ".join(f"({f6(xs[i])} − {f6(xs[j])})" for j in range(n) if j != i) or "1"
        detalles.append(
            {"titulo": f"Base de Lagrange L_{i}({f6(x)})",
             "detalle": f"L_{i} = [{num_factores}] / [{den_factores}] = "
                        f"{f6(numerador)} / {f6(denominador)} = {f6(li)}. "
                        f"Término y_{i}·L_{i} = {f6(ys[i])}·{f6(li)} = {f6(ys[i]*li)}."}
        )

    return {
        "resultados": [
            ["x a interpolar", f6(x)],
            ["P(x) interpolado", repr(suma)],
            ["grado máximo del polinomio", str(n - 1)],
        ],
        "tablas": [{
            "titulo": "Polinomios base y términos",
            "columnas": ["i", "x_i", "y_i", "L_i(x)", "y_i · L_i(x)"],
            "filas": filas,
        }],
        "pasos": [
            {"titulo": "Fórmula general de Lagrange", "detalle": "P(x) = Σ y_i·L_i(x);  L_i(x) = Π_(j≠i) (x−x_j)/(x_i−x_j)."},
            *detalles,
            {"titulo": "Suma de términos evaluados",
             "detalle": "P(x) = " + " + ".join(filas[i][4] for i in range(n)) + f" = {f6(suma)}"},
            {"titulo": "Polinomio resultante", "detalle": _polinomio_resultante(xs,ys)},
        ],
        "aviso": _fuera_de_rango(xs, x),
        "info": "P(x) = Σ y_i · L_i(x); no requiere espaciado uniforme.",
    }


def diferencias_divididas(cuerpo):
    xs, ys = _puntos(cuerpo)
    x = _objetivo(cuerpo)
    n = len(xs)

    columnas = [ys[:]]
    desarrollo = []
    for k in range(1,n):
        previa = columnas[-1]
        columna = [(previa[i+1]-previa[i])/(xs[i+k]-xs[i]) for i in range(len(previa)-1)]
        columnas.append(columna)
        desarrollo.extend({"titulo":f"Diferencia dividida de orden {k}, fila {i}","detalle":f"({previa[i+1]:.12g} − ({previa[i]:.12g})) / ({xs[i+k]:.12g} − ({xs[i]:.12g})) = {v:.12g}"} for i,v in enumerate(columna))

    coeficientes = [columnas[k][0] for k in range(n)]

    suma = 0.0
    producto = 1.0
    filas_terminos = []
    for k in range(n):
        if k > 0:
            producto *= (x - xs[k - 1])
        termino = coeficientes[k] * producto
        suma += termino
        filas_terminos.append([str(k), f6(coeficientes[k]), f6(producto), f6(termino), f6(suma)])

    cabecera = ["x", "f[x_i]"] + [f"orden {k}" for k in range(1, n)]
    filas_dif = []
    for i in range(n):
        fila = [f6(xs[i])]
        for k in range(n):
            fila.append(f6(columnas[k][i]) if i < len(columnas[k]) else None)
        filas_dif.append(fila)

    return {
        "resultados": [
            ["x a interpolar", f6(x)],
            ["P(x) interpolado", repr(suma)],
            ["grado máximo del polinomio", str(n - 1)],
        ],
        "tablas": [
            {"titulo": "Tabla de diferencias divididas", "columnas": cabecera, "filas": filas_dif},
            {"titulo": "Evaluación del polinomio de Newton", "columnas": ["k", "coeficiente", "(x−x0)…(x−x_(k−1))", "término", "suma parcial"], "filas": filas_terminos},
        ],
        "pasos": [
            {"titulo": "Paso 1. Diferencias divididas", "detalle": "f[x_i,...,x_(i+k)] = (f[x_(i+1),...,x_(i+k)] − f[x_i,...,x_(i+k−1)]) / (x_(i+k)−x_i). Revisa la tabla triangular."},
            *desarrollo,
            {"titulo": "Paso 2. Coeficientes", "detalle": "Coeficientes por orden: " + ", ".join(f"c{k}={f6(v)}" for k, v in enumerate(coeficientes))},
            {"titulo": "Paso 3. Términos y sumas parciales", "detalle": "P(x) = c0 + c1(x−x0) + c2(x−x0)(x−x1) + ...; la segunda tabla muestra cada multiplicación."},
            *[{"titulo":f"Término {fila[0]}","detalle":f"({fila[1]}) × ({fila[2]}) = {fila[3]}\nSuma parcial = {fila[4]}"} for fila in filas_terminos],
            {"titulo": "Paso 4. Polinomio resultante", "detalle": _polinomio_resultante(xs,ys)},
        ],
        "aviso": _fuera_de_rango(xs, x),
        "info": "Los coeficientes son la primera fila de la tabla: f[x0], f[x0,x1], f[x0,x1,x2], …",
    }
