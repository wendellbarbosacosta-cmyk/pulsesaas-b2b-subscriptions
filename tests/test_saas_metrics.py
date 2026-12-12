#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes automatizados do módulo PulseSaaS (SaaS B2B, NRR & Health Score)."""

from pathlib import Path
import os
import sys
import numpy as np
import pandas as pd
import pytest

MODULE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if MODULE_DIR not in sys.path:
    sys.path.insert(0, MODULE_DIR)

from pipeline_saas_metrics import (
    REGRAS_SAAS,
    RegrasNegocioSaaS,
    aplicar_feature_engineering_saas,
    export_visual_reports,
    gerar_dataset_saas,
    responder_pergunta_1,
    responder_pergunta_2,
    responder_pergunta_3,
)


@pytest.fixture(scope="module")
def raw_df() -> pd.DataFrame:
    return gerar_dataset_saas(n_clientes=300, random_seed=42)


@pytest.fixture(scope="module")
def feat_df(raw_df: pd.DataFrame) -> pd.DataFrame:
    return aplicar_feature_engineering_saas(raw_df)


def test_regras_saas_defaults():
    """Valida os pesos de Health Score e benchmarks de mercado SaaS B2B."""
    regras = RegrasNegocioSaaS()
    soma_pesos = (
        regras.PESO_LOGIN_SEMANAL
        + regras.PESO_USO_FEATURES
        + regras.PESO_CHAMADOS_CRITICOS
        + regras.PESO_ADOCAO_ASSENTOS
    )
    assert np.isclose(soma_pesos, 1.0)
    assert regras.BENCHMARK_NRR_EXCELENTE == 115.0
    assert regras.MARGEM_BRUTA_SAAS == 0.82
    assert REGRAS_SAAS == regras


def test_gerar_dataset_saas_schema(raw_df: pd.DataFrame):
    """Valida formato, schema e tipos na base sintética vetorizada de SaaS."""
    assert len(raw_df) == 300
    assert not raw_df.isnull().values.any()
    colunas_obrigatorias = [
        "id_cliente", "plano", "segmento_mercado", "tenure_meses",
        "mrr_base", "assentos_contratados", "assentos_ativos",
        "login_freq_semana", "features_adotadas_pct", "chamados_criticos",
        "expansao_mrr", "contracao_mrr", "status_cliente",
    ]
    for col in colunas_obrigatorias:
        assert col in raw_df.columns
    assert (raw_df["mrr_base"] > 0).all()
    assert (raw_df["assentos_ativos"] <= raw_df["assentos_contratados"]).all()


def test_gerar_dataset_saas_determinismo():
    """Garante reprodutibilidade científica com a mesma seed."""
    df_a = gerar_dataset_saas(n_clientes=100, random_seed=42)
    df_b = gerar_dataset_saas(n_clientes=100, random_seed=42)
    pd.testing.assert_frame_equal(df_a, df_b)


def test_aplicar_feature_engineering_saas_health_score():
    """Verifica limites do Health Score, faixas de risco e tenure."""
    df_teste = pd.DataFrame({
        "id_cliente": ["CLI-1", "CLI-2", "CLI-3"],
        "plano": ["Starter", "Growth", "Enterprise"],
        "segmento_mercado": ["Tecnologia"] * 3,
        "tenure_meses": [2, 6, 24],
        "mrr_base": [600.0, 2500.0, 10000.0],
        "assentos_contratados": [10, 50, 100],
        "assentos_ativos": [2, 40, 95],
        "login_freq_semana": [1.0, 5.0, 7.0],
        "features_adotadas_pct": [20.0, 65.0, 95.0],
        "chamados_criticos": [4, 1, 0],
        "expansao_mrr": [0.0, 200.0, 1000.0],
        "contracao_mrr": [0.0, 0.0, 0.0],
        "status_cliente": ["Cancelado (Churn)", "Ativo", "Ativo"],
    })

    df_res = aplicar_feature_engineering_saas(df_teste)
    assert (df_res["health_score"] >= 5.0).all() and (df_res["health_score"] <= 100.0).all()
    assert df_res.loc[0, "faixa_saude"] == "Vermelho (Risco Alto)"
    assert df_res.loc[0, "faixa_tenure"] == "Onboarding (0-3 meses)"
    assert df_res.loc[0, "is_churn"] == 1
    assert df_res.loc[0, "mrr_churned"] == 600.0
    assert df_res.loc[0, "mrr_atual"] == 0.0
    assert df_res.loc[2, "faixa_saude"] == "Verde (Saudável)"
    assert df_res.loc[2, "faixa_tenure"] == "Maduro (>12 meses)"
    assert df_res.loc[2, "mrr_atual"] == 11000.0


def test_mrr_e_ocupacao_assentos_integridade(feat_df: pd.DataFrame):
    """Confirma que contas canceladas zeram MRR atual e ocupação fica em [0, 100]."""
    assert (feat_df["taxa_ocupacao_assentos"] >= 0.0).all()
    assert (feat_df["taxa_ocupacao_assentos"] <= 100.0).all()
    churned = feat_df[feat_df["is_churn"] == 1]
    assert (churned["mrr_atual"] == 0.0).all()
    assert (churned["mrr_churned"] == churned["mrr_base"]).all()


def test_faixas_saude_e_tenure_completude(feat_df: pd.DataFrame):
    """Verifica ausência de classificações indefinidas em saúde e tenure."""
    assert "Indefinido" not in feat_df["faixa_saude"].values
    assert "Indefinido" not in feat_df["faixa_tenure"].values


def test_pergunta_1_concentracao_mrr_perdido(feat_df: pd.DataFrame):
    """Valida Pergunta 1: soma de share_mrr_churn_pct igual a 100%."""
    p1 = responder_pergunta_1(feat_df)
    assert isinstance(p1, pd.DataFrame)
    assert "taxa_churn_logo_pct" in p1.columns
    assert pytest.approx(p1["share_mrr_churn_pct"].sum(), abs=0.2) == 100.0


def test_pergunta_2_poder_preditivo_health_score(feat_df: pd.DataFrame):
    """Valida Pergunta 2: faixa Vermelha tem churn superior à faixa Verde."""
    p2 = responder_pergunta_2(feat_df)
    assert isinstance(p2, pd.DataFrame)
    assert "media_health_score" in p2.columns
    vermelho = p2[p2["faixa_saude"] == "Vermelho (Risco Alto)"]
    verde = p2[p2["faixa_saude"] == "Verde (Saudável)"]
    if not vermelho.empty and not verde.empty:
        assert float(vermelho["taxa_churn_pct"].iloc[0]) > float(verde["taxa_churn_pct"].iloc[0])


def test_pergunta_3_playbook_cs_e_nrr(feat_df: pd.DataFrame):
    """Valida Pergunta 3: novo NRR projetado supera o atual e ROI > 1."""
    p3 = responder_pergunta_3(feat_df)
    assert isinstance(p3, dict)
    assert p3["novo_nrr_projetado_pct"] > p3["nrr_atual_pct"]
    assert p3["arr_adicional_anual"] > p3["custo_implementacao_cs"]
    assert p3["roi_multiplicador"] > 1.0


def test_export_visual_reports(tmp_path: Path, feat_df: pd.DataFrame):
    """Garante geração de gráficos PNG (300 DPI) e painel Plotly HTML sem erros."""
    export_visual_reports(feat_df, output_dir=tmp_path)
    png1 = tmp_path / "01_churn_mrr_por_plano_e_tenure.png"
    png2 = tmp_path / "02_health_score_vs_churn.png"
    html = tmp_path / "painel_saas_interativo.html"
    assert png1.exists() and png1.stat().st_size > 10_000
    assert png2.exists() and png2.stat().st_size > 10_000
    assert html.exists() and html.stat().st_size > 10_000
