import unittest

import pandas as pd

from utils.disciplinas_handler import (
    aplicar_regras_tcc,
    filtrar_por_pre_requisitos,
    filtrar_tcc_por_fases_anteriores,
)


class RegrasCurricularesTest(unittest.TestCase):
    def test_pre_requisitos_nao_podem_ser_cursados_no_mesmo_semestre(self):
        disciplinas = pd.DataFrame([
            {"codigo_disciplina": "MTM3110", "pre_requisitos": None},
            {
                "codigo_disciplina": "MTM3687",
                "pre_requisitos": "CIN7907;CIN7925;MTM3110",
            },
        ])

        recomendadas = filtrar_por_pre_requisitos(
            disciplinas,
            {"CIN7907", "CIN7925"},
        )

        self.assertEqual(recomendadas["codigo_disciplina"].tolist(), ["MTM3110"])

    def test_pre_requisitos_completos_habilitam_disciplina(self):
        disciplinas = pd.DataFrame([
            {
                "codigo_disciplina": "MTM3687",
                "pre_requisitos": "CIN7907;CIN7925;MTM3110",
            },
        ])

        recomendadas = filtrar_por_pre_requisitos(
            disciplinas,
            {"CIN7907", "CIN7925", "MTM3110"},
        )

        self.assertEqual(recomendadas["codigo_disciplina"].tolist(), ["MTM3687"])

    def test_tcc_antigo_substitui_as_duas_novas_disciplinas(self):
        disciplinas = pd.DataFrame([
            {"codigo_disciplina": "CIN7604"},
            {"codigo_disciplina": "CIN1000"},
            {"codigo_disciplina": "CIN1001"},
        ])

        recomendadas = aplicar_regras_tcc(disciplinas, {"CIN7604"})

        self.assertTrue(recomendadas.empty)

    def test_tcc_novo_remove_o_antigo_sem_unir_as_duas_etapas(self):
        disciplinas = pd.DataFrame([
            {"codigo_disciplina": "CIN7604"},
            {"codigo_disciplina": "CIN1000"},
            {"codigo_disciplina": "CIN1001"},
        ])

        recomendadas = aplicar_regras_tcc(disciplinas, set())

        self.assertEqual(
            recomendadas["codigo_disciplina"].tolist(),
            ["CIN1000", "CIN1001"],
        )

    def test_tcc_exige_aprovacao_de_todas_as_disciplinas_das_fases_1_a_4(self):
        curriculo = [
            {"codigo_disciplina": f"CIN{fase}", "fase": fase}
            for fase in range(1, 5)
        ]
        disciplinas_tcc = pd.DataFrame([
            {"codigo_disciplina": "CIN1000"},
            {"codigo_disciplina": "CIN1001"},
        ])

        recomendadas = filtrar_tcc_por_fases_anteriores(
            disciplinas_tcc,
            curriculo,
            {"CIN1", "CIN2", "CIN3"},
        )

        self.assertTrue(recomendadas.empty)

    def test_tcc_fica_elegivel_com_todas_as_fases_1_a_4_aprovadas(self):
        curriculo = [
            {"codigo_disciplina": f"CIN{fase}", "fase": fase}
            for fase in range(1, 5)
        ]
        disciplinas_tcc = pd.DataFrame([
            {"codigo_disciplina": "CIN1000"},
            {"codigo_disciplina": "CIN1001"},
        ])

        recomendadas = filtrar_tcc_por_fases_anteriores(
            disciplinas_tcc,
            curriculo,
            {"CIN1", "CIN2", "CIN3", "CIN4"},
        )

        self.assertEqual(
            recomendadas["codigo_disciplina"].tolist(),
            ["CIN1000", "CIN1001"],
        )


if __name__ == "__main__":
    unittest.main()
