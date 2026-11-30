# utils/disciplinas_handler.py

import pandas as pd

EQUIVALENCIAS_2016 = {
    "CIN7410": {
        "equivale": ["CIN7408", "CIN7307"],
        "conta_optativa": False
    },
    "CIN7936": {
        "equivale": ["CIN7305"],
        # só conta como optativa se NÃO estiver sendo usada como equivalência obrigatória
        "conta_optativa_condicional": True
    },
    # Caso as disciplinas estejam com o código novo ao invés do antigo no cadastro de turmas
    "CIN7111": {
        "equivale": ["CIN7445"],
        "conta_optativa_condicional": False
    },
    "CIN7112": {
        "equivale": ["CIN7603"],
        "conta_optativa_condicional": False
    },
    "CIN7000": {
        "equivale": ["CIN7408", "CIN7307", 'CIN7410'],
        "conta_optativa": False
    }
}

EQUIVALENCIAS_2026 = {
    "CIN7410": {
        "equivale": ["CIN7000"],
        "conta_optativa": False
    },
    "CIN7445": {
        "equivale": ["CIN7111"],
        "conta_optativa": False
    },
    "CIN7603": {
        "equivale": ["CIN7112"],
        "conta_optativa": False
    }
}


def aplicar_regras_tcc(
    df: pd.DataFrame,
    codigos_cursados: set
) -> pd.DataFrame:
    codigos_remover = {"CIN7604"}

    if "CIN7604" in codigos_cursados:
        codigos_remover.update({"CIN1000", "CIN1001"})

    return df[
        ~df["codigo_disciplina"].isin(codigos_remover)
    ].copy()


def filtrar_por_pre_requisitos(
    df: pd.DataFrame,
    codigos_aprovados: set
) -> pd.DataFrame:
    if "pre_requisitos" not in df.columns:
        return df.copy()

    def pre_requisitos_atendidos(valor) -> bool:
        if pd.isna(valor):
            return True

        requisitos = {
            codigo.strip()
            for codigo in str(valor).split(";")
            if codigo.strip()
        }
        return requisitos.issubset(codigos_aprovados)

    elegiveis = df["pre_requisitos"].apply(pre_requisitos_atendidos)
    return df[elegiveis].copy()


def filtrar_tcc_por_fases_anteriores(
    df: pd.DataFrame,
    curriculo: list[dict],
    codigos_aprovados: set
) -> pd.DataFrame:
    disciplinas_fases_1_a_4 = {
        disciplina["codigo_disciplina"]
        for disciplina in curriculo
        if disciplina.get("fase") in {1, 2, 3, 4}
    }

    if disciplinas_fases_1_a_4.issubset(codigos_aprovados):
        return df.copy()

    return df[
        ~df["codigo_disciplina"].isin({"CIN1000", "CIN1001"})
    ].copy()


def equivalencias_2016(
    df: pd.DataFrame,
    codigos_concluidos: set
) -> pd.DataFrame:
    """
    Remove disciplinas equivalentes
    caso o aluno já tenha concluído
    a disciplina principal.
    """

    codigos_remover = set()

    for principal, regra in EQUIVALENCIAS_2016.items():

        equivalentes = regra["equivale"]

        if principal in codigos_concluidos:
            codigos_remover.update(equivalentes)

    df_filtrado = df[
        ~df["codigo_disciplina"].isin(codigos_remover)
    ].copy()

    return df_filtrado


def equivalencias_2026(
    df: pd.DataFrame,
    codigos_concluidos: set
) -> pd.DataFrame:
    """
    Remove disciplinas equivalentes
    caso o aluno já tenha concluído
    a disciplina principal.
    """

    codigos_remover = set()

    for principal, regra in EQUIVALENCIAS_2026.items():

        equivalentes = regra["equivale"]

        if principal in codigos_concluidos:
            codigos_remover.update(equivalentes)

    df_filtrado = df[
        ~df["codigo_disciplina"].isin(codigos_remover)
    ].copy()

    return df_filtrado


def calcular_optativas(
    df_aprovadas,
    df_cursando,
    ano_curriculo
):

    df_disciplinas = pd.concat(
        [df_aprovadas, df_cursando],
        ignore_index=True
    )

    df_disciplinas = df_disciplinas.drop_duplicates(
        subset=["codigo_disciplina"]
    )

    disciplinas = df_disciplinas["codigo_disciplina"].tolist()

    if ano_curriculo == "2016":

        # CIN7410 conta como obrigatória
        df_disciplinas = df_disciplinas[
            df_disciplinas["codigo_disciplina"] != "CIN7410"
        ]

        # CIN7936 só conta se CIN7305 tiver sido cursada
        if "CIN7936" in disciplinas and "CIN7305" not in disciplinas:
            df_disciplinas = df_disciplinas[
                df_disciplinas["codigo_disciplina"] != "CIN7936"
            ]

    # somente disciplinas não obrigatórias
    df_optativas = df_disciplinas[
        df_disciplinas["tipo"] != "Ob"
    ]

    total_horas = df_optativas["carga_horaria"].sum()

    if ano_curriculo == "2016":
        horas_restantes = max(0, 576 - total_horas)

    elif ano_curriculo == "2026":
        horas_restantes = max(0, 540 - total_horas)

    else:
        horas_restantes = 0

    return {
        "codigo_disciplina": "OPT",
        "nome_disciplina": "OPTATIVAS",
        "fase": 0,
        "tipo": "Op/EX",
        "area": 0,
        "carga_horaria": horas_restantes,
    }