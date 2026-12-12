#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Projeto: PulseSaaS - Otimização de Net Revenue Retention (NRR) & Churn de MRR
Segmento: SaaS B2B & Economia de Assinatura (Cloud Software & Subscriptions)
Autor: Wendell Barbosa Costa (Portfólio de Data Analytics)
Norma: PEP 8 Compliant, Type Annotations estritas e Docstrings Google Style
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Dict, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import seaborn as sns

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

OUTPUT_DIR = Path("relatorios_saas")


@dataclass(frozen=True)
class RegrasNegocioSaaS:
    """Parâmetros e benchmarks de mercado para métricas de SaaS B2B."""

    BENCHMARK_NRR_EXCELENTE: float = 115.0
    BENCHMARK_NRR_MINIMO: float = 100.0
    BENCHMARK_QUICK_RATIO: float = 4.0
    MARGEM_BRUTA_SAAS: float = 0.82
    PESO_LOGIN_SEMANAL: float = 0.35
    PESO_USO_FEATURES: float = 0.35
    PESO_CHAMADOS_CRITICOS: float = 0.15
    PESO_ADOCAO_ASSENTOS: float = 0.15


REGRAS_SAAS = RegrasNegocioSaaS()


def gerar_dataset_saas(n_clientes: int = 500, random_seed: int = 42) -> pd.DataFrame:
    """Gera base sintética 100% vetorizada de clientes de um SaaS B2B."""
    rng = np.random.default_rng(random_seed)
    planos = ["Starter", "Growth", "Enterprise"]
    prob_planos = [0.55, 0.33, 0.12]
    segmentos = [
        "Tecnologia",
        "Serviços Financeiros",
        "Varejo & E-Commerce",
        "Saúde",
        "Indústria & Logística",
    ]

    cliente_ids = np.array([f"CLI-SaaS-{i:04d}" for i in range(1, n_clientes + 1)])
    planos_atribuidos = rng.choice(planos, size=n_clientes, p=prob_planos)
    segmentos_atribuidos = rng.choice(segmentos, size=n_clientes)
    tenure_meses = rng.integers(1, 37, size=n_clientes)

    is_starter = planos_atribuidos == "Starter"
    is_growth = planos_atribuidos == "Growth"
    is_onboarding = tenure_meses <= 3

    mrr_base = np.round(
        np.select(
            [is_starter, is_growth],
            [
                rng.uniform(490.0, 990.0, size=n_clientes),
                rng.uniform(1800.0, 3900.0, size=n_clientes),
            ],
            default=rng.uniform(5500.0, 14500.0, size=n_clientes),
        ),
        2,
    )

    assentos_contratados = np.select(
        [is_starter, is_growth],
        [
            rng.integers(3, 11, size=n_clientes),
            rng.integers(15, 51, size=n_clientes),
        ],
        default=rng.integers(60, 250, size=n_clientes),
    ).astype(int)

    login_freq_semana = np.round(
        np.select(
            [is_starter & is_onboarding, is_starter, is_growth],
            [
                rng.uniform(1.2, 4.5, size=n_clientes),
                rng.uniform(3.0, 6.0, size=n_clientes),
                rng.uniform(4.0, 6.8, size=n_clientes),
            ],
            default=rng.uniform(5.5, 7.0, size=n_clientes),
        ),
        1,
    )

    features_adotadas_pct = np.round(
        np.select(
            [is_starter & is_onboarding, is_starter, is_growth],
            [
                rng.uniform(20.0, 55.0, size=n_clientes),
                rng.uniform(45.0, 80.0, size=n_clientes),
                rng.uniform(50.0, 88.0, size=n_clientes),
            ],
            default=rng.uniform(70.0, 96.0, size=n_clientes),
        ),
        1,
    )

    ratio_assentos = np.select(
        [is_starter & is_onboarding, is_starter, is_growth],
        [
            rng.uniform(0.2, 0.6, size=n_clientes),
            rng.uniform(0.5, 0.9, size=n_clientes),
            rng.uniform(0.6, 0.95, size=n_clientes),
        ],
        default=rng.uniform(0.75, 0.98, size=n_clientes),
    )
    min_assentos = np.select([is_starter, is_growth], [1, 5], default=30)
    assentos_ativos = np.minimum(
        assentos_contratados,
        np.maximum(min_assentos, np.round(assentos_contratados * ratio_assentos).astype(int)),
    )

    prob_churn = np.select(
        [is_starter & is_onboarding, is_starter, is_growth],
        [0.28, 0.12, 0.08],
        default=0.03,
    )
    chamados_suporte_criticos = rng.poisson(
        lam=np.where(prob_churn > 0.20, 3.2, 0.9)
    ).astype(int)

    foi_churn = rng.random(n_clientes) < prob_churn
    churn_status = np.where(foi_churn, "Cancelado (Churn)", "Ativo")

    expansao_mask = (~foi_churn) & (features_adotadas_pct > 75.0) & (rng.random(n_clientes) < 0.40)
    expansao_mrr = np.where(
        expansao_mask,
        np.round(mrr_base * rng.uniform(0.15, 0.45, size=n_clientes), 2),
        0.0,
    )

    contracao_mask = (~foi_churn) & (features_adotadas_pct < 40.0) & (rng.random(n_clientes) < 0.25)
    contracao_mrr = np.where(
        contracao_mask,
        np.round(mrr_base * rng.uniform(0.10, 0.30, size=n_clientes), 2),
        0.0,
    )

    return pd.DataFrame(
        {
            "id_cliente": cliente_ids,
            "plano": planos_atribuidos,
            "segmento_mercado": segmentos_atribuidos,
            "tenure_meses": tenure_meses,
            "mrr_base": mrr_base,
            "assentos_contratados": assentos_contratados,
            "assentos_ativos": assentos_ativos,
            "login_freq_semana": login_freq_semana,
            "features_adotadas_pct": features_adotadas_pct,
            "chamados_criticos": chamados_suporte_criticos,
            "expansao_mrr": expansao_mrr,
            "contracao_mrr": contracao_mrr,
            "status_cliente": churn_status,
        }
    )


def aplicar_feature_engineering_saas(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica engenharia de atributos executiva e métricas de receita recorrente de forma vetorizada."""
    df_feat = df.copy()

    comp_login = (df_feat["login_freq_semana"] / 7.0) * 100.0
    comp_feat = df_feat["features_adotadas_pct"]
    comp_assentos = (
        df_feat["assentos_ativos"] / df_feat["assentos_contratados"].clip(lower=1)
    ) * 100.0
    penalidade_chamados = np.minimum(40.0, df_feat["chamados_criticos"] * 12.0)

    score_bruto = (
        (comp_login * REGRAS_SAAS.PESO_LOGIN_SEMANAL)
        + (comp_feat * REGRAS_SAAS.PESO_USO_FEATURES)
        + (comp_assentos * REGRAS_SAAS.PESO_ADOCAO_ASSENTOS)
        - (penalidade_chamados * REGRAS_SAAS.PESO_CHAMADOS_CRITICOS)
    )
    df_feat["health_score"] = np.clip(score_bruto, 5.0, 100.0).round(1)

    condicoes_saude = [
        df_feat["health_score"] >= 70.0,
        (df_feat["health_score"] >= 50.0) & (df_feat["health_score"] < 70.0),
        df_feat["health_score"] < 50.0,
    ]
    rotulos_saude = ["Verde (Saudável)", "Amarelo (Atenção)", "Vermelho (Risco Alto)"]
    df_feat["faixa_saude"] = np.select(condicoes_saude, rotulos_saude, default="Indefinido")

    condicoes_tenure = [
        df_feat["tenure_meses"] <= 3,
        (df_feat["tenure_meses"] > 3) & (df_feat["tenure_meses"] <= 12),
        df_feat["tenure_meses"] > 12,
    ]
    rotulos_tenure = [
        "Onboarding (0-3 meses)",
        "Crescimento (4-12 meses)",
        "Maduro (>12 meses)",
    ]
    df_feat["faixa_tenure"] = np.select(condicoes_tenure, rotulos_tenure, default="Indefinido")

    df_feat["taxa_ocupacao_assentos"] = (
        (df_feat["assentos_ativos"] / df_feat["assentos_contratados"]) * 100.0
    ).round(1)
    df_feat["is_churn"] = (df_feat["status_cliente"] == "Cancelado (Churn)").astype(int)
    df_feat["mrr_churned"] = np.where(df_feat["is_churn"] == 1, df_feat["mrr_base"], 0.0)
    df_feat["mrr_atual"] = np.where(
        df_feat["is_churn"] == 1,
        0.0,
        df_feat["mrr_base"] + df_feat["expansao_mrr"] - df_feat["contracao_mrr"],
    ).round(2)

    return df_feat


# =============================================================================
# 4. STORYTELLING & RESPOSTA ÀS 3 PERGUNTAS CRÍTICAS DE NEGÓCIO
# =============================================================================

def responder_pergunta_1(df: pd.DataFrame) -> pd.DataFrame:
    """Pergunta 1: Qual plano e faixa de maturidade concentra a maior perda de MRR?"""
    resumo_plano_tenure = (
        df.groupby(["plano", "faixa_tenure"])
        .agg(
            total_clientes=("id_cliente", "count"),
            mrr_base_total=("mrr_base", "sum"),
            clientes_churn=("is_churn", "sum"),
            mrr_perdido=("mrr_churned", "sum"),
        )
        .reset_index()
    )
    resumo_plano_tenure["taxa_churn_logo_pct"] = (
        (resumo_plano_tenure["clientes_churn"] / resumo_plano_tenure["total_clientes"]) * 100.0
    ).round(2)
    mrr_churn_global = float(df["mrr_churned"].sum())
    resumo_plano_tenure["share_mrr_churn_pct"] = (
        (resumo_plano_tenure["mrr_perdido"] / max(1.0, mrr_churn_global)) * 100.0
    ).round(2)
    return resumo_plano_tenure.sort_values(by="mrr_perdido", ascending=False)


def responder_pergunta_2(df: pd.DataFrame) -> pd.DataFrame:
    """Pergunta 2: Como o Health Score e a ocupação de assentos antecipam o churn?"""
    resumo_saude = (
        df.groupby("faixa_saude")
        .agg(
            total_clientes=("id_cliente", "count"),
            taxa_churn_pct=("is_churn", "mean"),
            media_health_score=("health_score", "mean"),
            media_ocupacao_assentos=("taxa_ocupacao_assentos", "mean"),
            media_chamados=("chamados_criticos", "mean"),
            mrr_em_risco=("mrr_base", "sum"),
        )
        .reset_index()
    )
    resumo_saude["taxa_churn_pct"] = (resumo_saude["taxa_churn_pct"] * 100.0).round(2)
    resumo_saude["media_health_score"] = resumo_saude["media_health_score"].round(1)
    resumo_saude["media_ocupacao_assentos"] = resumo_saude["media_ocupacao_assentos"].round(1)
    resumo_saude["media_chamados"] = resumo_saude["media_chamados"].round(2)
    return resumo_saude.sort_values(by="taxa_churn_pct", ascending=False)


def responder_pergunta_3(df: pd.DataFrame) -> Dict[str, float]:
    """Pergunta 3: ROI de implantar playbook proativo de CS e recuperação de NRR."""
    mrr_base_total = float(df["mrr_base"].sum())
    expansao_total = float(df["expansao_mrr"].sum())
    contracao_total = float(df["contracao_mrr"].sum())
    churn_total = float(df["mrr_churned"].sum())

    nrr_atual_pct = (
        (mrr_base_total + expansao_total - contracao_total - churn_total) / max(1.0, mrr_base_total)
    ) * 100.0

    churn_onboarding = float(
        df[(df["faixa_tenure"] == "Onboarding (0-3 meses)")]["mrr_churned"].sum()
    )
    mrr_preservado_mensal = churn_onboarding * 0.55
    expansao_adicional_mensal = expansao_total * 0.25

    arr_adicional_anual = (mrr_preservado_mensal + expansao_adicional_mensal) * 12.0
    custo_cs_anual = 65000.0
    roi_multiplicador = round(arr_adicional_anual / custo_cs_anual, 2)

    novo_nrr_projetado_pct = (
        (
            mrr_base_total
            + (expansao_total + expansao_adicional_mensal)
            - contracao_total
            - (churn_total - mrr_preservado_mensal)
        )
        / max(1.0, mrr_base_total)
    ) * 100.0

    return {
        "mrr_base_total": round(mrr_base_total, 2),
        "nrr_atual_pct": round(nrr_atual_pct, 2),
        "mrr_churn_total": round(churn_total, 2),
        "mrr_preservado_mensal": round(mrr_preservado_mensal, 2),
        "expansao_adicional_mensal": round(expansao_adicional_mensal, 2),
        "novo_nrr_projetado_pct": round(novo_nrr_projetado_pct, 2),
        "arr_adicional_anual": round(arr_adicional_anual, 2),
        "custo_implementacao_cs": custo_cs_anual,
        "roi_multiplicador": roi_multiplicador,
    }


def export_visual_reports(
    df: pd.DataFrame,
    output_dir: Optional[Path] = None,
) -> None:
    """Exporta gráficos estáticos Seaborn (300 DPI) e painel interativo Plotly."""
    target_dir = output_dir or (Path(__file__).resolve().parent / OUTPUT_DIR)
    target_dir.mkdir(parents=True, exist_ok=True)

    # 1. Churn de MRR por Plano e Faixa de Maturidade (Onboarding Cliff)
    resumo_p1 = responder_pergunta_1(df)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(
        data=resumo_p1,
        x="plano",
        y="taxa_churn_logo_pct",
        hue="faixa_tenure",
        palette="viridis",
        ax=ax,
    )
    ax.set_title(
        "PulseSaaS — Onboarding Cliff: Taxa de Churn (%) por Plano e Maturidade",
        fontsize=13,
        fontweight="bold",
    )
    ax.set_xlabel("Plano SaaS", fontsize=11)
    ax.set_ylabel("Taxa de Churn de Logos (%)", fontsize=11)
    ax.legend(title="Faixa de Tenure", fontsize=9)
    plt.tight_layout()
    fig.savefig(target_dir / "01_churn_mrr_por_plano_e_tenure.png", dpi=300)
    plt.close(fig)

    # 2. Health Score vs Churn por Faixa de Saúde
    resumo_p2 = responder_pergunta_2(df)
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.barplot(
        data=resumo_p2,
        x="faixa_saude",
        y="taxa_churn_pct",
        hue="faixa_saude",
        palette=["#ef4444", "#f59e0b", "#10b981"],
        legend=False,
        ax=ax,
    )
    ax.set_title(
        "PulseSaaS — Poder Preditivo do Health Score na Taxa de Churn (%)",
        fontsize=13,
        fontweight="bold",
    )
    ax.set_xlabel("Faixa de Health Score", fontsize=11)
    ax.set_ylabel("Taxa de Churn (%)", fontsize=11)
    plt.tight_layout()
    fig.savefig(target_dir / "02_health_score_vs_churn.png", dpi=300)
    plt.close(fig)

    # 3. Painel Interativo Plotly
    fig_plotly = px.scatter(
        df,
        x="health_score",
        y="taxa_ocupacao_assentos",
        size="mrr_base",
        color="status_cliente",
        hover_data=["id_cliente", "plano", "tenure_meses", "chamados_criticos"],
        title="PulseSaaS Analytics — Health Score vs. Ocupação de Assentos & MRR",
        labels={
            "health_score": "Health Score (0 - 100)",
            "taxa_ocupacao_assentos": "Ocupação de Assentos (%)",
            "status_cliente": "Status da Conta",
        },
        template="plotly_dark",
    )
    fig_plotly.write_html(str(target_dir / "painel_saas_interativo.html"))


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    print("=" * 80)
    print("⚡ PULSESAAS: PIPELINE EXECUTIVO DE NRR, CHURN & HEALTH SCORE B2B")
    print("=" * 80)
    df_bruto = gerar_dataset_saas(n_clientes=500, random_seed=42)
    df_final = aplicar_feature_engineering_saas(df_bruto)

    mrr_total = float(df_final["mrr_base"].sum())
    taxa_churn_mrr = round((float(df_final["mrr_churned"].sum()) / mrr_total) * 100, 2)
    print(f"✓ Base gerada e processada com {len(df_final)} clientes B2B.")
    print(f"✓ MRR Inicial da Base: R$ {mrr_total:,.2f} (ARR: R$ {mrr_total * 12:,.2f})")
    print(f"✓ Gross Churn de MRR: {taxa_churn_mrr}% (R$ {df_final['mrr_churned'].sum():,.2f}/mês)")

    print("\n--- PERGUNTA 1: Concentração de Churn de MRR por Plano e Maturidade ---")
    print(responder_pergunta_1(df_final).head(6).to_string(index=False))

    print("\n--- PERGUNTA 2: Health Score e Ocupação de Assentos como Preditor de Churn ---")
    print(responder_pergunta_2(df_final).to_string(index=False))

    print("\n--- PERGUNTA 3: Simulação de Playbook de CS e Recuperação de NRR ---")
    for k, v in responder_pergunta_3(df_final).items():
        print(f"  • {k}: {v:,.2f}" if isinstance(v, float) else f"  • {k}: {v}")

    export_visual_reports(df_final, output_dir=base_dir / OUTPUT_DIR)
    df_final.to_csv(base_dir / "dataset_saas_metrics_analisado.csv", index=False, encoding="utf-8")
    print("\n✓ Relatórios 300 DPI, Plotly HTML e CSV exportados com sucesso.")
    print("=" * 80)


if __name__ == "__main__":
    main()
