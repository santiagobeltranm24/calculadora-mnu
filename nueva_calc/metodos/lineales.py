import math

import numpy as np
import sympy as sp


def _preparar(A, b):
    n = len(A)
    if n < 2 or len(b) != n or any(len(fila) != n for fila in A):
        raise ValueError("La matriz debe ser cuadrada y b debe tener su misma dimensión")
    matriz = [[float(v) for v in A[i]] + [float(b[i])] for i in range(n)]
    if not all(math.isfinite(v) for fila in matriz for v in fila):
        raise ValueError("La matriz y el vector deben ser finitos")
    coef = [fila[:-1] for fila in matriz]
    condicion = np.linalg.cond(coef, np.inf)
    aviso = None
    if not math.isfinite(condicion) or condicion > 1e12:
        # Un pivote pequeño respecto a la fila no demuestra singularidad.
        exacta = sp.Matrix([[sp.Rational(str(v)) for v in fila] for fila in coef])
        if exacta.det(method="domain-ge") == 0:
            raise ValueError("Matriz singular. El sistema no tiene solución única.")
        aviso = "Matriz mal condicionada. La solución puede ser sensible al redondeo incluso con residuo pequeño."
    return matriz, aviso


def _copia(aum):
    return [fila[:] for fila in aum]


def _residuo(A, b, x):
    n = len(A)
    return max(abs(sum(float(A[i][j]) * x[j] for j in range(n)) - float(b[i])) for i in range(n))


def _pivotear(aum, k, n, pasos):
    p = max(range(k, n), key=lambda i: abs(aum[i][k]))
    if aum[p][k] == 0:
        raise ValueError("Pivote nulo. No se puede obtener una solución única con esta precisión")
    if p != k:
        aum[k], aum[p] = aum[p], aum[k]
        pasos.append({"titulo": f"Pivoteo parcial: intercambio F{k + 1} ↔ F{p + 1}", "matriz": _copia(aum), "pivote": [k, k]})


def gauss_pivoteo(A, b):
    aum, aviso = _preparar(A, b)
    n = len(aum)
    pasos = [{"titulo": "Matriz aumentada inicial", "matriz": _copia(aum), "pivote": None}]

    for k in range(n):
        _pivotear(aum, k, n, pasos)
        multiplicadores = []
        for i in range(k + 1, n):
            m = aum[i][k] / aum[k][k]
            multiplicadores.append(f"m{i + 1}{k + 1} = {m:.12g}")
            operaciones = [f"m = {aum[i][k]:.12g} / ({aum[k][k]:.12g}) = {m:.12g}"]
            for j in range(k, n + 1):
                previo = aum[i][j]
                aum[i][j] -= m * aum[k][j]
                operaciones.append(f"F{i+1}, c{j+1}: {previo:.12g} − ({m:.12g} × {aum[k][j]:.12g}) = {aum[i][j]:.12g}")
            aum[i][k] = 0.0
            pasos.append({"titulo":f"F{i+1} ← F{i+1} − m·F{k+1}","detalle":"\n".join(operaciones),"matriz":_copia(aum),"pivote":[k,k]})
        if multiplicadores:
            titulo = f"Eliminación en la columna {k + 1} ({', '.join(multiplicadores)})"
        else:
            titulo = f"Columna {k + 1}: sin filas por debajo del pivote"
        pasos.append({"titulo": titulo, "matriz": _copia(aum), "pivote": [k, k]})

    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        suma = sum(aum[i][j] * x[j] for j in range(i + 1, n))
        x[i] = (aum[i][n] - suma) / aum[i][i]
        productos = " + ".join(f"({aum[i][j]:.12g} × {x[j]:.12g})" for j in range(i+1,n)) or "0"
        pasos.append({"titulo":f"Sustitución regresiva: x{i+1}","detalle":f"Suma = {productos} = {suma:.12g}\nx{i+1} = ({aum[i][n]:.12g} − ({suma:.12g})) / ({aum[i][i]:.12g}) = {x[i]:.12g}"})

    return {"solucion": x, "pasos": pasos, "residuo": _residuo(A, b, x), "aviso": aviso}


def gauss_jordan_pivoteo(A, b):
    aum, aviso = _preparar(A, b)
    n = len(aum)
    pasos = [{"titulo": "Matriz aumentada inicial", "matriz": _copia(aum), "pivote": None}]

    for k in range(n):
        _pivotear(aum, k, n, pasos)
        pivote = aum[k][k]
        anterior = aum[k][:]
        aum[k] = [v / pivote for v in aum[k]]
        aum[k][k] = 1.0
        pasos.append({"titulo": f"Normalización: F{k + 1} ← F{k + 1} / {pivote:.12g}", "matriz": _copia(aum), "pivote": [k, k], "detalle":"\n".join(f"{v:.12g} / ({pivote:.12g}) = {nuevo:.12g}" for v,nuevo in zip(anterior,aum[k]))})

        for i in range(n):
            if i == k:
                continue
            m = aum[i][k]
            if m == 0:
                continue
            operaciones = [f"m = {m:.12g}"]
            for j in range(k, n + 1):
                previo = aum[i][j]
                aum[i][j] -= m * aum[k][j]
                operaciones.append(f"F{i+1}, c{j+1}: {previo:.12g} − ({m:.12g} × {aum[k][j]:.12g}) = {aum[i][j]:.12g}")
            aum[i][k] = 0.0
            pasos.append({"titulo":f"F{i+1} ← F{i+1} − m·F{k+1}","detalle":"\n".join(operaciones),"matriz":_copia(aum),"pivote":[k,k]})
        pasos.append({"titulo": f"Eliminación en la columna {k + 1} (arriba y abajo del pivote)", "matriz": _copia(aum), "pivote": [k, k]})

    x = [aum[i][n] for i in range(n)]
    return {"solucion": x, "pasos": pasos, "residuo": _residuo(A, b, x), "aviso": aviso}


def jacobi(A, b, x0=None, tol=1e-6, iter_max=50):
    aum, aviso = _preparar(A, b)
    n = len(aum)
    M = [fila[:n] for fila in aum]
    c = [fila[n] for fila in aum]

    for i in range(n):
        if M[i][i] == 0:
            raise ValueError(f"El elemento diagonal a{i + 1}{i + 1} es cero: reordena las ecuaciones")

    dominante = all(
        abs(M[i][i]) > sum(abs(M[i][j]) for j in range(n) if j != i) for i in range(n)
    )
    if not dominante:
        aviso = aviso or "La matriz no es estrictamente diagonal dominante. La convergencia no está garantizada."

    x = [float(v) for v in x0] if x0 else [0.0] * n
    if len(x) != n or not all(map(math.isfinite, x)):
        raise ValueError("El vector inicial debe tener n componentes")

    tabla = []
    procedimiento = []
    convergio = False

    for paso in range(1, int(iter_max) + 1):
        for i in range(n):
            terminos = " + ".join(f"({M[i][j]:.12g}·{x[j]:.12g})" for j in range(n) if j != i) or "0"
            valor = (c[i]-sum(M[i][j]*x[j] for j in range(n) if j != i))/M[i][i]
            procedimiento.append({"titulo":f"Iteración {paso}, variable x{i+1}",
                "detalle":f"x{i+1} = ({c[i]:.12g} − ({terminos})) / {M[i][i]:.12g} = {valor:.12g}"})
        nuevo = [
            (c[i] - sum(M[i][j] * x[j] for j in range(n) if j != i)) / M[i][i]
            for i in range(n)
        ]
        if not all(math.isfinite(v) for v in nuevo):
            raise ValueError("El método diverge: aparecen valores no finitos")
        error = max(abs(nuevo[i] - x[i]) for i in range(n))
        procedimiento.append({"titulo":f"Iteración {paso}: error","detalle":"\n".join(f"|{nuevo[i]:.12g} − ({x[i]:.12g})| = {abs(nuevo[i]-x[i]):.12g}" for i in range(n))+f"\nError máximo = {error:.12g}; tolerancia = {tol:.12g}"})
        tabla.append({"n": paso, "valores": nuevo, "error": error})
        x = nuevo
        residuo = _residuo(A, b, x)
        procedimiento[-1]["detalle"] += (f"\nResiduo máximo = {residuo:.12g}. "
            f"Se compara el cambio y el residuo con {tol:.12g}.")
        if residuo == 0 or (error <= tol and residuo <= tol):
            convergio = True
            break

    return {
        "convergio": convergio,
        "solucion": x,
        "iteraciones": len(tabla),
        "tabla": tabla,
        "pasos": procedimiento,
        "residuo": _residuo(A, b, x),
        "aviso": aviso,
        "info": "x_i^(k+1) = (b_i − Σ_(j≠i) a_ij·x_j^(k)) / a_ii; error = máx|x^(k+1) − x^(k)|",
    }


def gauss_seidel(A, b, x0=None, tol=1e-6, iter_max=50):
    if not math.isfinite(float(tol)) or float(tol) <= 0:
        raise ValueError("La tolerancia debe ser mayor que cero")
    if not 1 <= int(iter_max) <= 10000:
        raise ValueError("Las iteraciones máximas deben estar entre 1 y 10000")
    aum, aviso = _preparar(A, b)
    n = len(aum)
    M = [fila[:n] for fila in aum]
    c = [fila[n] for fila in aum]

    for i in range(n):
        if M[i][i] == 0:
            raise ValueError(f"El elemento diagonal a{i + 1}{i + 1} es cero: reordena las ecuaciones")

    dominante = all(
        abs(M[i][i]) > sum(abs(M[i][j]) for j in range(n) if j != i) for i in range(n)
    )
    if not dominante:
        aviso = aviso or "La matriz no es estrictamente diagonal dominante. La convergencia no está garantizada."

    x = [float(v) for v in x0] if x0 else [0.0] * n
    if len(x) != n or not all(map(math.isfinite, x)):
        raise ValueError("El vector inicial debe tener n componentes")

    tabla = []
    procedimiento = []
    convergio = False

    for paso in range(1, int(iter_max) + 1):
        previo = x[:]
        for i in range(n):
            aportes = [(M[i][j], x[j]) for j in range(n) if j != i]
            suma = sum(a*v for a,v in aportes)
            calculado = (c[i]-suma)/M[i][i]
            detalle_suma = " + ".join(f"({a:.12g}·{v:.12g})" for a,v in aportes) or "0"
            procedimiento.append({"titulo":f"Iteración {paso}, x{i+1}",
               "detalle":f"x{i+1} = [{c[i]:.12g} − ({detalle_suma})] / {M[i][i]:.12g} = {calculado:.12g}"})
            x[i] = calculado
        if not all(math.isfinite(v) for v in x):
            raise ValueError("El método diverge: aparecen valores no finitos")
        error = max(abs(x[i] - previo[i]) for i in range(n))
        procedimiento.append({"titulo":f"Iteración {paso}: error","detalle":"\n".join(f"|{x[i]:.12g} − ({previo[i]:.12g})| = {abs(x[i]-previo[i]):.12g}" for i in range(n))+f"\nError máximo = {error:.12g}; tolerancia = {tol:.12g}"})
        tabla.append({"n": paso, "valores": x[:], "error": error})
        residuo = _residuo(A, b, x)
        procedimiento[-1]["detalle"] += (f"\nResiduo máximo = {residuo:.12g}. "
            f"Se compara el cambio y el residuo con {tol:.12g}.")
        if residuo == 0 or (error <= tol and residuo <= tol):
            convergio = True
            break

    return {
        "convergio": convergio,
        "solucion": x,
        "iteraciones": len(tabla),
        "tabla": tabla,
        "pasos": procedimiento,
        "residuo": _residuo(A, b, x),
        "aviso": aviso,
        "info": "x_i^(k+1) = (b_i − Σ_(j<i) a_ij·x_j^(k+1) − Σ_(j>i) a_ij·x_j^(k)) / a_ii; error = máx|x^(k+1) − x^(k)|",
    }
