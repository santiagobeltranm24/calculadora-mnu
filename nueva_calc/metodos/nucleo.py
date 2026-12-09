import math
import re
import ast
import operator

import numpy as np
import sympy as sp

VAR = sp.Symbol("x", real=True)

CONTEXTO = {
    "x": VAR,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "log": sp.log,
    "ln": sp.log,
    "sqrt": sp.sqrt,
    "pi": sp.pi,
    "E": sp.E,
    "Abs": sp.Abs,
    "abs": sp.Abs,
}

ALFABETO = "0123456789ABCDEF"


def parsear(expresion, contexto=CONTEXTO, restricciones=None):
    """Construye expresiones sin ejecutar código ni resolver atributos."""
    if not isinstance(expresion, str) or len(expresion) > 300:
        raise ValueError("Escribe una función de hasta 300 caracteres")
    try:
        raiz = ast.parse(expresion.strip().replace("^", "**"), mode="eval")
    except SyntaxError:
        raise ValueError("Revisa los paréntesis y operadores de la función")
    if len(list(ast.walk(raiz))) > 120:
        raise ValueError("Expresión demasiado compleja")
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.Pow: operator.pow}

    def construir(n, profundidad=0):
        if profundidad > 16:
            raise ValueError("Demasiados niveles de operaciones")
        hijo = lambda nodo: construir(nodo, profundidad+1)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float) and abs(n.value) <= 1e100:
            return sp.Rational(str(n.value))
        if isinstance(n, ast.Name) and isinstance(contexto.get(n.id), sp.Expr):
            return contexto[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = hijo(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            a, b = hijo(n.left), hijo(n.right)
            if isinstance(n.op, ast.Pow) and (b.has(sp.Pow) or any(abs(v)>100 for v in b.atoms(sp.Number))):
                raise ValueError("Exponente demasiado complejo")
            if restricciones is not None:
                if isinstance(n.op,ast.Div):
                    restricciones.append(1/b)
                if isinstance(n.op,ast.Pow):
                    restricciones.append(sp.Pow(a,b,evaluate=False))
            if isinstance(n.op, ast.Div) and b == 0:
                raise ValueError("División entre cero")
            if isinstance(n.op, ast.Pow) and any(isinstance(t, ast.Pow) for t in ast.walk(n.left)) and not a.free_symbols:
                raise ValueError("Potencia numérica anidada no admitida")
            return ops[type(n.op)](a,b)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and len(n.args)==1 and not n.keywords:
            fn = contexto.get(n.func.id)
            if callable(fn):
                argumento = hijo(n.args[0])
                valor = fn(argumento)
                if restricciones is not None:
                    restricciones.append(valor)
                return valor
        raise ValueError("Variable, función u operación no admitida")

    expr = construir(raiz.body)
    if expr.has(sp.nan, sp.zoo, sp.oo, -sp.oo, sp.I):
        raise ValueError("La expresión debe ser real y finita")
    return expr


def numerica(expr):
    return sp.lambdify(VAR, expr, "numpy")


def evaluar(funcion, valor):
    try:
        with np.errstate(all="ignore"):
            resultado = float(funcion(valor))
    except ZeroDivisionError:
        raise ValueError(f"División entre cero al evaluar en x = {valor}")
    except Exception as err:
        raise ValueError(f"No se pudo evaluar en x = {valor}: {err}")
    if not math.isfinite(resultado):
        raise ValueError(f"La función no está definida o diverge en x = {valor}")
    return resultado


def a_geogebra(expr):
    texto = sp.sstr(expr).replace("**", "^")
    texto = texto.replace("Abs(", "abs(")
    return re.sub(r"\bE\b", "e", texto)


def resultado(convergio, raiz, tabla, expr, puntos, aviso=None, info=None, extras=None):
    return {
        "convergio": bool(convergio),
        "raiz": raiz,
        "iteraciones": len(tabla),
        "tabla": tabla,
        "expresion_ggb": a_geogebra(expr),
        "puntos": puntos,
        "aviso": aviso,
        "info": info,
        "extras": extras or [],
    }


def entero_a_base(numero, base):
    if base < 2 or base > 16:
        raise ValueError("La base debe estar entre 2 y 16")
    if numero == 0:
        return "0"
    negativo = numero < 0
    n = abs(numero)
    digitos = []
    while n > 0:
        n, resto = divmod(n, base)
        digitos.append(ALFABETO[resto])
    digitos.reverse()
    texto = "".join(digitos)
    return "-" + texto if negativo else texto


def f6(valor):
    if valor is None:
        return None
    if not math.isfinite(valor):
        raise ValueError("Resultado fuera del rango finito")
    if valor == 0:
        return "0.000000"
    if abs(valor) < 1e-6:
        return f"{valor:.2e}"
    return f"{valor:.6f}"


def polinomio_texto(coeficientes):
    grado_max = len(coeficientes) - 1
    partes = []
    for i, c in enumerate(coeficientes):
        grado = grado_max - i
        if abs(c) < 1e-12:
            continue
        magnitud = f"{abs(c):.6g}"
        if grado == 0:
            cuerpo = magnitud
        elif grado == 1:
            cuerpo = f"{magnitud}·x"
        else:
            cuerpo = f"{magnitud}·x^{grado}"
        partes.append(("-" if c < 0 else "+", cuerpo))
    if not partes:
        return "0"
    texto = ("-" if partes[0][0] == "-" else "") + partes[0][1]
    for signo, cuerpo in partes[1:]:
        texto += f" {signo} {cuerpo}"
    return texto


def leer_filas(cuerpo, columnas, minimo):
    filas = []
    for fila in cuerpo.get("puntos", []):
        celdas = [str(v).strip() for v in fila]
        if all(c == "" for c in celdas):
            continue
        if any(c == "" for c in celdas) or len(celdas) != columnas:
            raise ValueError("Hay filas incompletas en la tabla de datos")
        try:
            valores = [float(c) for c in celdas]
            if not all(map(math.isfinite, valores)) or len(filas)>=500:
                raise ValueError
            filas.append(valores)
        except ValueError:
            raise ValueError("Máximo 500 filas con valores numéricos finitos")
    if len(filas) < minimo:
        raise ValueError(f"Se necesitan al menos {minimo} filas con datos")
    return filas
