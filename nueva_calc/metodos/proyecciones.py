import math

from . import lineales
from .nucleo import f6, leer_filas


def _opcional(cuerpo, clave):
    valor = cuerpo.get(clave)
    if valor is None or str(valor).strip() == "":
        return None
    try:
        x = float(valor)
        if not math.isfinite(x):
            raise ValueError
        return x
    except ValueError:
        raise ValueError("El valor a proyectar debe ser numérico")


def _recta(us, vs):
    n = len(us)
    su = math.fsum(us)
    sv = math.fsum(vs)
    suv = math.fsum(u * v for u, v in zip(us, vs))
    suu = math.fsum(u * u for u in us)
    mu, du = _centrar(us)
    mv, dv = _centrar(vs)
    cov = math.fsum(x*y for x,y in zip(du, dv))
    var = math.fsum(x*x for x in du)
    if var == 0:
        raise ValueError("Los valores de x no pueden ser todos iguales")
    pendiente = cov / var
    intercepto = mv - pendiente * mu
    # du[0] = u₀ − media(u). Conserva el desplazamiento aunque la media se redondee.
    modelo = dict(centro=us[0], desplazamiento=du[0], escala=1, A=mv, B=pendiente)
    return intercepto, pendiente, (n, su, sv, suv, suu), modelo, (cov, var)


def _sustituir_recta(modelo, t):
    u = f"ln({t})" if modelo["tipo"] == "potencial" else str(t)
    delta = f"({u} − ({modelo['centro']}) + ({modelo['desplazamiento']:.12g}))"
    recta = f"{modelo['A']:.12g} + ({modelo['B']:.12g}) × {delta}"
    return recta if modelo["tipo"] == "lineal" else f"exp({recta})"


def _determinacion(reales, ajustados):
    _, dy = _centrar(reales)
    sst = math.fsum(d*d for d in dy)
    sse = math.fsum((y - yh) ** 2 for y, yh in zip(reales, ajustados))
    return 1 - sse / sst if sst > 0 else None, sse


def evaluar_modelo(modelo, x):
    """Misma evaluación para la tabla, la proyección y la gráfica."""
    if modelo["tipo"] == "potencial":
        if x <= 0:
            raise ValueError("El modelo potencial requiere x positiva")
        x = math.log(x)
    z = (x - modelo["centro"] + modelo.get("desplazamiento", 0)) / modelo["escala"]
    valor = modelo["A"] + z * (modelo["B"] + z * modelo.get("C", 0))
    if modelo["tipo"] in ("exponencial", "potencial"):
        valor = math.exp(valor)
        if not valor:
            raise ValueError("El valor positivo del modelo es demasiado pequeño para representarlo")
    return valor


def _coeficiente_exp(A):
    # Con años de calendario el intercepto puede quedar fuera del rango de float.
    return f"exp({A:.15g})" if A < -700 or A > 700 else f6(math.exp(A))


def _armar(titulo_ecuacion, parametros, filas_tabla, columnas_tabla, r2, sse, proyeccion, pasos, info, *, modelo):
    resultados = [["ecuación", titulo_ecuacion]]
    resultados += parametros
    resultados.append(["coeficiente de determinación R²", (f6(r2) if r2 is not None else "indefinido")])
    resultados.append(["suma de errores al cuadrado", f6(sse)])
    if proyeccion is not None:
        resultados.append([proyeccion[0], f6(proyeccion[1])])
    return {
        "resultados": resultados,
        "tablas": [{"titulo": "Tabla de cálculo", "columnas": columnas_tabla, "filas": filas_tabla}],
        "pasos": pasos,
        "aviso": None,
        "modelo_ajuste": modelo,
        "info": info,
    }


def lineal(cuerpo):
    filas = leer_filas(cuerpo, 2, 2)
    xs = [p[0] for p in filas]
    ys = [p[1] for p in filas]
    xp = _opcional(cuerpo, "x_proyectar")

    a, b, (n, sx, sy, sxy, sxx), modelo, (cov, var) = _recta(xs, ys)
    modelo["tipo"] = "lineal"
    ajustados = [evaluar_modelo(modelo,x) for x in xs]
    r2, sse = _determinacion(ys, ajustados)
    r = _pearson(xs, ys)
    tabla = [
        [str(i + 1), f6(x), f6(y), f6(x * y), f6(x * x), f6(yh), f6(y - yh)]
        for i, (x, y, yh) in enumerate(zip(xs, ys, ajustados))
    ]
    tabla.append(["Σ", f6(sx), f6(sy), f6(sxy), f6(sxx), None, None])

    proyeccion = (f"proyección en x = {xp:.15g}", evaluar_modelo(modelo,xp)) if xp is not None else None
    pasos = [
        {"titulo": "Sumas", "detalle": f"n = {n},  Σx = {f6(sx)},  Σy = {f6(sy)},  Σxy = {f6(sxy)},  Σx² = {f6(sxx)}"},
        {"titulo": "Pendiente (sustitución numérica)", "detalle": f"b = Σ[(x−x̄)(y−ȳ)] / Σ(x−x̄)² ≈ {f6(cov)} / {f6(var)} ≈ {f6(b)}"},
        {"titulo": "Intercepto (sustitución numérica)", "detalle": f"a = ȳ − b·x̄ = ({f6(sy)}/{n}) − ({f6(b)})·({f6(sx)}/{n}) = {f6(a)}"},
        {"titulo": "Paso 4. Correlación de Pearson", "detalle": f"r = Σ[(x−x̄)(y−ȳ)] / √{{Σ(x−x̄)²·Σ(y−ȳ)²}} = {f6(r) if r is not None else 'no definida (Y constante)'}"},
        {"titulo": "Paso 5. Evaluación del ajuste", "detalle": f"Se calcula ŷ_i = a + b·x_i, cada residuo e_i = y_i − ŷ_i y la suma de errores al cuadrado SSE = {f6(sse)}. R² = {(f6(r2) if r2 is not None else "indefinido")}."},
    ]
    _desarrollar(pasos, xs, ys, ajustados, lambda t: _sustituir_recta(modelo, t), xp, proyeccion)
    return _armar(
        f"y ≈ {a:.12g} + ({b:.12g})·x",
        [["a (intercepto)", repr(a)], ["b (pendiente)", repr(b)], ["coeficiente de correlación r", f6(r) if r is not None else "no definido"]],
        tabla, ["i", "x", "y", "x·y", "x²", "ŷ", "y − ŷ"], r2, sse, proyeccion, pasos,
        "Modelo y = a + b·x ajustado por mínimos cuadrados.", modelo=modelo,
    )


def exponencial(cuerpo):
    filas = leer_filas(cuerpo, 2, 2)
    xs = [p[0] for p in filas]
    ys = [p[1] for p in filas]
    if any(y <= 0 for y in ys):
        raise ValueError("El modelo exponencial requiere que todos los valores de y sean positivos")
    xp = _opcional(cuerpo, "x_proyectar")

    lys = [math.log(y) for y in ys]
    A, B, (n, sx, sly, sxly, sxx), modelo, _ = _recta(xs, lys)
    a = _coeficiente_exp(A)
    b = B
    modelo["tipo"] = "exponencial"
    ajustados = [evaluar_modelo(modelo,x) for x in xs]
    r2, sse = _determinacion(ys, ajustados)

    tabla = [
        [str(i + 1), f6(x), f6(y), f6(ly), f6(x * ly), f6(x * x), f6(yh)]
        for i, (x, y, ly, yh) in enumerate(zip(xs, ys, lys, ajustados))
    ]
    tabla.append(["Σ", f6(sx), f6(sum(ys)), f6(sly), f6(sxly), f6(sxx), None])

    proyeccion = (f"proyección en x = {xp:.15g}", evaluar_modelo(modelo,xp)) if xp is not None else None
    pasos = [
        {"titulo": "Linealización", "detalle": "y = a·e^(b·x)  →  ln y = ln a + b·x"},
        {"titulo": "Regresión de ln y contra x", "detalle": f"ln a = {f6(A)},  b = {f6(B)}"},
        {"titulo": "Parámetros originales", "detalle": f"a = e^(ln a) = {a},  b = {f6(b)}"},
    ]
    _desarrollar(pasos, xs, ys, ajustados, lambda t: _sustituir_recta(modelo, t), xp, proyeccion, logy=True)
    return _armar(
        f"y = {a}·e^({b:.12g}·x)",
        [["a", a], ["b", repr(b)]],
        tabla, ["i", "x", "y", "ln y", "x·ln y", "x²", "ŷ"], r2, sse, proyeccion, pasos,
        "El R² se calcula sobre los valores originales de y.", modelo=modelo,
    )


def potencial(cuerpo):
    filas = leer_filas(cuerpo, 2, 2)
    xs = [p[0] for p in filas]
    ys = [p[1] for p in filas]
    if any(x <= 0 for x in xs) or any(y <= 0 for y in ys):
        raise ValueError("El modelo potencial requiere que x y y sean positivos")
    xp = _opcional(cuerpo, "x_proyectar")
    if xp is not None and xp <= 0:
        raise ValueError("El valor a proyectar debe ser positivo")

    lxs = [math.log(x) for x in xs]
    lys = [math.log(y) for y in ys]
    A, B, (n, slx, sly, slxly, slxlx), modelo, _ = _recta(lxs, lys)
    a = _coeficiente_exp(A)
    b = B
    modelo["tipo"] = "potencial"
    ajustados = [evaluar_modelo(modelo,x) for x in xs]
    r2, sse = _determinacion(ys, ajustados)

    tabla = [
        [str(i + 1), f6(x), f6(y), f6(lx), f6(ly), f6(lx * ly), f6(lx * lx), f6(yh)]
        for i, (x, y, lx, ly, yh) in enumerate(zip(xs, ys, lxs, lys, ajustados))
    ]
    tabla.append(["Σ", f6(sum(xs)), f6(sum(ys)), f6(slx), f6(sly), f6(slxly), f6(slxlx), None])

    proyeccion = (f"proyección en x = {xp:.15g}", evaluar_modelo(modelo,xp)) if xp is not None else None
    pasos = [
        {"titulo": "Linealización", "detalle": "y = a·x^b  →  ln y = ln a + b·ln x"},
        {"titulo": "Regresión de ln y contra ln x", "detalle": f"ln a = {f6(A)},  b = {f6(B)}"},
        {"titulo": "Parámetros originales", "detalle": f"a = e^(ln a) = {a},  b = {f6(b)}"},
    ]
    _desarrollar(pasos, xs, ys, ajustados, lambda t: _sustituir_recta(modelo, t), xp, proyeccion, logx=True, logy=True)
    return _armar(
        f"y = {a}·x^{b:.12g}",
        [["a", a], ["b", repr(b)]],
        tabla, ["i", "x", "y", "ln x", "ln y", "ln x·ln y", "(ln x)²", "ŷ"], r2, sse, proyeccion, pasos,
        "El R² se calcula sobre los valores originales de y.", modelo=modelo,
    )


def cuadratica(cuerpo):
    filas = leer_filas(cuerpo, 2, 3)
    xs = [p[0] for p in filas]
    ys = [p[1] for p in filas]
    xp = _opcional(cuerpo, "x_proyectar")
    n = len(xs)

    s1 = sum(xs)
    s2 = sum(x ** 2 for x in xs)
    s3 = sum(x ** 3 for x in xs)
    s4 = sum(x ** 4 for x in xs)
    sy = sum(ys)
    sxy = sum(x * y for x, y in zip(xs, ys))
    sx2y = sum(x * x * y for x, y in zip(xs, ys))

    # Ajuste por mínimos cuadrados con X centradas y escaladas.
    import numpy as np
    centro = math.fsum(xs) / n
    escala = max(abs(x - centro) for x in xs)
    if escala == 0:
        raise ValueError("Se necesitan al menos 3 valores distintos de x")
    z = np.array([(x - centro) / escala for x in xs], dtype=float)
    matriz_ajuste = np.column_stack((np.ones(n), z, z * z))
    coef, _, rango, _ = np.linalg.lstsq(matriz_ajuste, np.asarray(ys, dtype=float), rcond=None)
    if rango < 3:
        raise ValueError("No se puede ajustar una parábola: se necesitan al menos 3 valores distintos de x")
    A, B, C = map(float, coef)
    c = C / (escala ** 2)
    b = B / escala - 2 * c * centro
    a = A - (B / escala) * centro + c * centro ** 2

    modelo = dict(tipo="cuadratica", centro=centro, escala=escala, A=A, B=B, C=C)
    ajustados = [evaluar_modelo(modelo,x) for x in xs]
    r2, sse = _determinacion(ys, ajustados)

    tabla = [
        [str(i + 1), f6(x), f6(y), f6(x ** 2), f6(x ** 3), f6(x ** 4), f6(x * y), f6(x * x * y), f6(yh)]
        for i, (x, y, yh) in enumerate(zip(xs, ys, ajustados))
    ]
    tabla.append(["Σ", f6(s1), f6(sy), f6(s2), f6(s3), f6(s4), f6(sxy), f6(sx2y), None])

    proyeccion = (f"proyección en x = {xp:.15g}", evaluar_modelo(modelo,xp)) if xp is not None else None
    pasos = [
        {"titulo": "Ecuaciones normales", "detalle": (
            f"{n}·a + {f6(s1)}·b + {f6(s2)}·c = {f6(sy)}\n"
            f"{f6(s1)}·a + {f6(s2)}·b + {f6(s3)}·c = {f6(sxy)}\n"
            f"{f6(s2)}·a + {f6(s3)}·b + {f6(s4)}·c = {f6(sx2y)}"
        )},
        {"titulo": "Solución por mínimos cuadrados estables", "detalle": f"En la variable z se obtiene ŷ = A + B·z + C·z² con A ≈ {f6(A)}, B ≈ {f6(B)}, C ≈ {f6(C)}."},
    ]
    pasos.insert(0, {"titulo":"Potencias y productos de las observaciones",
        "detalle":"\n".join(f"x = {x}, y = {y}: x² = {x*x:.10g}, x³ = {x*x:.10g} × {x} = {x**3:.10g}, x⁴ = {x**3:.10g} × {x} = {x**4:.10g}, xy = {x*y:.10g}, x²y = {x*x:.10g} × {y} = {x*x*y:.10g}" for x,y in filas)})
    normales = matriz_ajuste.T @ matriz_ajuste
    rhs = matriz_ajuste.T @ np.asarray(ys)
    pasos.insert(2, {"titulo":"Cambio de variable", "detalle":f"z = (x − {centro}) / {escala}. Se resuelve [1,z,z²] por mínimos cuadrados. Eliminación equivalente en las ecuaciones normales:"})
    try:
        solucion = lineales.gauss_pivoteo(normales.tolist(),rhs.tolist())
        pasos[3:3] = solucion["pasos"]
    except ValueError:
        pasos.append({"titulo":"Condicionamiento","detalle":"Las ecuaciones normales son inestables. Se conserva la solución de mínimos cuadrados."})
    pasos.append({"titulo":"Regreso a x","detalle":f"c = {C:.10g}/{escala}² = {c:.10g}\nb = {B:.10g}/{escala} − 2 × {c:.10g} × {centro} ≈ {b:.10g}\na = {A:.10g} − ({B:.10g}/{escala}) × {centro} + {c:.10g} × {centro}² ≈ {a:.10g}"})
    _desarrollar(pasos, xs, ys, ajustados, lambda t: f"{A:.12g} + ({B:.12g}) × ({(t-centro)/escala:.12g}) + ({C:.12g}) × ({(t-centro)/escala:.12g})²", xp, proyeccion, cuadratica=True)
    return _armar(
        f"y ≈ {A:.12g} + ({B:.12g})·z + ({C:.12g})·z², z = (x − ({centro:.15g})) / {escala:.15g}",
        [["a", repr(a)], ["b", repr(b)], ["c", repr(c)]],
        tabla, ["i", "x", "y", "x²", "x³", "x⁴", "x·y", "x²·y", "ŷ"], r2, sse, proyeccion, pasos,
        "Los coeficientes a, b y c corresponden a y = a + b·x + c·x². La proyección usa la ecuación equivalente en z para conservar la precisión.", modelo=modelo,
    )



def _pronosticar_serie(ys, metodo, parametro):
    """Pronósticos de un paso adelante, usando exclusivamente información pasada."""
    n = len(ys)
    pronosticos = [None] * n
    if metodo == "promedio-movil":
        k = int(parametro)
        if k < 2 or k >= n or k != parametro:
            raise ValueError("El periodo k debe ser un entero entre 2 y n-1")
        for t in range(k, n):
            pronosticos[t] = math.fsum(ys[t-k:t]) / k
        siguiente = math.fsum(ys[n-k:]) / k
        descripcion = f"Promedio móvil de {k} periodos"
        formula = f"F(t+1) = (Y_t + … + Y_(t−{k-1})) / {k}"
    elif metodo == "suavizamiento":
        alfa = float(parametro)
        if not math.isfinite(alfa) or not 0 < alfa <= 1:
            raise ValueError("El factor α debe ser mayor que 0 y menor o igual que 1")
        # La corrección incremental conserva exactamente una serie constante.
        def actualizar(anterior, real):
            return real if alfa == 1 else anterior + alfa * (real - anterior)

        pronosticos[1] = ys[0]
        for t in range(2, n):
            pronosticos[t] = actualizar(pronosticos[t-1], ys[t-1])
        siguiente = actualizar(pronosticos[n-1], ys[n-1])
        descripcion = f"Suavizamiento exponencial (α = {alfa:g})"
        formula = "F(2) = Y_1 (inicio);  F(t+1) = α·Y_t + (1 − α)·F(t)"
    else:
        raise ValueError("Método de serie de tiempo no reconocido")
    return pronosticos, siguiente, descripcion, formula


def _centrar(valores):
    # Restar una referencia antes de promediar conserva variaciones pequeñas.
    origen = valores[0]
    diferencias = [v - origen for v in valores]
    media = math.fsum(diferencias) / len(valores)
    return origen + media, [d - media for d in diferencias]


def _pearson(reales, pronosticos):
    """Correlación con signo. La escala de los datos no define si r existe."""
    if len(reales) < 2:
        return None
    _, dy = _centrar(reales)
    _, df = _centrar(pronosticos)
    ny, nf = math.hypot(*dy), math.hypot(*df)
    if not ny or not nf:
        return None
    r = math.fsum((a / ny) * (b / nf) for a, b in zip(dy, df))
    if not math.isfinite(r):
        raise ValueError("Datos fuera del rango numérico para calcular r")
    return max(-1.0, min(1.0, r))


def _metricas(ys, pronosticos, desde=0):
    pares = [(ys[t], pronosticos[t]) for t in range(desde,len(ys)) if pronosticos[t] is not None]
    if not pares:
        raise ValueError("No hay pronósticos para comparar")
    errores = [y-p for y,p in pares]
    validos_mape = [(y,p) for y,p in pares if y != 0]
    mad = sum(abs(e) for e in errores)/len(errores)
    mse = sum(e*e for e in errores)/len(errores)
    mape = sum(abs((y-p)/y)*100 for y,p in validos_mape)/len(validos_mape) if validos_mape else None
    return {"MAD":mad, "MSE":mse, "MAPE":mape,
            "r":_pearson([y for y,_ in pares],[p for _,p in pares]),
            "periodos":len(pares)}


def _candidatos(metodo, inicio):
    if metodo == "promedio-movil":
        return range(2, inicio + 1)
    if metodo == "suavizamiento":
        return [i / 20 for i in range(1, 21)]
    raise ValueError("Método de serie de tiempo no reconocido")


def _optimizar_serie(ys, metodo, metrica):
    """Comparación justa con misma ventana temporal para todos los candidatos.

    No usa observaciones futuras para pronosticar cada periodo de evaluación.
    El parámetro se selecciona con datos históricos; no se estima error futuro.
    """
    n = len(ys)
    if n < 5:
        raise ValueError("Para optimizar se necesitan al menos 5 periodos")
    if metrica not in ("MAD","MSE","MAPE"):
        raise ValueError("La métrica de selección debe ser MAD, MSE o MAPE")
    # Últimos ~40% de los periodos, al menos 2; misma ventana para cada candidato.
    longitud = max(2, math.ceil(n*.4))
    inicio = n-longitud
    candidatos = _candidatos(metodo, inicio)
    if not candidatos:
        raise ValueError("No hay suficientes periodos para comparar parámetros")
    comparaciones=[]
    for p in candidatos:
        pronosticos,_,_,_ = _pronosticar_serie(ys,metodo,p)
        valores = _metricas(ys,pronosticos,inicio)
        comparaciones.append((p,valores))
    elegibles = [(p,v) for p,v in comparaciones if v[metrica] is not None]
    if not elegibles:
        raise ValueError("No se puede optimizar MAPE: todos los valores reales de evaluación son cero")
    mejor=min(elegibles,key=lambda pv:(pv[1][metrica],pv[0]))
    return mejor, comparaciones, inicio


_METODOS_SERIE = {
    "promedio-movil": ("Promedio móvil", "k"),
    "suavizamiento": ("Suavizamiento exponencial", "α"),
}


def _numero_serie(v):
    if v is None:
        return "Indefinido"
    if not math.isfinite(v):
        raise ValueError("El cálculo supera la precisión disponible. Revisa la escala de los datos.")
    return format(v, ".10g")


def _desarrollo_r(ys, inicio, opcion):
    """Desglose de la correlación del candidato mostrado en la cabecera."""
    reales = ys[inicio:]
    previstos, _, nombre, formula = _pronosticar_serie(ys, opcion["metodo"], opcion["parametro"])
    pronos = previstos[inicio:]
    my, dy = _centrar(reales)
    mf, df = _centrar(pronos)
    fmt = _numero_serie
    filas = []
    for t, (y, f, a, b) in enumerate(zip(reales, pronos, dy, df), inicio + 1):
        filas.append([str(t), *map(fmt, (y, f, a, b, a*b, a*a, b*b))])
    cruzada = math.fsum(a*b for a, b in zip(dy, df))
    sy = math.fsum(a*a for a in dy)
    sf = math.fsum(b*b for b in df)
    filas.append(["Σ", fmt(math.fsum(reales)), fmt(math.fsum(pronos)), "0", "0",
                  fmt(cruzada), fmt(sy), fmt(sf)])
    tabla = {"titulo":f"Cálculo de r · {nombre}",
             "columnas":["t","Real Y","Pronóstico F","dY","dF","dY × dF","dY²","dF²"],"filas":filas}
    m = len(reales)
    r = fmt(opcion["r"])
    denominador = math.sqrt(sy) * math.sqrt(sf)
    if denominador:
        sustitucion = (f"r = {fmt(cruzada)} / √({fmt(sy)} × {fmt(sf)})\n"
                       f"r ≈ {fmt(cruzada)} / {fmt(denominador)} ≈ {r}")
    else:
        sustitucion = f"Los productos son demasiado pequeños. Al normalizar cada vector antes de multiplicar, r ≈ {r}."
    p = opcion["parametro"]
    operaciones = []
    for i in range(inicio, len(ys) + 1):
        if opcion["metodo"] == "promedio-movil":
            base = ys[i-p:i]
            suma = (" + ".join(map(fmt, base)) if p <= 12
                    else f"suma de Y desde t = {i-p+1} hasta t = {i}")
            calculo = f"({suma}) / {p} = {fmt(math.fsum(base))} / {p}"
        else:
            calculo = f"{p:g} × {fmt(ys[i-1])} + (1 − {p:g}) × {fmt(previstos[i-1])}"
        valor = previstos[i] if i < len(ys) else opcion["siguiente"]
        operaciones.append(f"F({i+1}) = {calculo} ≈ {fmt(valor)}")
    pasos = [
        {"titulo":f"Pronósticos de {nombre}", "detalle":formula +
         "\nCada F usa solo los valores anteriores a t. El último cálculo es la proyección.\n" + "\n".join(operaciones)},
        {"titulo":"Medias de los periodos comparados", "detalle":
         f"Media de Y = {fmt(math.fsum(reales))} / {m} ≈ {fmt(my)}\n"
         f"Media de F = {fmt(math.fsum(pronos))} / {m} ≈ {fmt(mf)}\n"
         f"dY = Y − ({fmt(my)}), dF = F − ({fmt(mf)})"},
        {"titulo":"Productos y cuadrados de las desviaciones",
         "latex":r"r=\frac{\sum_t (Y_t-\bar Y)(F_t-\bar F)}{\sqrt{\sum_t(Y_t-\bar Y)^2}\sqrt{\sum_t(F_t-\bar F)^2}}",
         "detalle":"r = Σ(dY × dF) / √(ΣdY² × ΣdF²)\n" + sustitucion},
    ]
    return tabla, pasos


def _comparar_correlaciones(ys):
    """Diagnóstico descriptivo que no cambia el criterio de selección por error."""
    n = len(ys)
    if n < 5:
        raise ValueError("Para comparar r se necesitan al menos 5 periodos, dos de inicio y tres de evaluación.")
    m = max(3, math.ceil(n * 0.4))
    inicio = n - m
    opciones = []
    for metodo, (nombre, simbolo) in _METODOS_SERIE.items():
        for p in _candidatos(metodo, inicio):
            pronos, siguiente, _, _ = _pronosticar_serie(ys, metodo, p)
            opciones.append({"metodo":metodo, "parametro":p, "nombre":nombre,
                             "etiqueta":f"{simbolo} = {p:g}", "siguiente":siguiente,
                             **_metricas(ys, pronos, inicio)})

    # El signo importa: una correlación inversa no sigue la dirección de la serie.
    opciones.sort(key=lambda o: -o["r"] if o["r"] is not None else math.inf)
    max_r = opciones[0]["r"]
    mejores = [o for o in opciones if o["r"] is not None and
               math.isclose(o["r"], max_r, abs_tol=1e-12, rel_tol=0)]
    menor_error = min(opciones, key=lambda o: o["MAD"])
    fmt = _numero_serie
    resumen = {"inicio":inicio+1, "fin":n, "cantidad":len(opciones),
               "mejor":mejores[0] if mejores else None, "empates":len(mejores),
               "menor_mad":menor_error}
    resultados = [["Mayor r de Pearson", fmt(max_r) if max_r is not None else "Indefinida"]]
    resumen["por_metodo"] = []
    for metodo, (nombre, _) in _METODOS_SERIE.items():
        lider = next((o for o in opciones if o["metodo"] == metodo and o["r"] is not None), None)
        if lider:
            resumen["por_metodo"].append(lider)
        resultados.append(["Mayor r · " + nombre,
                           f"{fmt(lider['r'])} ({lider['etiqueta']})" if lider else "Indefinida"])
    resumen["curvas"] = []
    for opcion in [*mejores[:1], menor_error]:
        if any(c["etiqueta"] == opcion["etiqueta"] for c in resumen["curvas"]):
            continue
        valores = _pronosticar_serie(ys, opcion["metodo"], opcion["parametro"])[0]
        resumen["curvas"].append({"etiqueta":opcion["etiqueta"], "valores":valores[inicio:]})
    pasos = [{"titulo":"Ventana común de evaluación", "detalle":
              f"Comparamos {len(opciones)} alternativas en los periodos {inicio+1} a {n} ({m} pares).\n"
              f"Se prueban los enteros k de 2 a {inicio} y los factores α de 0.05 a 1 en pasos de 0.05.\n"
              f"El pronóstico del periodo {n+1} queda fuera de r porque aún no hay un dato real."}]
    filas = []
    for o in opciones:
        marca = "Mayor r" if o in mejores else ""
        if o["MAD"] == menor_error["MAD"]:
            marca = (marca + " · " if marca else "") + "Menor MAD"
        filas.append([o["etiqueta"], *[fmt(o[k]) for k in ("r","MAD","MSE","MAPE","siguiente")], marca])
    tablas = [{"titulo":f"Comparación de parámetros · periodos {inicio+1} a {n}",
               "columnas":["k / α","r","MAD","MSE","MAPE (%)",f"F({n+1})","Distinción"],"filas":filas}]
    avisos = []
    if mejores:
        mejor = mejores[0]
        resultados += [["Método con mayor r", mejor["nombre"]], ["Parámetro", mejor["etiqueta"]],
                       ["MAD de esa opción", fmt(mejor["MAD"])],
                       [f"Pronóstico con mayor r para t = {n+1}", fmt(mejor["siguiente"])]]
        if len(mejores) > 1:
            avisos.append(f"{len(mejores)} opciones empatan en r dentro de 1e-12. Se desarrolla la primera de la tabla.")
        if max_r <= 0:
            avisos.append("Ninguna correlación es positiva. La mayor r tampoco indica que las dos series suban juntas.")
        tabla, desarrollo = _desarrollo_r(ys, inicio, mejor)
        tablas.append(tabla)
        pasos.extend(desarrollo)
        pasos.append({"titulo":"Correlación y error absoluto medio",
                      "detalle":f"La mayor r con signo corresponde a {mejor['etiqueta']} (r ≈ {fmt(max_r)}). "
                      f"Su MAD es {fmt(mejor['MAD'])}. El menor MAD es {fmt(menor_error['MAD'])} "
                      f"con {menor_error['etiqueta']}.\nUna r próxima a +1 indica que las variaciones siguen una relación lineal directa. "
                      "Incluso con r = 1 puede haber una diferencia constante entre el pronóstico y el dato real."})
    else:
        avisos.append("No hay una mejor r. Los valores reales o los pronósticos son constantes en la ventana comparada.")
        pasos.append({"titulo":"Correlación indefinida", "detalle":"Al menos una suma de cuadrados es cero en cada opción. No se puede dividir por cero."})
    resultados += [["Menor MAD",fmt(menor_error["MAD"])], ["Parámetro de menor MAD",menor_error["etiqueta"]],
                   ["Periodos comparados",f"{inicio+1} a {n}"]]
    if 0 in ys[inicio:]:
        avisos.append("MAPE omite los periodos con valor real cero. Para r, MAD y MSE se conservan todos los pares.")
    if m < 5:
        avisos.append(f"Solo se comparan {m} pares. La correlación puede cambiar mucho con pocos datos.")
    info = ("k corresponde al promedio móvil y α al suavizamiento exponencial. "
            "La comparación es histórica. La selección automática del pronóstico sigue basándose en el error.")
    return {"resultados":resultados,"pasos":pasos,"tablas":tablas,"comparacion_r":resumen,
            "aviso":" ".join(avisos) or None, "info":info}


def series_tiempo(cuerpo):
    filas = leer_filas(cuerpo, 1, 3)
    if len(filas) != len(cuerpo["puntos"]):
        raise ValueError("Hay periodos vacíos. Completa la serie en orden o elimina las filas sobrantes.")
    ys = [p[0] for p in filas]
    n = len(ys)
    if not all(math.isfinite(y) for y in ys):
        raise ValueError("Los valores deben ser finitos")
    if cuerpo.get("comparar_r") is True:
        return _comparar_correlaciones(ys)
    metodo = cuerpo.get("metodo","promedio-movil")
    auto = str(cuerpo.get("optimizar","false")).lower() in ("true","on","1")
    criterio = cuerpo.get("criterio","MAD")
    if auto:
        (parametro, seleccion), comparaciones, inicio = _optimizar_serie(ys, metodo, criterio)
    else:
        try: parametro = float(cuerpo["parametro"])
        except (KeyError,TypeError,ValueError): raise ValueError("Introduce un parámetro numérico")
        comparaciones = []
        inicio = None
        seleccion = None
    pronos, siguiente, nombre, formula = _pronosticar_serie(ys,metodo,parametro)
    indicadores = _metricas(ys,pronos)
    tabla = []
    detalle = []
    for t in range(n):
        pronostico = pronos[t]
        if pronostico is None:
            tabla.append([str(t+1),f6(ys[t]),None,None,None,None,None])
            continue
        err = ys[t]-pronostico
        porc = abs(err)/abs(ys[t])*100 if ys[t]!=0 else None
        tabla.append([str(t+1),f6(ys[t]),f6(pronostico),f6(err),f6(abs(err)),f6(err*err),f6(porc)])
        if metodo == "promedio-movil":
            k = int(parametro)
            base = " + ".join(f6(v) for v in ys[t-k:t])
            expresion = f"({base}) / {k}"
        else:
            if t==1: expresion=f"F₂=Y₁={f6(ys[0])}"
            else: expresion=f"{f6(parametro)}·{f6(ys[t-1])} + (1−{f6(parametro)})·{f6(pronos[t-1])}"
        detalle.append([str(t+1),expresion,f6(pronostico)])
    tabla.append([str(n+1),"—",f6(siguiente),None,None,None,None])
    resultados = [[f"Pronóstico para el periodo {n+1}",f6(siguiente)],
                  ["Parámetro utilizado ("+("k" if metodo=="promedio-movil" else "α")+")",f6(parametro)],
                  ["MAD",f6(indicadores["MAD"])],["MSE",f6(indicadores["MSE"])],
                  ["MAPE (%)",f6(indicadores["MAPE"]) if indicadores["MAPE"] is not None else "no definido"],
                  ["r de Pearson (real/pronóstico)",f6(indicadores["r"]) if indicadores["r"] is not None else "no definido"]]
    tablas = [{"titulo":nombre,"columnas":["Periodo","Real","Pronóstico","Error","|Error|","Error²","Error %"],"filas":tabla},
              {"titulo":"Sustitución numérica de cada pronóstico","columnas":["Periodo","Cálculo","Resultado"],"filas":detalle}]
    pasos = [{"titulo":"Paso 1. Configuración","detalle":f"Método: {nombre}. {formula}"},
             {"titulo":"Paso 2. Sustituciones","detalle":"La segunda tabla muestra los valores numéricos introducidos en cada fórmula, sin usar datos futuros."},
             {"titulo":"Paso 3. Errores","detalle":"Error = Real − Pronóstico. MAD = promedio |Error|; MSE = promedio Error²; MAPE = promedio 100·|Error|/|Real| (sin periodos con Real=0)."},
             {"titulo":"Paso 4. Correlación","detalle":"r de Pearson relaciona valores reales y pronosticados; no equivale a un error de predicción."},
             {"titulo":"Paso 5. Siguiente periodo","detalle":f"Con los últimos datos disponibles: F_{n+1} = {f6(siguiente)}"}]
    ultimo = ("("+" + ".join(map(f6,ys[-int(parametro):]))+f") / {int(parametro)}"
              if metodo=="promedio-movil" else f"{parametro} × {ys[-1]} + (1 − {parametro}) × {f6(pronos[-1])}")
    detalle.append([str(n+1),ultimo,f6(siguiente)])
    pares = [(y,y-p) for y,p in zip(ys,pronos) if p is not None]
    for nombre_m, terminos in [("MAD",[abs(e) for y,e in pares]),("MSE",[e**2 for y,e in pares]),
                               ("MAPE",[100*abs(e/y) for y,e in pares if y])]:
        pasos.append({"titulo":nombre_m,"detalle":
            f"({' + '.join(map(f6,terminos))}) / {len(terminos)} = {f6(sum(terminos))} / {len(terminos)} ≈ {f6(indicadores[nombre_m])}"
            if terminos else "Indefinido. Todos los valores reales evaluados son cero."})
    if auto:
        tablas.append({"titulo":f"Comparación en los mismos periodos ({inicio+1}–{n})",
                      "columnas":["k / α","MAD","MSE","MAPE (%)","r","periodos"],
                      "filas":[[f6(c),f6(m["MAD"]),f6(m["MSE"]),f6(m["MAPE"]) if m["MAPE"] is not None else "—",f6(m["r"]) if m["r"] is not None else "—",str(m["periodos"])] for c,m in comparaciones]})
        resultados.append(["Mejor parámetro por "+criterio,f6(parametro)])
        resultados.append([criterio+" en la ventana comparada",f6(seleccion[criterio])])
        pasos.append({"titulo":"Paso 6. Selección automática","detalle":f"Se probaron {len(comparaciones)} parámetros sobre los mismos periodos {inicio+1}–{n}. Se eligió el menor {criterio}; no garantiza el mejor resultado futuro."})
    inicio_pares = n - indicadores["periodos"] + 1
    nota = f"Los indicadores generales usan todos los pares desde t = {inicio_pares} hasta t = {n}. "
    if indicadores["periodos"] == 2:
        nota += "Con dos pares variables, |r| siempre vale 1 y no permite comparar parámetros. "
    return {"resultados":resultados,"tablas":tablas,"pasos":pasos,
            "aviso":None,"info":nota + "La última fila proyecta el siguiente periodo. La comparación histórica usa una ventana común."}


def _desarrollar(pasos, xs, ys, estimados, modelo, xp, proyeccion, logx=False, logy=False, cuadratica=False):
    us = list(map(math.log,xs)) if logx else xs
    vs = list(map(math.log,ys)) if logy else ys
    n = len(xs)
    if not cuadratica:
        pasos.append({"titulo":"Evaluación centrada", "detalle":
            "Para evaluar con mayor precisión se usa v̂ = v̄ + B·[(u − u₁) + (u₁ − ū)]. "
            + ("Se recupera ŷ = exp(v̂)." if logy else "Aquí u = x, v = y y B es la pendiente b.")})
    for i,(x,y,u,v,p) in enumerate(zip(xs,ys,us,vs,estimados),1):
        datos = (f"u = ln({x}) ≈ {u:.10g}" if logx else f"u = {x}")
        datos += (f", v = ln({y}) ≈ {v:.10g}" if logy else f", v = {y}")
        pasos.append({"titulo":f"Fila {i}","detalle":datos+
            f"\nu·v = {u:.10g} × {v:.10g} ≈ {u*v:.10g}, u² ≈ {u*u:.10g}\n"
            f"ŷ = {modelo(x)} ≈ {p:.10g}\ne = {y} − ({p:.10g}) ≈ {y-p:.10g}, e² ≈ {(y-p)**2:.10g}"})
    if logy:
        A,B,(_,su,sv,suv,suu),_,(cov,var) = _recta(us,vs)
        r = _pearson(us,vs)
        pasos.insert(1, {"titulo":"Ecuaciones normales de la recta transformada",
            "latex":r"B=\frac{n\sum uv-\sum u\sum v}{n\sum u^2-(\sum u)^2},\quad A=\bar v-B\bar u",
            "detalle":f"{n} A + {su:.10g} B = {sv:.10g}\n{su:.10g} A + {suu:.10g} B = {suv:.10g}\n"
            f"B = Σ[(u−ū)(v−v̄)] / Σ(u−ū)² ≈ {f6(cov)} / {f6(var)} ≈ {B:.10g}\n"
            f"A = ({sv:.10g} − {B:.10g} × {su:.10g}) / {n} ≈ {A:.10g}\na = exp({A:.10g}) ≈ {_coeficiente_exp(A)}\n"
            f"r(u,v) ≈ {f6(r) if r is not None else 'indefinido'}"})
    media, dy = _centrar(ys)
    sst = math.fsum(d*d for d in dy)
    r2,sse = _determinacion(ys,estimados)
    pasos.append({"titulo":"Errores en la escala original","detalle":
        f"SSE = Σe² ≈ {sse:.10g}, SST = Σ(y − {media:.10g})² ≈ {sst:.10g}\n"
        f"RMSE = √({sse:.10g}/{n}) ≈ {math.sqrt(sse/n):.10g}\n"+
        (f"R² = 1 − {sse:.10g}/{sst:.10g} ≈ {r2:.10g}" if sst else "R² indefinido por respuesta constante.")})
    if proyeccion:
        pasos.append({"titulo":"Proyección","detalle":f"ŷ({xp}) = {modelo(xp)} ≈ {proyeccion[1]:.12g}"})
