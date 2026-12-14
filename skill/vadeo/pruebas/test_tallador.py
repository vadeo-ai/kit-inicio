"""Pruebas del tallador: casos ya tallados a mano con el modelo vigente deben dar igual."""
import json, os, sys, unittest
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "sizing"))
from inventario import inventariar  # noqa: E402
from tallar import tallar, servicios_por_operaciones, talla_de  # noqa: E402

C = os.path.join(AQUI, "casos")
cargar = lambda n: json.load(open(os.path.join(C, n), encoding="utf-8"))


class Escaleras(unittest.TestCase):
    def test_operaciones(self):
        self.assertEqual([servicios_por_operaciones(n) for n in (1, 14, 15, 26, 27, 38, 39)], [1, 1, 2, 2, 3, 3, 4])

    def test_tallas_d326(self):
        self.assertEqual([talla_de(n) for n in (1, 2, 3, 4, 6, 7, 10, 11)], ["XS", "S", "S", "M", "M", "L", "L", "XL"])


class Casos(unittest.TestCase):
    def test_presupuesto_es_4_M(self):
        t = tallar(cargar("presupuesto-inventario.json"), cargar("presupuesto-agrupacion.json"))
        self.assertEqual((t["total_servicios"], t["talla"]), (4, "M"))
        self.assertFalse(t["sube_por_sensibles"])  # sensibles solo sube XS
        self.assertEqual(t["avisos"], [])

    def test_nomina_13_rutas_9_operaciones_1_servicio(self):
        inv = inventariar(os.path.join(C, "nomina-app"))
        self.assertEqual(inv["totales"]["cuenta"], 9)
        self.assertEqual(inv["totales"]["salida"], 3)
        t = tallar(inv, cargar("nomina-agrupacion.json"))
        self.assertEqual((t["total_servicios"], t["talla_base"]), (1, "XS"))
        self.assertEqual(t["talla"], "S")  # nómina = dato altamente sensible (D-279)

    def test_certificados_emision_y_verificacion_publica_2_S(self):
        inv = inventariar(os.path.join(C, "certificados-app"))
        t = tallar(inv, cargar("certificados-agrupacion.json"))
        self.assertEqual((t["total_servicios"], t["talla"]), (2, "S"))
        self.assertEqual(t["confianza"], "estimado")

    def test_sin_agrupacion_un_servicio_por_dominio_y_avisa_1_operacion(self):
        inv = inventariar(os.path.join(C, "nomina-app"))
        t = tallar(inv, {})
        self.assertEqual(t["total_servicios"], 4)
        self.assertTrue(any("1 operación" in a for a in t["avisos"]))

    def test_operacion_suelta_se_avisa(self):
        t = tallar(cargar("presupuesto-inventario.json"), {"servicios": [{"nombre": "x", "dominios": ["nomina"]}]})
        self.assertTrue(any("no quedó en ningún servicio" in a for a in t["avisos"]))

    def test_personal_va_a_catalogo(self):
        t = tallar(inventariar(os.path.join(C, "nomina-app")), {"personal": True})
        self.assertIn("catálogo directo", t["talla"])


if __name__ == "__main__":
    unittest.main()
