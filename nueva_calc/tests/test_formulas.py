"""Ejercicios analíticos y contrastes independientes por familia del catálogo."""
import math
import unittest
from fractions import Fraction
from random import Random

import numpy as np

from app import app, RAICES, SISTEMAS


class AuditoriaFormulas(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def calcular(self, ruta, **datos):
        r = self.client.post("/api/" + ruta, json=datos)
        self.assertEqual(r.status_code, 200, (ruta, datos, r.get_json()))
        self.assertTrue(r.json["ok"])
        return r.json

    def rechazar(self, ruta, **datos):
        r = self.client.post("/api/" + ruta, json=datos)
        self.assertEqual(r.status_code, 400, (ruta, datos))
        self.assertFalse(r.json["ok"])

    def test_bases_y_errores(self):
        for n, base, esperado in [(0, 2, "0"), (-255, 16, "-FF"), (47, 2, "101111")]:
            self.assertEqual(self.calcular("base", numero=n, base=base)["convertido"], esperado)
        self.rechazar("base", numero=2.7, base=2)
        self.rechazar("base", numero=9, base=3.2)
        for real, aprox, ea, er, cifras in [
            ("1", "0.995", .005, .005, 2), ("-100", "-95", 5, .05, 1),
            ("2", "1.989", .011, .0055, 1), ("1", "0.999999999999999999", 1e-18, 1e-18, 17)]:
            r = self.calcular("comparar", real=real, aprox=aprox)
            self.assertEqual((r["ea"],r["er"],r["cifras"]), (ea,er,cifras))
            self.assertTrue(math.isclose(r["ep"],100*er))
        r = self.calcular("error-funcion", f="x^2", real=2, aprox=2.1)
        self.assertAlmostEqual(r["ea"], .41)
        self.assertAlmostEqual(r["ea_estimado"], .4)
        self.rechazar("error-funcion", f="abs(x)", real=0, aprox=.2)

    def test_redondeo_truncamiento(self):
        ruta = "generico/redondeo-truncamiento"
        for x,k,tipo,red,trun in [("-3.145",2,"decimales",-3.15,-3.14),
                                  (".009995",3,"cifras",.01,.00999),("0",2,"cifras",0,0)]:
            r = self.calcular(ruta, numero=x, cantidad=k, tipo=tipo)
            self.assertEqual([float(d[1]) for d in r["resultados"][1:]], [red,trun])
            if not red:
                self.assertEqual(r["tablas"][0]["filas"][0][-2:], [None,None])
        self.rechazar(ruta, numero=2.8, cantidad=1.2)

    def test_taylor(self):
        ruta = "generico/taylor"
        r = self.calcular(ruta, f="exp(x)", a=0, n=4, x=1)
        d = dict(r["resultados"])
        self.assertAlmostEqual(float(d["P_4(x) aproximado"]),65/24)
        self.assertAlmostEqual(float(d["error relativo"]),1-65/(24*math.e))
        self.assertAlmostEqual(float(d["error porcentual (%)"]),100*float(d["error relativo"]))
        self.assertAlmostEqual(r["graficas"][0]["series"][-1]["puntos"][0][1],65/24,14)
        self.rechazar(ruta, f="abs(x)", a=0, n=1, x=1)
        self.rechazar(ruta, f="x/x", a=0, n=1, x=1)

    def test_seis_raices_y_residuos(self):
        datos = {"biseccion":dict(a=1,b=2), "falsa-posicion":dict(a=1,b=2),
                 "newton":dict(x0=1.5), "newton-segundo-orden":dict(x0=1.5),
                 "secante":dict(x0=1,x1=2), "punto-fijo":dict(g="(x+2/x)/2",x0=1)}
        self.assertEqual(set(datos),set(RAICES))
        for slug,d in datos.items():
            if "g" not in d:
                d["f"]="x^2-2"
            r=self.calcular("raices/"+slug,**d,tol=1e-10,iter_max=70)
            self.assertTrue(r["convergio"],slug)
            self.assertAlmostEqual(r["raiz"],math.sqrt(2),9)
            x=r["raiz"]
            residuo=abs((x+2/x)/2-x) if "g" in d else abs(x*x-2)
            self.assertAlmostEqual(r["residuo"],residuo,13)
            self.assertTrue(r["graficas"])
            self.assertEqual(r["iteraciones"],len(r["tabla"]))

    def test_raices_y_falsos_positivos(self):
        for slug in ("biseccion","falsa-posicion"):
            for f in ("1/(x-0.3)", "(x-0.3)^2/(x-0.3)", "1e-200*(x+1)"):
                self.rechazar("raices/"+slug, f=f, a=0, b=1)
        for slug in ("newton","newton-segundo-orden"):
            d=self.calcular("raices/"+slug, f="x-2", x0=0, iter_max=1)
            self.assertTrue(d["convergio"])
            self.assertEqual(d["residuo"],0)
        r=self.calcular("raices/falsa-posicion",f="x^50-1",a=0,b=2,iter_max=8)
        self.assertFalse(r["convergio"])
        self.assertEqual(r["residuo"],1)
        self.rechazar("raices/punto-fijo", g="x+1e-6", x0=0, tol=.01)
        self.rechazar("raices/newton", f="x/x-1", x0=0)
        self.rechazar("raices/newton", f="x^2+1", x0=0)

    def test_derivadas_en_ramas_de_valor_absoluto(self):
        for slug in ("newton","newton-segundo-orden"):
            self.rechazar("raices/"+slug, f="abs(x)+2*x-1", x0=0)
            r=self.calcular("raices/"+slug, f="abs(x)-2", x0=-1)
            self.assertTrue(r["convergio"])
            self.assertEqual(r["raiz"], -2)
        r=self.calcular("generico/taylor",f="abs(x)",a=-1,n=3,x=-2)
        self.assertEqual(float(dict(r["resultados"])["P_3(x) aproximado"]),2)

    def test_sistemas_con_solucion_conocida(self):
        rng=Random(20261214)
        for n in range(2,7):
            a=np.array([[rng.randint(-4,4) for _ in range(n)] for _ in range(n)])
            for i in range(n):
                a[i,i]=sum(abs(a[i]))+5
            b=np.array([rng.randint(-20,20) for _ in range(n)])
            referencia=np.linalg.solve(a,b)
            for metodo in SISTEMAS:
                r=self.calcular("sistemas/"+metodo,A=a.tolist(),b=b.tolist(),tol=1e-9,iter_max=150)
                np.testing.assert_allclose(r["solucion"],referencia,rtol=0,atol=1e-9)
                self.assertLessEqual(r["residuo"],1e-9)
                self.assertTrue(r.get("convergio",True))

    def test_sistemas_singularidad_y_escala(self):
        for metodo in SISTEMAS:
            self.rechazar("sistemas/"+metodo,A=[[1,2],[2,4]],b=[0,0])
        for metodo in ("gauss","gauss-jordan"):
            r=self.calcular("sistemas/"+metodo,A=[[1,1e13],[0,1]],b=[1,0])
            self.assertEqual(r["solucion"],[1,0])
            self.assertIn("condicionada",r["aviso"])
        for metodo in ("jacobi","gauss-seidel"):
            r=self.calcular("sistemas/"+metodo,A=[[1e9,2e9],[2e9,1e9]],b=[1,1],tol=.001,iter_max=1)
            self.assertFalse(r["convergio"])

    def test_sistema_no_lineal(self):
        r=self.calcular("no-lineales/newton", f1="x^2+y^2-5", f2="x-y-1",x0=1.9,y0=1.1,tol=1e-10)
        self.assertTrue(r["convergio"])
        np.testing.assert_allclose(r["solucion"],[2,1],atol=1e-9)
        self.assertLessEqual(r["residuo"],1e-10)
        s=self.calcular("no-lineales/newton",f1="x+y-1",f2="2*x+2*y-3",x0=0,y0=0)
        self.assertFalse(s["convergio"])

    def test_interpoladores(self):
        r=self.calcular("generico/interpolacion-lineal",puntos=[[1,1],[2,4],[3,9]],x=2.5)
        self.assertEqual(float(dict(r["resultados"])["y interpolado"]),6.5)
        for metodo in ("newton-adelante","lagrange","diferencias-divididas"):
            for nodos in ([0,1,2,3],[-3,-1,1,3]):
                puntos=[[t,t**3-2*t+1] for t in nodos]
                for x in (0,.75,1,2.5):
                    r=self.calcular("generico/"+metodo,puntos=puntos,x=x)
                    y=float(dict(r["resultados"])["P(x) interpolado"])
                    self.assertAlmostEqual(y,x**3-2*x+1,11)
                    self.assertEqual(r["graficas"][0]["series"][-1]["puntos"][0][1],y)
            self.rechazar("generico/"+metodo,puntos=[[1,2],[1,5]],x=1)
        self.rechazar("generico/newton-adelante",puntos=[[0,0],[1e-10,1],[3e-10,9]],x=3e-10)

    def test_polinomios_desarrollados(self):
        for slug in ("lagrange", "diferencias-divididas"):
            for x0, esperado in [(0, "1·x^2 + 1"), (10**9, "1·x^2 - 2000000000·x + 1000000000000000001")]:
                r = self.calcular("generico/"+slug, puntos=[[x0+i,i*i+1] for i in range(4)], x=x0+1.5)
                self.assertEqual(r["pasos"][-1]["detalle"], "P(x) = " + esperado)
                self.assertEqual(float(dict(r["resultados"])["P(x) interpolado"]), 3.25)

    def test_regresion_estable(self):
        casos=[("cuadratica",[[10**9+i,1+i*i] for i in range(4)],10**9+4,17),
               ("exponencial",[[2020,1],[2021,2],[2022,4]],2023,8),
               ("potencial",[[1,3],[2,12],[3,27]],4,48),
               ("lineal",[[1e-14,1],[2e-14,2],[3e-14,3]],4e-14,4)]
        for nombre,puntos,x,esperado in casos:
            r=self.calcular("generico/regresion-"+nombre,puntos=puntos,x_proyectar=x)
            self.assertAlmostEqual(float(r["resultados"][-1][1]),esperado,9)
            self.assertAlmostEqual(float(dict(r["resultados"])["coeficiente de determinación R²"]),1)
            self.assertAlmostEqual(r["graficas"][0]["series"][-1]["puntos"][0][1],esperado,9)
        self.rechazar("generico/regresion-lineal", puntos=[[.1,1],[.1,2],[.1,3]])
        r=self.calcular("generico/regresion-lineal",puntos=[[10**16,1],[10**16+2,3]],x_proyectar=10**16+4)
        self.assertAlmostEqual(float(r["resultados"][-1][1]),5)
        r=self.calcular("generico/regresion-lineal",puntos=[[1,.1],[2,.1],[3,.1]])
        self.assertEqual(dict(r["resultados"])["coeficiente de determinación R²"],"indefinido")

    def test_diferencias_y_errores(self):
        ruta="generico/diferenciacion-numerica"
        r=self.calcular(ruta,f="x^3",x=2,h=.25)
        for fila,d in zip(r["tablas"][0]["filas"],[13.5625,10.5625,12.0625]):
            ea=abs(12-d)
            np.testing.assert_allclose(list(map(float,fila[1:5])),[d,ea,ea/12,100*ea/12],rtol=1e-10)
        r=self.calcular(ruta,f="x/x",x=1,h=1)
        self.assertEqual([f[0] for f in r["tablas"][0]["filas"]],["Progresiva"])
        r=self.calcular(ruta,f="x^2",x=0,h=.1)
        self.assertEqual(r["tablas"][0]["filas"][2][2:5],["0","—","—"])

    def test_cuadratura_simple_y_compuesta(self):
        for slug,base,orden,divisor in [("trapecio",1,2,12),("simpson-13",2,4,180),("simpson-38",3,4,80)]:
            for n in (base,base*2,base*4):
                for a,b in ((0,1),(1,0)):
                    r=self.calcular("generico/"+slug,f=f"x^{orden}",a=a,b=b,n=n)
                    d=dict(r["resultados"])
                    cota=Fraction(math.factorial(orden),divisor*n**orden)
                    ref=Fraction(1,orden+1)
                    self.assertEqual(Fraction(d["Integral exacta"]),(b-a)*ref)
                    self.assertAlmostEqual(float(d["Integral aproximada"]),(b-a)*float(ref+cota),11)
                    self.assertAlmostEqual(float(d["Cota de truncamiento"]),float(cota),11)
                    self.assertAlmostEqual(float(d["Error relativo"]),float(cota/ref),10)
                    self.assertAlmostEqual(float(d["Error porcentual (%)"]),100*float(cota/ref),9)
