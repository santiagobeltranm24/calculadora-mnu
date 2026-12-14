from .integracion import REGLAS


def _ayuda_integracion(regla, variante):
    p = regla.paso
    simple = variante == "simple"
    forma = {1:"un trapecio", 2:"una parábola", 3:"un polinomio cúbico"}[p]
    numerador = "h" if regla.numerador == 1 else f"{regla.numerador}h"
    factor = f"{numerador}/{regla.divisor}"
    tex = rf"\frac{{{numerador}}}{{{regla.divisor}}}"
    paso = {1:"b − a", 2:"(b − a)/2", 3:"(b − a)/3"}[p] if simple else "(b − a)/n"
    if simple:
        resumen = f"Usa {forma} en todo el intervalo. Los {p+1} nodos incluyen ambos extremos."
        regla_pesos = "Aplica en orden los pesos " + ", ".join(map(str, regla.pesos)) + "."
        suma = " + ".join(("" if w == 1 else str(w)) + f"f_{i}" for i,w in enumerate(regla.pesos))
        formula = f"h = {paso}. I ≈ ({factor})[{suma}]."
        latex = rf"I\approx {tex}\left({suma}\right)"
        uso = [f"Escribe f(x), a y b. La regla fija n = {p}.",
               "Para elegir más subintervalos selecciona Compuesto."]
    else:
        resumen = f"Usa {forma} en cada " + ("subintervalo." if p == 1 else f"grupo de {p} subintervalos.")
        regla_pesos = {
            1:"Los extremos pesan 1 y los nodos interiores pesan 2.",
            2:"Los extremos pesan 1. Los índices interiores impares pesan 4 y los pares pesan 2.",
            3:"Los extremos pesan 1. Los índices interiores múltiplos de 3 pesan 2 y los demás pesan 3.",
        }[p]
        formula = f"h = {paso}. I ≈ ({factor}) Σ_(i=0..n) w_i f_i. {regla_pesos}"
        latex = rf"I\approx {tex}\sum_{{i=0}}^n w_i f_i"
        uso = ["Escribe f(x) y los límites a y b.", f"Elige {regla.requisito}.",
               "Compara los aportes de cada grupo con la suma total."]
    return {
        "resumen":resumen, "formula":formula, "latex":latex, "paso":paso,
        "pesos":regla_pesos, "uso":uso,
        "pasos":[f"Calcula h = {paso}.", "Forma los nodos x_i = a + i·h y evalúa f_i = f(x_i).",
                 regla_pesos, f"Multiplica la suma ponderada por {factor}.",
                 "Compara con la integral de referencia y revisa el error de truncamiento."],
    }


AYUDA = {
    **{f"{clave}-{variante}": _ayuda_integracion(regla, variante)
       for clave, regla in REGLAS.items() for variante in ("simple", "compuesto")},
    "diferenciacion-numerica": {
        "resumen": "Estima la primera derivada usando valores de la función separados por h.",
        "formula": "Progresiva: [f(x+h) − f(x)]/h; regresiva: [f(x) − f(x−h)]/h; central: [f(x+h) − f(x−h)]/(2h).",
        "pasos": ["Elige x y un paso h positivo.", "Evalúa los puntos requeridos.", "Sustituye los valores en la fórmula y divide.", "Compara con la derivada exacta si está disponible."],
        "uso": ["Introduce f(x), x y h.", "Selecciona un método o compara los tres.", "Pulsa Calcular para ver los pasos, errores y gráficas."],
    },
    "newton-sistemas": {
        "resumen": "Newton-Raphson multivariable para dos ecuaciones F(x,y)=0. Calcula la Jacobiana y resuelve un sistema lineal para obtener el incremento.",
        "formula": "J(Xk) · Δk = −F(Xk); X(k+1) = Xk + λ·Δk (0 < λ ≤ 1)",
        "pasos": [
            "Escribe las dos ecuaciones como expresiones igualadas a cero.",
            "Deriva parcialmente para formar la matriz Jacobiana.",
            "Elige el vector inicial X0.",
            "Evalúa F(Xk) y J(Xk); resuelve J·Δ = −F.",
            "Calcula X(k+1) = Xk + λΔ; disminuye λ si el residuo empeora.",
            "Comprueba el residuo máximo ||F(X)|| y compara con la tolerancia.",
        ],
        "uso": [
            "Introduce f1(x,y) y f2(x,y), por ejemplo x**2+y**2-4 y x-y-1.",
            "Indica x0, y0, tolerancia e iteraciones máximas.",
            "Pulsa Resolver y navega el tutorial con Anterior/Siguiente.",
        ],
    },
    "errores": {
        "resumen": "Mide qué tan lejos está un valor aproximado del real y qué ocurre con ese error cuando pasa por una función. También convierte enteros a otras bases para ver cómo se representan.",
        "formula": "EA = |real − aprox|   ER = EA / |real|   EP = ER · 100   EA_f ≈ |f'(p)| · EA_p",
        "pasos": [
            "Identifica el valor real p y el valor aproximado p*.",
            "Calcula el error absoluto EA = |p − p*|.",
            "Si p ≠ 0, divide entre |p| para obtener ER. Con p = 0 solo se define el error absoluto.",
            "Multiplica ER por 100 para el error porcentual EP.",
            "Criterio suficiente para m cifras significativas correctas con ER positivo: ER ≤ 0.5 × 10^(−m). Si EA = 0 hay coincidencia exacta.",
            "Error en una función: evalúa f(p) y f(p*), compara los resultados y estima el error con |f'(p)| · EA.",
            "Conversión de base: divide el número entre la base una y otra vez y lee los residuos de abajo hacia arriba.",
        ],
        "uso": [
            "Conversión: escribe el entero y la base destino (2 a 16).",
            "Comparación: escribe el valor real y el aproximado.",
            "Error en función: escribe f(x), p y p*.",
        ],
    },
    "punto-fijo": {
        "resumen": "Convierte f(x) = 0 en x = g(x) y repite x_(n+1) = g(x_n) desde un valor inicial. El residuo mide cuánto falta para cumplir g(x) = x. Si |g′| < 1 en un punto fijo y g es diferenciable allí, la iteración converge desde valores suficientemente cercanos.",
        "formula": "x_(n+1) = g(x_n)   cambio = |x_(n+1) − x_n|",
        "pasos": [
            "Despeja x de f(x) = 0 para obtener x = g(x).",
            "Elige un valor inicial x0 cercano a la raíz.",
            "Calcula x1 = g(x0), luego x2 = g(x1), y así sucesivamente.",
            "En cada paso calcula el cambio |x_(n+1) − x_n|.",
            "Comprueba el cambio y el residuo |g(x nuevo) − x nuevo| con la tolerancia.",
            "La pendiente en x0 orienta sobre la convergencia local. Para garantizar contracción en un intervalo se requiere que g lo preserve y que |g′| esté acotada por una constante menor que 1.",
        ],
        "uso": [
            "Escribe g(x), por ejemplo sqrt(10/(x+4)).",
            "Indica x0, la tolerancia y las iteraciones máximas.",
            "Calcula para ver la tabla y la gráfica con la recta y = x.",
        ],
    },
    "newton": {
        "resumen": "Traza la tangente a f en el punto actual y toma su corte con el eje x como siguiente aproximación. Converge rápido si x0 está cerca de la raíz y f'(x) no se anula.",
        "formula": "x_(n+1) = x_n − f(x_n) / f'(x_n)",
        "pasos": [
            "Calcula la derivada f'(x).",
            "Elige un valor inicial x0 cercano a la raíz.",
            "Evalúa f(x_n) y f'(x_n).",
            "Calcula x_(n+1) = x_n − f(x_n) / f'(x_n).",
            "Comprueba el cambio |x_(n+1) − x_n| y el residuo |f(x_(n+1))|. Termina si ambos son ≤ tolerancia o el residuo es cero.",
            "Si f(x_n) = 0, ya encontraste una raíz. Si solo f′(x_n) es cero, prueba otro punto inicial.",
        ],
        "uso": [
            "Escribe f(x); la derivada se calcula sola.",
            "Indica x0, la tolerancia y las iteraciones máximas.",
            "Calcula para ver la tabla y la gráfica.",
        ],
    },
    "newton-segundo-orden": {
        "resumen": "Newton modificado aplicado a f/f′. Usa la segunda derivada. Es útil con raíces múltiples, donde el método clásico se vuelve lento.",
        "formula": "x_(n+1) = x_n − f·f' / (f'² − f·f'')",
        "pasos": [
            "Calcula f'(x) y f''(x).",
            "Elige un valor inicial x0.",
            "Evalúa f, f' y f'' en x_n.",
            "Si f = 0, termina. Para continuar hacen falta f′ y el denominador (f′)² − f·f″ distintos de cero.",
            "Calcula x_(n+1) = x_n − f·f' / (f'² − f·f'').",
            "Comprueba el cambio |x_(n+1) − x_n| y el residuo |f(x_(n+1))|. Termina si ambos son ≤ tolerancia o el residuo es cero.",
        ],
        "uso": [
            "Escribe f(x); las dos derivadas se calculan solas.",
            "Indica x0, la tolerancia y las iteraciones máximas.",
            "Calcula para ver la tabla y la gráfica.",
        ],
    },
    "biseccion": {
        "resumen": "Para f continua en [a, b] con cambio de signo, reduce el intervalo a la mitad en cada paso. La semilongitud acota el error del punto medio.",
        "formula": "c = (a + b) / 2   |c − raíz| ≤ (b − a) / 2",
        "pasos": [
            "Comprueba la continuidad en [a, b]. Si ningún extremo es raíz, exige signos opuestos.",
            "Calcula el punto medio c = (a + b) / 2.",
            "Evalúa f(c). Si f(c) = 0, c es la raíz.",
            "Antes de cambiar los extremos, calcula la cota (b − a) / 2. Si es menor o igual a la tolerancia, devuelve c.",
            "Si f(a) y f(c) tienen signos opuestos, haz b = c. En otro caso, haz a = c. Repite.",
        ],
        "uso": [
            "Escribe f(x) y los extremos a y b.",
            "Indica la tolerancia y las iteraciones máximas.",
            "Calcula para ver a, b, c, f(c) y la cota del error.",
        ],
    },
    "falsa-posicion": {
        "resumen": "Como la bisección, pero en lugar del punto medio usa el punto donde la recta que une (a, f(a)) y (b, f(b)) corta el eje x. Puede estancarse cerca de un extremo.",
        "formula": "c = (a·f(b) − b·f(a)) / (f(b) − f(a))",
        "pasos": [
            "Comprueba la continuidad en [a, b]. Si ningún extremo es raíz, exige signos opuestos.",
            "Calcula c con la fórmula de la recta que une los extremos.",
            "Evalúa f(c).",
            "Si f(c) = 0, termina. En caso contrario conserva el subintervalo con cambio de signo.",
            "Desde la segunda iteración calcula el cambio |c_n − c_(n−1)|.",
            "Repite hasta obtener residuo nulo o hasta que tanto el cambio como el residuo máximo sean menores o iguales a la tolerancia.",
        ],
        "uso": [
            "Escribe f(x) y los extremos a y b.",
            "Indica la tolerancia y las iteraciones máximas.",
            "Calcula para ver la tabla de iteraciones.",
        ],
    },
    "secante": {
        "resumen": "Reemplaza la derivada de Newton por la pendiente de la recta que pasa por los dos últimos puntos. No necesita f'(x) ni cambio de signo, pero sí dos valores iniciales.",
        "formula": "x_(n+1) = x_n − f(x_n)·(x_n − x_(n−1)) / (f(x_n) − f(x_(n−1)))",
        "pasos": [
            "Elige dos valores iniciales x0 y x1.",
            "Evalúa f(x_(n−1)) y f(x_n).",
            "Calcula x_(n+1) con la fórmula.",
            "Calcula el cambio |x_(n+1) − x_n|.",
            "Desplaza los valores (x_n pasa a ser x_(n−1)) y repite.",
            "Comprueba el cambio |x_(n+1) − x_n| y el residuo |f(x_(n+1))|. Termina si ambos son ≤ tolerancia o el residuo es cero.",
        ],
        "uso": [
            "Escribe f(x), x0 y x1.",
            "Indica la tolerancia y las iteraciones máximas.",
            "Calcula para ver la tabla de iteraciones.",
        ],
    },
    "gauss": {
        "resumen": "Convierte el sistema en uno triangular superior con operaciones entre filas y lo resuelve por sustitución hacia atrás. El pivoteo parcial intercambia filas para usar siempre el pivote de mayor valor absoluto y reducir errores de redondeo.",
        "formula": "m_ik = a_ik / a_kk   F_i ← F_i − m_ik · F_k   x_i = (b_i − Σ_(j>i) a_ij·x_j) / a_ii",
        "pasos": [
            "Escribe la matriz aumentada [A | b].",
            "En la columna k busca el elemento de mayor valor absoluto desde la fila k hacia abajo e intercambia filas para dejarlo como pivote.",
            "Para cada fila inferior calcula el multiplicador m = a_ik / a_kk.",
            "Resta m veces la fila pivote a esa fila para anular el elemento de la columna k.",
            "Repite con todas las columnas hasta obtener una matriz triangular superior.",
            "Resuelve por sustitución hacia atrás, empezando por la última incógnita.",
        ],
        "uso": [
            "Elige el tamaño n (2 a 6).",
            "Llena la matriz A y el vector b.",
            "Calcula para ver cada paso, la solución y su residuo.",
        ],
    },
    "gauss-jordan": {
        "resumen": "Variante de Gauss que lleva la matriz hasta la identidad: en cada columna normaliza el pivote a 1 y elimina por arriba y por abajo. La última columna queda como la solución, sin sustitución hacia atrás.",
        "formula": "F_k ← F_k / a_kk   F_i ← F_i − a_ik · F_k  (i ≠ k)",
        "pasos": [
            "Escribe la matriz aumentada [A | b].",
            "Aplica pivoteo parcial: intercambia filas para que el pivote sea el mayor de la columna.",
            "Divide la fila pivote entre el pivote para obtener un 1.",
            "Anula los demás elementos de la columna (arriba y abajo) restando múltiplos de la fila pivote.",
            "Repite con cada columna.",
            "Lee la solución en la última columna.",
        ],
        "uso": [
            "Elige el tamaño n (2 a 6).",
            "Llena la matriz A y el vector b.",
            "Calcula para ver cada paso y la solución.",
        ],
    },
    "jacobi": {
        "resumen": "Método iterativo: despeja cada incógnita de su ecuación y la actualiza usando solo los valores de la iteración anterior. Converge si la matriz es estrictamente diagonal dominante.",
        "formula": "x_i^(k+1) = (b_i − Σ_(j≠i) a_ij · x_j^(k)) / a_ii",
        "pasos": [
            "Verifica que |a_ii| > Σ_(j≠i)|a_ij| en cada fila (diagonal dominante).",
            "Despeja x_i de la ecuación i.",
            "Elige un vector inicial (por ejemplo, todos ceros).",
            "Calcula todas las componentes nuevas con los valores de la iteración anterior.",
            "Calcula el error como el mayor |x_nuevo − x_anterior|.",
            "Repite hasta obtener residuo nulo o hasta que tanto el cambio como el residuo máximo sean menores o iguales a la tolerancia.",
        ],
        "uso": [
            "Elige n y llena A y b.",
            "Indica el vector inicial, la tolerancia y las iteraciones máximas.",
            "Calcula para ver la tabla de iteraciones.",
        ],
    },
    "gauss-seidel": {
        "resumen": "Parecido a Jacobi, pero cada incógnita se calcula con los valores ya actualizados de la misma iteración. Por eso suele converger en menos iteraciones.",
        "formula": "x_i^(k+1) = (b_i − Σ_(j<i) a_ij·x_j^(k+1) − Σ_(j>i) a_ij·x_j^(k)) / a_ii",
        "pasos": [
            "Verifica que la matriz sea diagonal dominante.",
            "Despeja x_i de cada ecuación.",
            "Elige un vector inicial.",
            "Calcula x_1 y úsalo de inmediato para calcular x_2, luego x_3, y así hasta x_n.",
            "Calcula el error como el mayor |x_nuevo − x_anterior|.",
            "Repite hasta obtener residuo nulo o hasta que tanto el cambio como el residuo máximo sean menores o iguales a la tolerancia.",
        ],
        "uso": [
            "Elige n y llena A y b.",
            "Indica el vector inicial, la tolerancia y las iteraciones máximas.",
            "Calcula para ver la tabla de iteraciones.",
        ],
    },
    "redondeo-truncamiento": {
        "resumen": "Cuando un número se limita a k dígitos hay dos formas de hacerlo: redondear (al valor más cercano) o truncar (cortar). Ambas introducen un error que se mide con EA, ER y EP.",
        "formula": "EA = |x − x*|   ER = EA / |x|   EP = ER · 100",
        "pasos": [
            "Decide cuántos decimales o cifras significativas conservar (k).",
            "Truncamiento: elimina los dígitos sobrantes sin modificar los que quedan.",
            "Redondeo: mira el primer dígito descartado; si es 5 o más, suma 1 al último dígito conservado.",
            "Calcula el error absoluto |x − x*| de cada caso.",
            "Calcula el error relativo y el porcentual.",
            "Compara ambos errores.",
        ],
        "uso": [
            "Escribe el número, por ejemplo 3.14159265.",
            "Elige la cantidad k y si son decimales o cifras significativas.",
            "Calcula para comparar redondeo y truncamiento.",
        ],
    },
    "taylor": {
        "resumen": "Aproxima una función cerca de un punto a con un polinomio construido con sus derivadas en ese punto. El error puede aumentar al añadir un término. Evalúa cada suma parcial.",
        "formula": "P_n(x) = Σ_(k=0..n) f^(k)(a) / k! · (x − a)^k",
        "pasos": [
            "Elige el centro a y el orden n.",
            "Calcula las derivadas f, f', f'', … hasta el orden n.",
            "Evalúa cada derivada en a y divide entre k!.",
            "Arma cada término f^(k)(a) / k! · (x − a)^k.",
            "Suma los términos para obtener P_n(x) en el valor pedido.",
            "Compara con f(x). El error observado también puede incluir redondeo.",
        ],
        "uso": [
            "Escribe f(x), el centro a, el orden n y el valor x donde evaluar.",
            "Calcula para ver cada término, la suma parcial y el error.",
        ],
    },
    "interpolacion-lineal": {
        "resumen": "Une dos puntos consecutivos con una recta y estima el valor intermedio sobre ella. Es el caso más simple de interpolación.",
        "formula": "y = y0 + (y1 − y0) / (x1 − x0) · (x − x0)",
        "pasos": [
            "Ubica los dos puntos (x0, y0) y (x1, y1) que encierran al valor x.",
            "Calcula la pendiente m = (y1 − y0) / (x1 − x0).",
            "Calcula y = y0 + m · (x − x0).",
            "Si x queda fuera de los datos es extrapolación y la estimación es menos confiable.",
        ],
        "uso": [
            "Escribe los puntos (x, y) en la tabla; usa + fila para agregar más.",
            "Indica el valor x a interpolar.",
            "Calcula.",
        ],
    },
    "newton-adelante": {
        "resumen": "Interpola con datos igualmente espaciados usando diferencias finitas hacia adelante. Es más preciso cuando x está cerca del inicio de la tabla.",
        "formula": "s = (x − x0) / h   P(x) = y0 + s·Δy0 + s(s−1)/2! · Δ²y0 + …",
        "pasos": [
            "Verifica que los x estén igualmente espaciados con paso h.",
            "Construye la tabla de diferencias: Δy_i = y_(i+1) − y_i, y así con los órdenes superiores.",
            "Calcula s = (x − x0) / h.",
            "Calcula cada término s(s−1)…(s−k+1) / k! · Δ^k y0.",
            "Suma los términos para obtener P(x).",
        ],
        "uso": [
            "Escribe los puntos (x, y) con x igualmente espaciados.",
            "Indica el valor x a interpolar.",
            "Calcula para ver la tabla de diferencias y los términos.",
        ],
    },
    "lagrange": {
        "resumen": "Construye el polinomio que pasa por todos los puntos como suma de y_i multiplicado por un polinomio base L_i, que vale 1 en x_i y 0 en los demás nodos. No requiere espaciado uniforme.",
        "formula": "P(x) = Σ y_i · L_i(x)   L_i(x) = Π_(j≠i) (x − x_j) / (x_i − x_j)",
        "pasos": [
            "Escribe los puntos (x_i, y_i); los x deben ser distintos.",
            "Para cada i calcula L_i(x) como el producto de (x − x_j) / (x_i − x_j) con j ≠ i.",
            "Multiplica cada L_i(x) por y_i.",
            "Suma todos los productos para obtener P(x).",
        ],
        "uso": [
            "Escribe los puntos (x, y) en la tabla.",
            "Indica el valor x a interpolar.",
            "Calcula para ver las bases, la suma y el polinomio resultante.",
        ],
    },
    "diferencias-divididas": {
        "resumen": "Forma de Newton del polinomio interpolante: una tabla de diferencias divididas cuya primera fila da los coeficientes. Admite espaciado irregular y permite agregar puntos sin rehacer todo.",
        "formula": "P(x) = f[x0] + f[x0,x1](x−x0) + f[x0,x1,x2](x−x0)(x−x1) + …",
        "pasos": [
            "Escribe los puntos (x_i, y_i) con x distintos.",
            "Primera columna: f[x_i] = y_i.",
            "Siguientes columnas: cada valor es (diferencia de los dos valores vecinos de la columna anterior) entre (x_(i+k) − x_i).",
            "Los coeficientes son los primeros elementos de cada columna.",
            "Arma P(x) con los productos (x − x0)(x − x1)… y evalúa.",
        ],
        "uso": [
            "Escribe los puntos (x, y) en la tabla.",
            "Indica el valor x a interpolar.",
            "Calcula para ver la tabla de diferencias divididas y el polinomio.",
        ],
    },
    "regresion-lineal": {
        "resumen": "Ajusta la recta y = a + b·x que minimiza la suma de errores al cuadrado (mínimos cuadrados). Sirve para proyectar valores con tendencia lineal.",
        "formula": "b = (nΣxy − ΣxΣy) / (nΣx² − (Σx)²)   a = ȳ − b·x̄",
        "pasos": [
            "Arma una tabla con x, y, x·y y x².",
            "Calcula las sumas Σx, Σy, Σxy y Σx².",
            "Calcula la pendiente b y el intercepto a.",
            "Escribe la recta y = a + b·x.",
            "Calcula r y R² para ver qué tan bueno es el ajuste.",
            "Reemplaza x en la recta para proyectar.",
        ],
        "uso": [
            "Escribe los datos (x, y) en la tabla.",
            "Opcional: indica el valor de x a proyectar.",
            "Calcula para ver la ecuación, los coeficientes y la proyección.",
        ],
    },
    "regresion-exponencial": {
        "resumen": "Ajusta y = a·e^(b·x). Se linealiza con logaritmo natural, ln y = ln a + b·x, se hace regresión lineal y se recupera a = e^(ln a). Requiere y > 0.",
        "formula": "ln y = A + B·x   A = ln a   a = e^A   b = B",
        "pasos": [
            "Verifica que todos los y sean positivos.",
            "Calcula ln y para cada dato.",
            "Haz regresión lineal de ln y contra x para obtener A y B.",
            "Los parámetros son b = B y a = e^A.",
            "Proyecta con y = a·e^(b·x).",
        ],
        "uso": [
            "Escribe los datos (x, y) con y positivo.",
            "Opcional: indica el valor de x a proyectar.",
            "Calcula para ver la ecuación y la proyección.",
        ],
    },
    "regresion-potencial": {
        "resumen": "Ajusta y = a·x^b. Con logaritmos se linealiza: ln y = ln a + b·ln x. Requiere x > 0 y y > 0.",
        "formula": "ln y = A + B·ln x   A = ln a   a = e^A   b = B",
        "pasos": [
            "Verifica que x y y sean positivos.",
            "Calcula ln x y ln y para cada dato.",
            "Haz regresión lineal de ln y contra ln x para obtener A y B.",
            "Los parámetros son b = B y a = e^A.",
            "Proyecta con y = a·x^b.",
        ],
        "uso": [
            "Escribe los datos (x, y) con valores positivos.",
            "Opcional: indica el valor de x a proyectar.",
            "Calcula para ver la ecuación y la proyección.",
        ],
    },
    "regresion-cuadratica": {
        "resumen": "Ajusta la parábola y = a + b·x + c·x² por mínimos cuadrados resolviendo tres ecuaciones normales con las sumas de potencias de x.",
        "formula": "n·a + Σx·b + Σx²·c = Σy   Σx·a + Σx²·b + Σx³·c = Σxy   Σx²·a + Σx³·b + Σx⁴·c = Σx²y",
        "pasos": [
            "Arma una tabla con x, y, x², x³, x⁴, x·y y x²·y.",
            "Calcula la suma de cada columna.",
            "Plantea las tres ecuaciones normales (sistema 3×3).",
            "Resuelve el sistema (por ejemplo con Gauss) para a, b y c.",
            "Escribe la parábola y proyecta con el valor de x deseado.",
        ],
        "uso": [
            "Escribe al menos 3 datos (x, y) con x distintos.",
            "Opcional: indica el valor de x a proyectar.",
            "Calcula para ver las ecuaciones normales, los coeficientes y la proyección.",
        ],
    },
    "series-de-tiempo": {
        "resumen": "Usa los valores pasados para pronosticar el siguiente. El promedio móvil promedia los últimos k valores; el suavizamiento exponencial da más peso a los datos recientes con un factor α. La calidad se mide con MAD, MSE y MAPE.",
        "formula": "Promedio móvil: F(t+1) = (Y_t + … + Y_(t−k+1)) / k   Suavizamiento: F(t+1) = α·Y_t + (1 − α)·F(t)",
        "pasos": [
            "Ordena los valores en el tiempo (t = 1, 2, …).",
            "Promedio móvil: promedia los últimos k valores para pronosticar el siguiente.",
            "Suavizamiento exponencial: toma F(2) = Y_1 y aplica F(t+1) = α·Y_t + (1 − α)·F(t).",
            "Calcula el error de cada pronóstico: Y_t − F_t.",
            "Calcula MAD (promedio de |error|), MSE (promedio de error²) y MAPE (promedio de 100 · |error| / |valor| para valores reales no nulos).",
            "El último pronóstico es la proyección para el siguiente periodo.",
        ],
        "uso": [
            "Escribe los valores de la serie en orden, uno por fila.",
            "Elige el método y el parámetro: periodo k (promedio móvil) o α entre 0 y 1 (suavizamiento).",
            "Pulsa Calcular para ver los pronósticos, los errores y la proyección.",
            "Con cinco o más datos, pulsa Buscar la mejor r para comparar ambos métodos. Se ordenan por la correlación de Pearson con signo, de mayor a menor.",
            "Compara el MAD de la primera fila con el menor MAD. Una r alta puede acompañar a errores grandes.",
        ],
    },
}
