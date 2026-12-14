from .nucleo import funcion_real, evaluar, resultado, VAR, numerica, verificar_derivada
import sympy as sp


def ejecutar(f, x0, tol=1e-6, iter_max=50):
    expr, fn = funcion_real(f)
    derivada = sp.diff(expr, VAR)
    dfn = numerica(derivada)

    xi = float(x0)
    tabla = []
    puntos = [[xi, evaluar(fn, xi)]]
    convergio = False

    for paso in range(1, int(iter_max) + 1):
        fxi = evaluar(fn, xi)
        if fxi == 0:
            convergio = True
            break
        verificar_derivada(expr, xi)
        dfxi = evaluar(dfn, xi)
        if dfxi == 0:
            raise ValueError(f"La derivada se anula en x = {xi}")
        xn = xi - fxi / dfxi
        error = abs(xn - xi)
        tabla.append({"n": paso, "xi": xi, "fxi": fxi, "dfxi": dfxi, "xn": xn, "error": error})
        fxn = evaluar(fn, xn)
        puntos.append([xn, fxn])
        xi = xn
        if fxn == 0 or (error <= tol and abs(fxn) <= tol):
            convergio = True
            break

    return resultado(convergio, xi, tabla, expr, puntos, info=f"f'(x) = {sp.sstr(derivada)}")
