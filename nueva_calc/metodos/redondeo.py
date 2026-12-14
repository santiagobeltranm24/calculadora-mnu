from .nucleo import funcion_real, numerica, entero_a_base, VAR, evaluar, verificar_derivada
from decimal import Decimal, localcontext
import sympy as sp


def convertir_base(numero, base):
    try:
        numero, base = int(str(numero)), int(str(base))
    except ValueError:
        raise ValueError("El número y la base deben ser enteros")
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
    with localcontext() as ctx:
        ctx.prec = 60
        real, aprox = Decimal(str(real)), Decimal(str(aprox))
        if not all(v.is_finite() and abs(v.adjusted()) <= 308 for v in (real, aprox)):
            raise ValueError("Se necesitan dos valores finitos")
        error = abs(real - aprox)
        relativo = error / abs(real) if real else None
        cifras = "Exacto" if error == 0 else "No definidas"
        if relativo:
            cifras = max(0, (Decimal("0.5") / relativo).adjusted())
        ea = float(error)
        er = float(relativo) if relativo is not None else None
        ep = float(relativo * 100) if relativo is not None else None
        if (error and not ea) or (relativo and not er):
            raise ValueError("El error es demasiado pequeño para representarlo")
    return {
        "pasos":[{"titulo":"Error absoluto","detalle":f"Ea = |{real} − ({aprox})| = {ea:.12g}"},
                 {"titulo":"Errores relativo y porcentual","latex":r"E_r=\frac{E_a}{|x|},\quad E_p=100 E_r",
                  "detalle":f"Er = {ea:.12g} / |{real}| = {er:.12g}, Ep = 100 × {er:.12g} ≈ {ep:.12g} %" if real else "La referencia es cero. Er y Ep no están definidos."},
                 {"titulo":"Cifras significativas","detalle":f"Criterio suficiente para n cifras: Er ≤ 0.5 × 10^(−n). Resultado = {cifras}"}],
        "ea": ea,
        "er": er,
        "ep": ep,
        "cifras": cifras,
    }


def error_en_funcion(f_texto, real, aprox):
    expr, f = funcion_real(f_texto)
    verificar_derivada(expr, real)
    derivada = sp.diff(expr, VAR)
    df = numerica(derivada)

    f_real = evaluar(f, real)
    f_aprox = evaluar(f, aprox)
    base = comparar_valores(f_real, f_aprox)

    pendiente = evaluar(df, real)
    ea_lineal = abs(pendiente) * abs(real - aprox)
    base["pasos"].insert(0,{"titulo":"Evaluaciones","detalle":f"f(x) = {expr}\nf({real}) = {f_real}, f({aprox}) = {f_aprox}"})
    base["pasos"].append({"titulo":"Propagación lineal","detalle":f"f′(x) = {derivada}\n|{pendiente}| × |{real} − ({aprox})| ≈ {ea_lineal:.12g}"})

    return {
        "f_real": f_real,
        "f_aprox": f_aprox,
        "derivada_txt": sp.sstr(derivada),
        "pendiente": pendiente,
        "ea_estimado": ea_lineal,
        **base,
    }
