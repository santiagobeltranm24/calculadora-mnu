import unittest
from app import app, RAICES, SISTEMAS, GENERICOS
from metodos import integracion, diferenciacion, proyecciones, redondeo, lineales, reportes
from metodos.nucleo import parsear


class Auditoria(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_catalogo(self):
        for slug, config in {**RAICES, **SISTEMAS, **GENERICOS}.items():
            self.assertEqual(self.client.get(f"/hito{config['hito']}/{slug}").status_code,200,slug)

    def test_referencia_cero(self):
        r = dict(integracion.trapecio(dict(f="x",a=-1,b=1,n=2))["resultados"])
        self.assertEqual(r["Error absoluto"],"0")
        self.assertEqual(r["Error relativo"],"No definido")

    def test_cotas(self):
        for regla,n,k in [(integracion.trapecio,4,2),(integracion.simpson,4,4),(integracion.simpson38,6,4)]:
            r = dict(regla(dict(f=f"x^{k}",a=1,b=0,n=n))["resultados"])
            self.assertAlmostEqual(float(r["Cota de truncamiento"]),float(r["Error absoluto"]),12)

    def test_referencia_numerica(self):
        r = dict(integracion.trapecio(dict(f="exp(sin(x))",a=-1,b=1,n=2))["resultados"])
        self.assertAlmostEqual(float(r["Referencia numérica aproximada"]),2.283194520910578)

    def test_discontinuidades(self):
        for f in ("1/(x-0.3)","x/x","log(x)"):
            with self.assertRaises(ValueError):
                integracion.trapecio(dict(f=f,a=-1,b=1,n=3))

    def test_esquina(self):
        r = diferenciacion.resolver(dict(f="abs(x)",x=0,h=.01))
        self.assertIn("bilateral",r["aviso"])
        self.assertEqual(len(r["secantes"]),3)

    def test_errores(self):
        self.assertEqual(redondeo.comparar_valores(2,2)["cifras"],"Exacto")
        self.assertIsNone(redondeo.comparar_valores(0,2)["er"])
        self.assertAlmostEqual(redondeo.error_en_funcion("x^2",2,2.1)["ea_estimado"],.4)

    def test_analizador(self):
        for f in ["x.__class__","open(1)","x[0]","10**10000","1e999","lambda: x","(10**50)**50"]:
            with self.assertRaises(ValueError):
                parsear(f)

    def test_raices(self):
        for slug in ["newton","newton-segundo-orden"]:
            r=self.client.post("/api/raices/"+slug,json=dict(f="x^2",x0=0)).get_json()
            self.assertTrue(r["convergio"])
            self.assertTrue(r["graficas"])
        self.assertEqual(self.client.post("/api/raices/newton-segundo-orden",json=dict(f="x^2+1",x0=0)).status_code,400)
        self.assertEqual(self.client.post("/api/raices/newton",json=dict(f="x",x0=1,iter_max=501)).status_code,400)

    def test_matrices(self):
        for metodo in (lineales.gauss_pivoteo,lineales.gauss_jordan_pivoteo):
            self.assertEqual(metodo([[0,1],[1,0]],[2,3])["solucion"],[3,2])
            with self.assertRaises(ValueError):
                metodo([[1,2],[2,4]],[3,6])

    def test_proyecciones(self):
        for metodo,ys,esperado in [(proyecciones.lineal,[3,5,7],9),(proyecciones.exponencial,[2,4,8],16),
                                   (proyecciones.potencial,[1,4,9],16),(proyecciones.cuadratica,[2,5,10],17)]:
            r=metodo(dict(puntos=list(zip([1,2,3],ys)),x_proyectar=4))
            self.assertAlmostEqual(float(r["resultados"][-1][1]),esperado)
            self.assertIn("RMSE",str(r["pasos"]))

    def test_series(self):
        r=proyecciones.series_tiempo(dict(puntos=[[1],[3],[0],[6]],parametro=2))
        d=dict(r["resultados"])
        self.assertAlmostEqual(float(d["MAD"]),3.25)
        self.assertAlmostEqual(float(d["MAPE (%)"]),75)
        self.assertEqual(r["tablas"][1]["filas"][-1][0],"5")

    def test_pdf(self):
        self.assertEqual(reportes._texto("Π …"),"prod ...")
        self.assertEqual(reportes._texto("ū v̄ v̂"),"u_media v_media v_estimado")
        self.assertNotIn("?",reportes._texto("∫ x⁴ → Σ ₙ"))
        self.assertTrue(reportes.generar({"tablas":[{"columnas":["i"],"filas":[[i] for i in range(230)]}]}).read().startswith(b"%PDF"))
