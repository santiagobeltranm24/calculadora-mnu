# NUMERIX — Numerical Methods Studio

Aplicación web académica para explorar y ejecutar métodos numéricos. El proyecto reúne explicaciones, formularios interactivos, tablas de iteraciones y resultados para el estudio de análisis numérico.

## Descargar la calculadora

Puedes descargar el proyecto completo en formato ZIP desde este enlace:

[**Descargar calculadora-mnu (.zip)**](https://github.com/santiagobeltranm24/calculadora-mnu/archive/refs/heads/main.zip)

Después de descomprimirlo, sigue los pasos de [Ejecución local](#ejecución-local) para instalar las dependencias e iniciar la aplicación en tu computadora.

## Funcionalidades de NUMERIX

La navegación conserva el orden del catálogo. El buscador, los temas claro y oscuro y el modo presentación permiten usar el estudio en clase. Los procedimientos se abren completos y se pueden recorrer paso a paso. KaTeX se sirve localmente desde `static/katex` con su licencia MIT. GeoGebra requiere conexión externa.

- Aproximación, conversión de base, errores, propagación de primer orden, redondeo, truncamiento y Taylor.
- Punto fijo, Newton, Newton de segundo orden, bisección, falsa posición y secante. Las curvas locales y las tablas permiten contrastar las aproximaciones.
- Gauss y Gauss-Jordan con pivoteo, Jacobi, Gauss-Seidel y Newton para sistemas de dos ecuaciones.
- Interpolación lineal, Newton hacia adelante, Lagrange y diferencias divididas.
- Regresiones lineal, exponencial, potencial y cuadrática, además de series de tiempo. Los modelos logarítmicos se ajustan en la escala transformada y se evalúan en la original.
- Diferencias progresiva, regresiva y central. El término principal del truncamiento presupone suavidad local.
- Integración numérica con seis calculadoras para trapecio, Simpson 1/3 y Simpson 3/8.

## Integración numérica

Elige la variante desde el catálogo o cambia entre **Simple** y **Compuesto** junto al título de cada método. Cada página tiene su propio ejemplo, fórmula, procedimiento y reporte PDF.

| Regla | Simple · n fijo | Compuesto · n admitido | Pesos por grupo |
| --- | --- | --- | --- |
| Trapecio | [1](https://calculadora-mnu-vx9l.onrender.com/hito4/trapecio-simple) | [2, 3, …, 200](https://calculadora-mnu-vx9l.onrender.com/hito4/trapecio-compuesto) | 1, 1 |
| Simpson 1/3 | [2](https://calculadora-mnu-vx9l.onrender.com/hito4/simpson-13-simple) | [4, 6, …, 200](https://calculadora-mnu-vx9l.onrender.com/hito4/simpson-13-compuesto) | 1, 4, 1 |
| Simpson 3/8 | [3](https://calculadora-mnu-vx9l.onrender.com/hito4/simpson-38-simple) | [6, 9, …, 198](https://calculadora-mnu-vx9l.onrender.com/hito4/simpson-38-compuesto) | 1, 3, 3, 1 |

En la variante simple introduce f(x), a y b. En la compuesta también se pide n, el número total de subintervalos iguales. Hay n + 1 nodos y h = (b − a)/n. Las aplicaciones consecutivas comparten un extremo de peso 1 + 1 = 2. La tabla adicional muestra la contribución de cada grupo. Al invertir los límites cambia el signo.

Con x² entre 0 y 2, trapecio simple da 4 y trapecio compuesto con n = 2 da 3. La integral exacta es 8/3. Con x³ entre 0 y 3, ambas variantes de Simpson 3/8 dan 81/4. En aritmética exacta, el error de truncamiento por aplicación es de orden 3 para trapecio y 5 para Simpson. Con intervalo fijo y suficiente suavidad, los órdenes globales de las versiones compuestas son 2 y 4, respectivamente.

Las rutas originales siguen abriendo la calculadora simple. Las llamadas anteriores a la API con n conservan la selección automática. Las nuevas rutas aceptan los sufijos `-simple` y `-compuesto` y comprueban que n coincida con la variante elegida.

## Precisión y alcance

### Cómo interpretar los resultados

- **Bisección.** La mitad del intervalo antes de actualizar los extremos acota el error en la posición del punto medio. Se comprueba la continuidad en el intervalo y se conservan los puntos excluidos por la expresión original, incluso si se cancela un factor. Falsa posición usa la misma comprobación de dominio.
- **Newton, Newton modificado, secante, falsa posición y punto fijo.** Se acepta un residuo calculado igual a cero o se exige que tanto el cambio absoluto como el residuo queden dentro de la tolerancia. Para punto fijo el residuo es |g(x) − x|. La tolerancia es absoluta y depende de la escala de la ecuación. El método llamado «Newton de segundo orden» aplica Newton a f/f′ y utiliza f″.
- **Sistemas.** Jacobi y Gauss-Seidel comparan el cambio máximo y el residuo máximo con la tolerancia, y paran también si el residuo calculado es cero. Newton para dos ecuaciones usa el residuo máximo y reduce el paso cuando hace falta. En un sistema mal condicionado, incluso una solución con residuo pequeño puede ser imprecisa.
- **Errores.** Para un error relativo positivo, se informa el mayor entero n ≥ 1 que satisface el criterio suficiente Er ≤ 0.5 × 10^(−n), o cero si no se garantiza ninguna cifra. La coincidencia exacta se indica por separado.
- **Polinomios y ajustes.** Los polinomios de interpolación se desarrollan con fracciones a partir de los nodos decimales leídos. Se conserva la forma por bases en expresiones muy grandes. Las regresiones usan datos centrados para evaluar el modelo y evitar pérdidas de precisión. Una respuesta constante deja R² indefinido.

### Referencias y límites

El error absoluto compara el cálculo de máquina con una referencia simbólica o una evaluación numérica que solicita 45 dígitos a SymPy. La precisión solicitada no garantiza cifras correctas para toda función. Con referencia cero, los errores relativo y porcentual quedan indefinidos. La cota de truncamiento se distingue del cálculo por 33 muestras, que puede omitir extremos. Se admiten integrales propias con dominio verificable. No se resuelven integrales impropias por valor principal.

Se admiten expresiones de hasta 300 caracteres con operadores aritméticos, potencias, x, pi, E y funciones como sin(x), exp(x), sqrt(x), log(x) y abs(x). Usa multiplicación explícita. El análisis de dominio y derivabilidad no demuestra regularidad en todos los casos. El límite temporal de 10 segundos opera en el hilo principal de trabajadores síncronos Linux.

Las tablas de datos admiten importación CSV y Excel. Los informes PDF usan fórmulas en texto y gráficas vectoriales. Si se supera 1 MB de datos de reporte, abre todos los pasos y usa la impresión del navegador. Máximos generales de 500 filas, 60 nodos de interpolación, 20 ecuaciones, 500 iteraciones y 200 subintervalos. Algunos métodos imponen límites menores.

Las pruebas de `tests/test_formulas.py` incluyen raíces conocidas, sistemas contrastados con NumPy, recuperación de polinomios, proyecciones con distintas escalas y cuadraturas en ambos sentidos con cotas calculadas mediante fracciones. La comparación de Pearson se contrasta con `statistics.correlation` en `tests/test_series.py`. Para repasar las convenciones, consulta [Newton en Fundamentals of Numerical Computation](https://fncbook.com/newton/) y [medidas de error de B. LeMesurier](https://lemesurierb.people.charleston.edu/numerical-methods-and-analysis-python/main/error-measures-convergence-rates.html).

Ejecuta `python -m unittest discover -s tests` desde `nueva_calc` con las dependencias instaladas y Node.js disponible para comprobar JavaScript.

## Tecnologías

- **Python** como lenguaje principal.
- **Flask** para las rutas, vistas y API.
- **SymPy** para operaciones simbólicas y derivadas.
- **NumPy** para cálculos numéricos.
- HTML, CSS y JavaScript para la interfaz.

## Estructura del proyecto

```text
calculadora-mnu/
├── README.md
├── render.yaml
└── nueva_calc/
    ├── app.py
    ├── requirements.txt
    ├── metodos/
    │   ├── aproximacion.py
    │   ├── interpolacion.py
    │   ├── lineales.py
    │   ├── proyecciones.py
    │   └── ...
    ├── templates/
    └── static/
        ├── css/
        └── js/
```

## Ejecución local

Se recomienda Python 3.10 o superior.

1. Clona el repositorio:

   ```bash
   git clone https://github.com/santiagobeltranm24/calculadora-mnu.git
   cd calculadora-mnu/nueva_calc
   ```

2. (Opcional, recomendado) Crea y activa un entorno virtual:

   **Windows**
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **Linux / macOS**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Inicia la aplicación:

   ```bash
   python app.py
   ```

5. Abre [http://127.0.0.1:5000](http://127.0.0.1:5000) en tu navegador.

## Despliegue

La aplicación utiliza Flask y tiene endpoints de API en el servidor, por lo que **GitHub Pages no puede ejecutarla directamente** (Pages solo aloja sitios estáticos).

El repositorio incluye una configuración `render.yaml` para desplegarla como servicio web en [Render](https://render.com/):

1. Inicia sesión en Render y conecta tu cuenta de GitHub.
2. Selecciona **New → Blueprint** y elige este repositorio.
3. Render detectará `render.yaml`; revisa la configuración y crea el servicio.
4. Cuando termine el despliegue, Render proporcionará una URL pública en Render.

El plan gratuito de Render puede suspender el servicio tras un periodo sin actividad; la primera visita posterior puede tardar unos segundos.

## Notas

- Los métodos se ejecutan en el backend de Python; no basta con publicar los archivos HTML en un hosting estático.
- Los ejemplos y valores iniciales sirven como punto de partida para probar cada método.
- Este proyecto tiene fines educativos y de apoyo al aprendizaje de métodos numéricos.

## Autor

Proyecto académico desarrollado por **Santiago Beltrán**.

## Optimización de series de tiempo

En **Series de tiempo**, puedes elegir el promedio móvil (k) o el suavizamiento exponencial (α).

- **Manual:** escribes k o α y calculas el pronóstico.
- **Buscar mejor parámetro automáticamente:** compara k enteros válidos o α desde 0.05 hasta 1.00 en pasos de 0.05.
- **Criterio:** selecciona menor MAD, menor MSE o menor MAPE. MAPE requiere valores observados distintos de cero.
- **Comparación justa:** todos los candidatos se evalúan en los mismos periodos históricos finales (aproximadamente 40%, mínimo dos). Los pronósticos de cada periodo usan solo observaciones anteriores.
- **Resultados:** parámetro elegido, tabla comparativa, indicadores y coeficiente de correlación de Pearson r entre valores reales y pronosticados.
- **Interpretación:** r no es un error ni sustituye MAD/MSE/MAPE. La comparación sobre datos históricos no prueba que un parámetro sea el mejor con datos futuros.

### Buscar la mejor r

En [Series de tiempo](https://calculadora-mnu-vx9l.onrender.com/hito4/series-de-tiempo) introduce al menos cinco observaciones consecutivas y pulsa **Buscar la mejor r**. Este botón compara ambos métodos con los datos de la tabla y deja intacta la selección manual o automática.

Se compara el coeficiente de Pearson entre valores reales y pronósticos de un paso, siempre para los mismos periodos finales. Se toman el 40 % de los datos, redondeado hacia arriba, con un mínimo de tres pares. Con dos pares variables el valor absoluto de r siempre vale 1. Cada pronóstico usa únicamente el pasado. El del siguiente periodo se muestra fuera de la evaluación.

Se prueban todos los k enteros desde 2 hasta el número de observaciones previas a la evaluación y los 20 valores de α de 0.05 a 1.00 en incrementos de 0.05. La tabla se ordena por r con signo. La cifra más próxima a +1 encabeza la comparación. Una r negativa indica movimiento inverso. Se marcan los empates con una tolerancia absoluta de 10⁻¹² y se explica la primera opción. Las correlaciones indefinidas por falta de variación quedan fuera de la selección.

Con el ejemplo de ocho periodos se evalúan los periodos 5 a 8. El promedio móvil de tres periodos ofrece la mayor r (0.8900594424) y un MAD de 12.25. El suavizamiento con α = 1 obtiene el menor MAD (7.5). La correlación mide asociación lineal y puede seguir siendo alta aunque los pronósticos se desvíen sistemáticamente. Al pulsar **Calcular con…** se vuelve al cálculo manual, que presenta sus métricas para todos los periodos con pronóstico disponible.

El PDF de la comparación incluye la tabla de candidatos, la sustitución de la fórmula de Pearson y las gráficas. La comparación es descriptiva y puede variar con nuevos datos. Véanse la [definición de Pearson y los casos degenerados](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html) y la [evaluación de pronósticos con origen móvil](https://otexts.com/fpp3/toolbox.html).
