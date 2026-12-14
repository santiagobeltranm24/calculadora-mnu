"""Contratos específicos de las seis calculadoras de integración."""
from fractions import Fraction
import math
import unittest

from app import app


# slug, nombre, pesos locales, orden global, divisor del error compuesto
REGLAS = [
    ("trapecio", "Trapecio", [1, 1], 2, 12),
    ("simpson-13", "Simpson 1/3", [1, 4, 1], 4, 180),
    ("simpson-38", "Simpson 3/8", [1, 3, 3, 1], 4, 80),
]


class Integracion(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def calcular(self, slug, f="x^2", a=0, b=1, estado=200, **extra):
        datos = dict(f=f, a=a, b=b, **extra)
        r = self.client.post("/api/generico/" + slug, json=datos)
        self.assertEqual(r.status_code, estado, (slug, datos, r.json.get("mensaje")))
        self.assertEqual(r.json["ok"], estado == 200)
        return r.json

    def test_vistas_independientes(self):
        for p, (slug, nombre, *_) in enumerate(REGLAS, 1):
            for variante in ("simple", "compuesto"):
                pagina = self.client.get(f"/hito4/{slug}-{variante}").get_data(as_text=True)
                self.assertIn(f"<h1>{nombre} {variante}</h1>", pagina)
                self.assertIn(f'href="/hito4/{slug}-simple"', pagina)
                self.assertIn(f'href="/hito4/{slug}-compuesto"', pagina)
                self.assertEqual('name="n"' in pagina, variante == "compuesto")
                if variante == "compuesto":
                    self.assertIn(f'min="{2*p}" max="{200-200%p}" step="{p}"', pagina)
            anterior = self.client.get("/hito4/" + slug).get_data(as_text=True)
            self.assertIn(f"<h1>{nombre} simple</h1>", anterior)

    def test_subintervalos_sin_mezclar_variantes(self):
        for p, (slug, *_) in enumerate(REGLAS, 1):
            self.calcular(slug+"-simple", n=2*p, estado=400)
            self.calcular(slug+"-compuesto", estado=400)
            for n in (0, -p, p, 2*p+0.5, "", "NaN", "Infinity", True, 201, 2*p+1 if p > 1 else None):
                self.calcular(slug+"-compuesto", n=n, estado=400)
            n = 200-200%p
            r = self.calcular(slug+"-compuesto", n=n)
            self.assertEqual(len(r["nodos"]), n+1)
            self.assertEqual(len(r["tablas"][1]["filas"]), n//p)

    def test_pesos_cotas_y_signos(self):
        for p, (slug, nombre, pesos, k, divisor) in enumerate(REGLAS, 1):
            for variante, grupos in [("simple", 1), ("compuesto", 2), ("compuesto", 3)]:
                n = p*grupos
                opciones = {} if grupos == 1 else {"n": n}
                for a, b in [(0, 1), (1, 0)]:
                    with self.subTest(slug=slug, variante=variante, n=n, a=a):
                        r = self.calcular(slug+"-"+variante, f=f"x^{k}", a=a, b=b, **opciones)
                        valores = dict(r["resultados"])
                        self.assertEqual(valores["Método"], nombre+" "+variante)
                        self.assertEqual(int(valores["Subintervalos"]), n)
                        limite = Fraction(math.factorial(k), divisor*n**k)
                        real = Fraction(b-a, k+1)
                        estimado = float(real+(b-a)*limite)
                        self.assertAlmostEqual(float(valores["Integral aproximada"]), estimado, 11)
                        self.assertAlmostEqual(float(valores["Cota de truncamiento"]), float(limite), 11)
                        self.assertEqual(Fraction(valores["Integral exacta"]), real)
                        self.assertAlmostEqual(float(valores["Error absoluto"]), float(limite), 11)
                        filas = r["tablas"][0]["filas"]
                        self.assertEqual([fila[3] for fila in filas],
                                         [1]+(pesos[1:-1]+[2])*(grupos-1)+pesos[1:])
                        self.assertEqual(r["graficas"][0]["series"][-1]["puntos"], r["nodos"])
                        self.assertIn(valores["Método"], r["graficas"][0]["titulo"])
                        self.assertEqual(len(r["tablas"]), 1 if grupos == 1 else 2)
                        if grupos > 1:
                            parciales = r["tablas"][1]["filas"]
                            self.assertEqual(len(parciales), grupos)
                            self.assertAlmostEqual(sum(float(g[-1]) for g in parciales), estimado, 11)
                            self.assertIn("compuesta", r["pasos"][-1]["titulo"])
                            self.assertIn("|b-a|", r["pasos"][-1]["latex"])
                        else:
                            self.assertIn("simple", r["pasos"][-1]["titulo"])
                            self.assertNotIn("|b-a|", r["pasos"][-1]["latex"])
                            self.assertIn(("O(h³)" if p == 1 else "O(h⁵)"), r["info"])

    def test_ceros_y_dominio(self):
        for p, (slug, *_) in enumerate(REGLAS, 1):
            for variante, opciones in [("simple", {}), ("compuesto", {"n":2*p})]:
                ruta = slug+"-"+variante
                self.calcular(ruta, f="1/(x-0.3)", estado=400, **opciones)
                self.calcular(ruta, f="x/x", estado=400, **opciones)
                for a,b in [(-1,1),(2,2)]:
                    r = self.calcular(ruta, f="x", a=a, b=b, **opciones)
                    d = dict(r["resultados"])
                    self.assertEqual(d["Integral exacta"], "0")
                    self.assertEqual(d["Error relativo"], "No definido")
                    self.assertEqual(d["Error porcentual (%)"], "No definido")
                r = self.calcular(ruta, f="sqrt(x)", **opciones)
                self.assertNotIn("Cota de truncamiento", dict(r["resultados"]))
                self.assertIsNone(r["pasos"][-1]["latex"])

    def test_compatibilidad(self):
        for p, (slug, *_) in enumerate(REGLAS, 1):
            for n, variante in [(p, "simple"), (2*p, "compuesto")]:
                anterior = self.calcular(slug, f="x^3+2", n=n)
                nueva = self.calcular(slug+"-"+variante, f="x^3+2", n=n)
                self.assertEqual(anterior["resultados"], nueva["resultados"])
                self.assertEqual(anterior["tablas"], nueva["tablas"])
