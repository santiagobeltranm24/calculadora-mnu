"""Comparación descriptiva de pronósticos a un paso."""
import math
import statistics
import unittest

from app import app
from metodos.proyecciones import _pearson, _pronosticar_serie


class ComparacionSeries(unittest.TestCase):
    ejemplo = [120, 132, 128, 141, 150, 147, 158, 165]
    url = "/api/generico/series-de-tiempo"

    def setUp(self):
        self.client = app.test_client()

    def comparar(self, serie, status=200):
        r = self.client.post(self.url, json={"puntos": [[v] for v in serie], "comparar_r": True})
        self.assertEqual(r.status_code, status, r.get_json().get("mensaje"))
        return r.get_json()

    def test_ejemplo_y_operaciones(self):
        r = self.comparar(self.ejemplo)
        resumen = r["comparacion_r"]
        self.assertEqual((resumen["inicio"], resumen["fin"], resumen["cantidad"]), (5, 8, 23))
        mejor = resumen["mejor"]
        self.assertEqual((mejor["metodo"], mejor["parametro"]), ("promedio-movil", 3))
        self.assertAlmostEqual(mejor["r"], 169 / math.sqrt(198 * (2185/12)))
        self.assertAlmostEqual(mejor["siguiente"], 470 / 3)
        self.assertAlmostEqual(mejor["MAD"], 12.25)
        self.assertEqual(resumen["menor_mad"]["etiqueta"], "α = 1")
        self.assertEqual(resumen["menor_mad"]["MAD"], 7.5)
        self.assertEqual(len(r["graficas"]), 2)
        self.assertEqual(r["tablas"][1]["filas"][-1][5], "169")
        self.assertIn("F(5)", str(r["pasos"]))
        self.assertEqual(len(r["graficas"][0]["series"][0]["puntos"]), 4)

    def test_r_contra_biblioteca_estandar_y_ventana_comun(self):
        serie = [8, 15, 18, 11, 13, 17, 10, 19, 15, 25, 31, 14]
        r = self.comparar(serie)
        correlaciones = []
        for fila in r["tablas"][0]["filas"]:
            simbolo, valor = fila[0].split(" = ")
            if simbolo == "k":
                k = int(valor)
                pronos = [statistics.mean(serie[t-k:t]) for t in range(7, 12)]
            else:
                alfa = float(valor)
                pronos = [serie[0]]
                for y in serie[1:-1]:
                    pronos.append(alfa*y + (1-alfa)*pronos[-1])
                pronos = pronos[-5:]
            esperado = statistics.correlation(serie[-5:], pronos)
            self.assertAlmostEqual(float(fila[1]), esperado, places=9)
            correlaciones.append(esperado)
        self.assertEqual(correlaciones, sorted(correlaciones, reverse=True))
        self.assertEqual(len(correlaciones), 26)

    def test_sin_futuro(self):
        for metodo, valor in (("promedio-movil", 3), ("suavizamiento", .35)):
            original = _pronosticar_serie(self.ejemplo, metodo, valor)
            variante = _pronosticar_serie(self.ejemplo[:-1] + [320], metodo, valor)
            self.assertEqual(original[0], variante[0])
            self.assertNotEqual(original[1], variante[1])

    def test_no_se_maximiza_el_valor_absoluto(self):
        r = self.comparar([1, 1, 2, 2, 1, 1])
        valores = [float(f[1]) for f in r["tablas"][0]["filas"] if f[1] != "Indefinido"]
        self.assertAlmostEqual(min(valores), -1)
        self.assertAlmostEqual(max(valores), .5)
        self.assertAlmostEqual(r["comparacion_r"]["mejor"]["r"], max(valores))

    def test_empates_y_asociacion_inversa(self):
        r = self.comparar([1, 1, 1, 2, 1])
        self.assertAlmostEqual(r["comparacion_r"]["mejor"]["r"], -.5)
        self.assertIn("empatan", r["aviso"])
        self.assertIn("positiva", r["aviso"])

    def test_constantes_y_ceros(self):
        for v in (0, .1, 17):
            r = self.comparar([v] * 8)
            self.assertIsNone(r["comparacion_r"]["mejor"])
            self.assertIn("constantes", r["aviso"])
            self.assertTrue(r["graficas"])
            self.assertTrue(all(f[1] == "Indefinido" for f in r["tablas"][0]["filas"]))
        r = self.comparar([1, 2, 3, 4, 0, 0, 0, 0])
        self.assertTrue(all(f[4] == "Indefinido" for f in r["tablas"][0]["filas"]))

    def test_escala_y_pares(self):
        self.assertIsNone(_pearson([1], [2]))
        self.assertIsNone(_pearson([1, 1, 1], [4, 5, 6]))
        self.assertAlmostEqual(_pearson([1e-14, 2e-14, 3e-14], [3, 2, 1]), -1)
        self.assertAlmostEqual(_pearson([1e100, 2e100, 3e100], [1e100, 2e100, 3e100]), 1)

    def test_minimo_y_orden(self):
        for invalida in ([1, 2, 3, 4], [2, 3, "", 6, 1, 8], [1, 2, 3, 4, "nan"]):
            self.assertFalse(self.comparar(invalida, 400)["ok"])
        r = self.comparar([1, 2, 3, 4, 5])
        self.assertEqual(r["comparacion_r"]["inicio"], 3)
        self.assertIn("3 pares", r["aviso"])

    def test_seleccion_por_error_sigue_separada(self):
        datos = {"puntos": [[v] for v in self.ejemplo], "optimizar": True}
        for criterio in ("MAD", "MSE", "MAPE"):
            r = self.client.post(self.url, json={**datos, "criterio": criterio}).get_json()
            self.assertTrue(r["ok"])
            self.assertNotIn("comparacion_r", r)
            self.assertIn("Mejor parámetro por " + criterio, dict(r["resultados"]))
        self.assertEqual(self.client.post(self.url, json={**datos, "criterio": "r"}).status_code, 400)

    def test_pdf_y_pagina(self):
        html = self.client.get("/hito4/series-de-tiempo").get_data(as_text=True)
        self.assertIn("Buscar la mejor r", html)
        self.assertIn("js/series.js", html)
        r = self.comparar(self.ejemplo)
        pdf = self.client.post("/api/exportar-pdf", json={**r, "titulo":"Mejor r"})
        self.assertEqual(pdf.status_code, 200)
        self.assertTrue(pdf.data.startswith(b"%PDF"))
