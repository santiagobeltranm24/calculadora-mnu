from .nucleo import funcion_real, evaluar, resultado, VAR, numerica, verificar_derivada, expresion_local
import sympy as sp


def ejecutar(f, x0, tol=1e-6, iter_max=50):
    expr, fn = funcion_real(f)
    derivada = sp.diff(expr, VAR)
    segunda = sp.diff(derivada, VAR)
    dfn = numerica(derivada)
    d2fn = numerica(segunda)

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
        if expr.has(sp.Abs):
            primera_local = sp.diff(expresion_local(expr, xi), VAR)
            verificar_derivada(primera_local, xi)
            d2fxi = evaluar(numerica(sp.diff(primera_local, VAR)), xi)
        else:
            verificar_derivada(derivada, xi)
            d2fxi = evaluar(d2fn, xi)
        if dfxi == 0:
            raise ValueError("Punto estacionario sin raíz. Cambia el valor inicial.")
        denominador = dfxi ** 2 - fxi * d2fxi
        if denominador == 0:
            raise ValueError(f"El denominador se anula en x = {xi}")
        xn = xi - (fxi * dfxi) / denominador
        error = abs(xn - xi)
        tabla.append({
            "n": paso, "xi": xi, "fxi": fxi, "dfxi": dfxi,
            "d2fxi": d2fxi, "xn": xn, "error": error,
        })
        fxn = evaluar(fn, xn)
        puntos.append([xn, fxn])
        xi = xn
        if fxn == 0 or (error <= tol and abs(fxn) <= tol):
            convergio = True
            break

    return resultado(
        convergio, xi, tabla, expr, puntos,
        info=f"f'(x) = {sp.sstr(derivada)}   ·   f''(x) = {sp.sstr(segunda)}",
    )
