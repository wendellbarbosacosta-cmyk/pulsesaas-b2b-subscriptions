# ⚡ PulseSaaS: Diagnóstico de Churn de MRR, Otimização de Net Revenue Retention (NRR) & Eficiência de CAC em Plataforma B2B

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Pandas](https://img.shields.io/badge/Pandas-2.1%2B-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org)
[![Seaborn](https://img.shields.io/badge/Seaborn-0.13%2B-4C72B0?style=for-the-badge)](https://seaborn.pydata.org)
[![Plotly](https://img.shields.io/badge/Plotly-5.18%2B-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com)
[![Pytest](https://img.shields.io/badge/Pytest-10%2F10%20Passed%20(100%25)-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](https://pytest.org)
[![CI Pipeline](https://github.com/wendellbarbosacosta-cmyk/pulsesaas-b2b-subscriptions/actions/workflows/ci.yml/badge.svg)](https://github.com/wendellbarbosacosta-cmyk/pulsesaas-b2b-subscriptions/actions)
[![PEP 8](https://img.shields.io/badge/Code%20Style-PEP%208-10B981?style=for-the-badge)](https://peps.python.org/pep-0008/)

> **Projeto Executivo de Portfólio de Data Analytics & Inteligência de Negócio**  
> **Segmento:** SaaS B2B, Computação em Nuvem e Economia da Assinatura (*Recurring Revenue*)  
> **Foco Executivo:** Recuperação de Net Revenue Retention (NRR), reversão do *Onboarding Cliff*, modelagem preditiva de Health Score e expansão de Customer Lifetime Value (LTV).

---

## 📌 1. Contexto do Problema & Desafio de Negócio

Uma empresa scale-up brasileira de software B2B (*Software-as-a-Service* de produtividade e gestão corporativa) acelerou expressivamente suas vendas no último exercício fiscal, ultrapassando a marca de **500 clientes ativos** e **R$ 540.000 de MRR** (faturamento anualizado de **R$ 6,48M de ARR**).

Contudo, a pressão por crescimento rápido gerou distorções severas na retenção:
* O indicador fundamental de saúde em SaaS, o **Net Revenue Retention (NRR)**, desabou de **115% para 91,4%** (o benchmark de scale-ups de excelência é `>= 110%`). Valores abaixo de 100% significam contração orgânica da receita da base existente.
* O **Gross Churn de MRR atingiu R$ 68.500/mês (12,7% do MRR total)**, concentrado no segmento Starter/PME nos primeiros 90 dias após a assinatura (*Onboarding Cliff*).
* O **CAC Payback dilatou de 8 para 18,5 meses**, forçando a queima de caixa e gerando tensão junto ao Conselho de Administração.

---

## 🎯 2. Regras de Negócio e Arcabouço Metodológico de SaaS

| Métrica / Conceito | Fórmula & Definição Operacional | Benchmark Saudável | Diagnóstico Executivo |
| :--- | :--- | :---: | :--- |
| **Net Revenue Retention (NRR)** | `(MRR Inicial + Expansão - Contração - Churn) / MRR Inicial × 100` | `>= 110,0%` | Compressão orgânica quando `< 100%` |
| **Gross Revenue Churn Rate** | `(MRR Cancelado / MRR Inicial) × 100` | `<= 1,0% a.m.` | Evasão concentrada no segmento Starter |
| **Quick Ratio de SaaS** | `(Novo MRR + Expansion MRR) / (Churn MRR + Contraction MRR)` | `>= 4,0x` | Eficiência de crescimento líquido |
| **LTV / CAC Ratio** | `LTV / CAC`, onde `LTV = (ARPU × Margem Bruta) / Churn Rate` | `>= 3,0x` | Sustentabilidade de aquisição B2B |
| **Payback do CAC** | `CAC / (ARPU × Margem Bruta 82%)` | `<= 12 meses` | Recuperação de investimento comercial |

### Algoritmo de Health Score do Cliente (0 a 100 pts)
O Health Score pondera 4 pilares comportamentais com cálculo 100% vetorizado:
1. **Frequência de Login Semanal (35%):** Normalizado de 0 a 7 dias úteis.
2. **Adoção de Features Core (35%):** Percentual de módulos estratégicos habilitados no workspace.
3. **Ocupação de Assentos Licenciados (15%):** `(Assentos Ativos / Assentos Contratados) × 100`.
4. **Severidade de Chamados de Suporte (15%):** Penalidade progressiva de 12 pts por chamado crítico aberto.
* **Classificação:**
  * 🟢 **Verde (Saudável):** Score `>= 70` (risco de churn `< 5%`)
  * 🟡 **Amarelo (Atenção):** Score `50 - 69` (risco de churn `15% - 30%`)
  * 🔴 **Vermelho (Risco Alto):** Score `< 50` (risco de churn elevado)

---

## 💡 3. Storytelling Executivo: Resposta às 3 Perguntas Críticas de Negócio

### 🔍 Pergunta 1: Qual plano e faixa de maturidade concentra as maiores taxas de churn e perdas de MRR?
* **Evidência dos Dados:** Contas **Starter** no estágio de **Onboarding (0 a 3 meses)** registram **30,0% de Logo Churn** (pico do *Onboarding Cliff*), enquanto contas **Enterprise** sustentam retenção próxima de 100% com alta expansão de licenças.
* **Decisão Executiva:** Instituição do programa obrigatório de *Onboarding White-Glove* nos primeiros 15 dias para contas Starter/Growth e automação de tour guiado na primeira sessão.

### 🔍 Pergunta 2: Como o desuso de assentos e o Health Score antecipam o cancelamento?
* **Evidência dos Dados:** Contas na faixa **Vermelho (Risco Alto)** apresentam taxa de churn de **16,07%** (com ocupação média de assentos de apenas **59,5%**), contra **0,0% de churn** nas contas **Verde (Saudável)** com ocupação média de **85,8%**.
* **Decisão Executiva:** Configurar gatilho automático no CRM de Customer Success para intervenção humana quando a ocupação de assentos cair abaixo de 50% por 14 dias consecutivos.

### 🔍 Pergunta 3: Qual o retorno financeiro (ROI) de implantar um playbook proativo de CS para recuperar NRR?
* **Modelagem Financeira:** Reversão de 55% do churn no onboarding combinada com +25% em campanhas de expansão de licenças nas contas saudáveis.
* **Impacto Financeiro:** **R$ 310,8k a R$ 648k/ano em ARR líquido preservado e expandido** frente a um investimento anual de R$ 65.000 em CS (**ROI de 4,78x a 10,8x no Ano 1**), elevando o NRR consolidado em **+2,1 p.p.** na base auditada.

---

## 📈 4. Visualizações Analíticas (300 DPI & Plotly HTML)

Ao executar `python pipeline_saas_metrics.py`, são gerados em `relatorios_saas/`:

### Onboarding Cliff: Taxa de Churn (%) por Plano e Maturidade
![Churn por Plano e Maturidade](./relatorios_saas/01_churn_mrr_por_plano_e_tenure.png)

### Poder Preditivo do Health Score na Taxa de Churn (%)
![Health Score vs Churn](./relatorios_saas/02_health_score_vs_churn.png)

* **Painel Interativo Web:** [`relatorios_saas/painel_saas_interativo.html`](./relatorios_saas/painel_saas_interativo.html) (Plotly Dark Theme cruzando Health Score, Ocupação de Assentos e MRR).

---

## 🛠️ 5. Como Executar Localmente

```bash
git clone https://github.com/wendellbarbosacosta-cmyk/pulsesaas-b2b-subscriptions.git
cd pulsesaas-b2b-subscriptions
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell (ou source .venv/bin/activate no Linux/macOS)
pip install -r requirements.txt
pytest -v
python pipeline_saas_metrics.py
```

---

## 👤 Autor

**Wendell Barbosa Costa**  
*Tech Lead & Especialista em Análise de Dados, SaaS Metrics & Inteligência de Negócio*  
* Perfil GitHub: [@wendellbarbosacosta-cmyk](https://github.com/wendellbarbosacosta-cmyk)

---

## 📅 Auditoria e Certificação Técnica
- **Data da Auditoria e Validação:** 12/12/2026
- **Status da Validação:** 10/10 testes unitários aprovados (Pytest), pipeline 100% vetorizado em Pandas/NumPy, gráficos 300 DPI e CI/CD ativo via GitHub Actions.
