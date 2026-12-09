from .nucleo import parsear, numerica, entero_a_base, VAR
import math
import sympy as sp


def convertir_base(numero, base):
    return {"convertido": entero_a_base(numero, base)}


def comparar_valores(real, aprox):
    ea = abs(real - aprox)
    er = ea / abs(real) if real else None
    ep = er * 100 if er is not None else None
    cifras = "Exacto" if ea == 0 else "No definidas"
    if er:
        cifras = max(0, math.floor(math.log10(5) - math.log10(er) - 1))
    return {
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

    return {
        "f_real": f_real,
        "f_aprox": f_aprox,
        "derivada_txt": sp.sstr(derivada),
        "pendiente": pendiente,
        "ea_estimado": ea_lineal,
        **base,
    }
