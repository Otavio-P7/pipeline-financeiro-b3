<<<<<<< HEAD
# 📈 Pipeline de Dados do Mercado Financeiro Brasileiro

> Projeto de Engenharia de Dados

Pipeline ETL completo para coleta, tratamento, armazenamento e análise de ações da B3, utilizando Python, pandas e SQLite.

---

## 🗂️ Visão Geral da Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                      PIPELINE ETL                           │
│                                                             │
│   [API yfinance]  →  [pandas]  →  [SQLite]  →  [SQL]       │
│    Extração          Transformação   Carga      Análise     │
└─────────────────────────────────────────────────────────────┘
```

| Etapa | Descrição | Tecnologia |
|-------|-----------|------------|
| **Extract** | Coleta de dados históricos de 5 ações da B3 | `yfinance` |
| **Transform** | Limpeza, cálculo de indicadores financeiros | `pandas`, `numpy` |
| **Load** | Persistência em banco relacional com índices | `SQLite` |
| **Analyze** | Queries analíticas: retorno, risco, volume | `SQL` |

---

## 🚀 Como Executar

### Pré-requisitos

- Python 3.10+
- pip

### Instalação

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/pipeline-financeiro-b3.git
cd pipeline-financeiro-b3

# Instale as dependências
pip install -r requirements.txt
```

### Execução

```bash
python pipeline_.py
```

> **Nota:** O pipeline tenta coletar dados reais via API do Yahoo Finance. Sem conexão à internet, ativa automaticamente um fallback com dados simulados via **Movimento Browniano Geométrico (GBM)** — modelo padrão de precificação em finanças quantitativas.

---

## 📊 Ações Monitoradas

| Ticker | Empresa | Setor |
|--------|---------|-------|
| `PETR4.SA` | Petrobras | Energia |
| `VALE3.SA` | Vale | Mineração |
| `ITUB4.SA` | Itaú Unibanco | Financeiro |
| `BBDC4.SA` | Bradesco | Financeiro |
| `WEGE3.SA` | WEG | Indústria |

---

## 🔧 Indicadores Calculados

```python
retorno_diario_pct  # Variação percentual diária do fechamento
mm20                # Média Móvel Simples de 20 pregões
mm50                # Média Móvel Simples de 50 pregões
volatilidade_30d    # Desvio padrão dos retornos em 30 dias
amplitude           # Diferença entre máxima e mínima diária
acima_mm20          # Flag binária: preço acima da MM20 (1/0)
sharpe_proxy        # Retorno médio / Volatilidade média
```

---

## 🗄️ Estrutura do Banco de Dados

```
mercado_financeiro.db
├── precos          → OHLCV + indicadores por pregão (2.610 linhas)
├── resumo_acoes    → Métricas consolidadas por ação (5 linhas)
└── log_execucao    → Auditoria de cada execução do pipeline
```

### Schema: `precos`

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `data` | DATE | Data do pregão |
| `ticker` | TEXT | Código da ação |
| `abertura` | REAL | Preço de abertura |
| `maxima` | REAL | Máxima do dia |
| `minima` | REAL | Mínima do dia |
| `fechamento` | REAL | Preço de fechamento |
| `volume` | INTEGER | Volume negociado |
| `retorno_diario_pct` | REAL | Retorno diário (%) |
| `mm20` | REAL | Média Móvel 20 dias |
| `mm50` | REAL | Média Móvel 50 dias |
| `volatilidade_30d` | REAL | Volatilidade 30 dias |
| `amplitude` | REAL | Máxima − Mínima |
| `acima_mm20` | INTEGER | 1 se acima da MM20 |

### Schema: `resumo_acoes`

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `ticker` | TEXT | Código da ação |
| `preco_medio` | REAL | Preço médio no período |
| `retorno_medio_pct` | REAL | Retorno médio diário (%) |
| `volatilidade_media` | REAL | Volatilidade média |
| `volume_total` | INTEGER | Volume total negociado |
| `sharpe_proxy` | REAL | Indicador risco/retorno |

---

## 🔍 Exemplos de Queries SQL

### Ranking Risco x Retorno
```sql
SELECT ticker,
       ROUND(retorno_medio_pct,  4) AS retorno_medio_pct,
       ROUND(volatilidade_media, 4) AS volatilidade,
       ROUND(sharpe_proxy,       4) AS sharpe_proxy
  FROM resumo_acoes
 ORDER BY sharpe_proxy DESC;
```

### Retorno Acumulado por Ação
```sql
WITH base AS (
    SELECT ticker,
           FIRST_VALUE(fechamento) OVER (
               PARTITION BY ticker ORDER BY data
           ) AS preco_inicial,
           LAST_VALUE(fechamento) OVER (
               PARTITION BY ticker ORDER BY data
               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
           ) AS preco_final
      FROM precos
)
SELECT DISTINCT ticker,
       ROUND(preco_inicial, 2) AS preco_inicial,
       ROUND(preco_final,   2) AS preco_final,
       ROUND((preco_final - preco_inicial) / preco_inicial * 100, 2)
             AS retorno_acumulado_pct
  FROM base
 ORDER BY retorno_acumulado_pct DESC;
```

### Dias com Variação Extrema (> 3%)
```sql
SELECT ticker,
       DATE(data)                   AS data,
       ROUND(fechamento, 2)         AS fechamento,
       ROUND(retorno_diario_pct, 2) AS retorno_pct
  FROM precos
 WHERE ABS(retorno_diario_pct) > 3
 ORDER BY ABS(retorno_diario_pct) DESC
 LIMIT 12;
```

---

## 📁 Estrutura do Projeto

```
pipeline-financeiro-b3/
├── pipeline_py    # Pipeline principal (ETL + análises)
├── requirements.txt      # Dependências do projeto
└── README.md             # Documentação
```

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.10+** — linguagem principal
- **yfinance** — coleta de dados de mercado via Yahoo Finance
- **pandas** — manipulação e transformação de dados
- **numpy** — cálculos numéricos e simulação GBM
- **SQLite** — armazenamento relacional leve e portátil
- **SQL** — análises e consultas analíticas

---

## 📌 Próximos Passos (Roadmap)

- [ ] Dashboard interativo com **Streamlit + Plotly**
- [ ] Agendamento automático com **Apache Airflow**
- [ ] Migração para **PostgreSQL** em ambiente de produção
- [ ] Alertas de variação extrema via **e-mail/Telegram**
- [ ] Exportação para **Power BI** via conector ODBC

---

## 👤 Autor

**[Seu Nome]**
- LinkedIn: [linkedin.com/in/seu-perfil](https://linkedin.com)
- E-mail: seuemail@email.com

---

> Projeto desenvolvido como parte do portfólio para Engenharia de Dados
=======
# pipeline-financeiro-b3
Pipeline ETL de ações da B3 — Python, pandas, SQLite, yfinance
>>>>>>> f79c1699357edde622295dbbb1f5fab4a9d5b1d4
