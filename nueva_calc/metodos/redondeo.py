from .nucleo import parsear, numerica, entero_a_base, VAR
import math
import sympy as sp


def convertir_base(numero, base):
    convertido = entero_a_base(numero, base)
    pasos = []
    n = abs(numero)
    while True:
        q, resto = divmod(n,base)
        pasos.append({"titulo":"División sucesiva","detalle":f"{n} = {base} × {q} + {resto}. Dígito = {resto:X}"})
        n = q
        if not n:
            break
    pasos.append({"titulo":"Lectura de residuos","detalle":f"De abajo hacia arriba, conservando el signo de {numero}, se obtiene {convertido}."})
    return {"convertido": convertido,"pasos":pasos}


def comparar_valores(real, aprox):
    ea = abs(real - aprox)
    er = ea / abs(real) if real else None
    ep = er * 100 if er is not None else None
    cifras = "Exacto" if ea == 0 else "No definidas"
    if er:
        cifras = max(0, math.floor(math.log10(5) - math.log10(er) - 1))
    return {
        "pasos":[{"titulo":"Error absoluto","detalle":f"Ea = |{real} − ({aprox})| = {ea:.12g}"},
                 {"titulo":"Errores relativo y porcentual","latex":r"E_r=\frac{E_a}{|x|},\quad E_p=100 E_r",
                  "detalle":f"Er = {ea:.12g} / |{real}| = {er:.12g}, Ep = 100 × {er:.12g} ≈ {ep:.12g} %" if real else "La referencia es cero. Er y Ep no están definidos."},
                 {"titulo":"Cifras significativas","detalle":f"Mayor n con Er ≤ 5 × 10^(−n−1). Resultado = {cifras}"}],
        "ea": ea,
        "er": er,
        "ep": ep,
        "cifras": cifras,
    }


def error_en_funcion(f_texto, real, aprox):
    expr = parsear(f_texto)
    derivada = sp.diff(expr, VAR)
    f = numerica(expr)
    df = numerica(derivada)

    f_real = float(f(real))
    f_aprox = float(f(aprox))
    base = comparar_valores(f_real, f_aprox)

    pendiente = float(df(real))
    ea_lineal = abs(pendiente) * abs(real - aprox)
    base["pasos"].insert(0,{"titulo":"Evaluaciones","detalle":f"f(x) = {expr}\\nf({real}) = {f_real}, f({aprox}) = {f_aprox}"})
    base["pasos"].append({"titulo":"Propagación lineal","detalle":f"f′(x) = {derivada}\\n|{pendiente}| × |{real} − ({aprox})| ≈ {ea_lineal:.12g}"})

    return {
        "f_real": f_real,
        "f_aprox": f_aprox,
        "derivada_txt": sp.sstr(derivada),
        "pendiente": pendiente,
        "ea_estimado": ea_lineal,
        **base,
    }
