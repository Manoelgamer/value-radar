"""Testes unitários do motor de valuation e consenso."""
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

import consensus  # noqa: E402
import diagnostics  # noqa: E402
import valuation  # noqa: E402


class ValueTests(unittest.TestCase):
    def test_graham_number(self):
        self.assertEqual(valuation.graham_number(4, 30), round((22.5 * 4 * 30) ** 0.5, 2))
        self.assertIsNone(valuation.graham_number(-1, 30))
        self.assertIsNone(valuation.graham_number(4, 0))

    def test_gordon(self):
        self.assertEqual(valuation.gordon(3, 0.10, 0.04), 50.0)
        self.assertIsNone(valuation.gordon(3, 0.04, 0.04))
        self.assertIsNone(valuation.gordon(0, 0.10, 0.04))

    def test_fair_band(self):
        band = valuation.fair_band([
            {"method": "graham", "value": 40, "weight": 1},
            {"method": "ddm", "value": 60, "weight": 1},
            {"method": "invalid", "value": 0, "weight": 1},
        ])
        self.assertEqual(band["base"], 50.0)
        self.assertEqual(band["low"], 42.5)
        self.assertEqual(len(band["methods"]), 2)

    def test_consensus_usa_mediana_e_ultima_revisao(self):
        today = date(2026, 11, 25)
        targets = [
            {"house": "BTG", "target": 45, "publishedAt": "2026-11-20", "recommendation": "Compra"},
            {"house": "BTG", "target": 40, "publishedAt": "2026-10-01", "recommendation": "Compra"},
            {"house": "XP", "target": 42, "publishedAt": "2026-11-18", "recommendation": "Neutro"},
            {"house": "Itaú", "target": 120, "publishedAt": "2026-11-01", "recommendation": "Compra"},
        ]
        result = consensus.aggregate(targets, 38.0, today=today)
        self.assertEqual(result["count"], 3)
        self.assertEqual(result["median"], 45.0)
        self.assertEqual(result["houses"], ["btg", "xp", "itaú"])
        self.assertEqual(result["label"], "opiniões divergentes")  # CV alto por causa do alvo 120
        self.assertAlmostEqual(result["upsidePct"], round((45 / 38 - 1) * 100, 2))

    def test_diagnostico_banco_com_qualidade_piorando(self):
        current = {
            "revenueGrowth": 2.2, "loanGrowth": 2.2,
            "npl90": 6.08, "coverage": 138,
            "costOfCredit": 7.14, "nimReported": 8.8, "nimRiskAdjusted": 5.2,
            "cet1": 10.80, "guidanceCut": True, "restructuring": True,
            "pretaxProfit": -832, "netProfit": 1270,
        }
        previous = {"npl90": 4.51, "coverage": 148, "cet1": 11.16}
        result = diagnostics.diagnose("banco", current, previous)
        labels = [s["label"] for s in result["signals"]]
        self.assertIn("Inadimplência piorando", labels)
        self.assertIn("Colchão de provisões encolhendo", labels)
        self.assertIn("Crescimento comprado a risco de crédito", labels)
        self.assertIn("Lucro dependente de imposto/ganho não operacional", labels)
        self.assertEqual(result["verdict"], "ruim")
        self.assertTrue(any("cobertura" in item.lower() for item in result["summary"]["observar"]))

    def test_diagnostico_banco_saudavel(self):
        current = {"revenueGrowth": 6, "npl90": 3.0, "coverage": 190, "cet1": 12.5}
        previous = {"npl90": 3.3, "coverage": 175, "cet1": 12.2}
        result = diagnostics.diagnose("banco", current, previous)
        self.assertEqual(result["verdict"], "bom")
        self.assertTrue(result["summary"]["melhorou"])

    def test_consenso_quando_casas_convergem(self):
        today = date(2026, 11, 25)
        targets = [
            {"house": "A", "target": 45, "publishedAt": "2026-11-20"},
            {"house": "B", "target": 46, "publishedAt": "2026-11-19"},
            {"house": "C", "target": 44, "publishedAt": "2026-11-18"},
        ]
        result = consensus.aggregate(targets, 40, today=today)
        self.assertEqual(result["label"], "consenso")
        self.assertEqual(result["median"], 45.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
