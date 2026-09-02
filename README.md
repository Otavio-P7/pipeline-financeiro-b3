# 📈 Pipeline Financeiro B3

Pipeline ETL para coleta, transformação, armazenamento e análise de dados históricos de ações brasileiras. O projeto utiliza Python, pandas, yfinance, SQLite e SQL, com um dashboard interativo desenvolvido em Streamlit.

## 🎯 Objetivo

Demonstrar um fluxo de dados completo, desde a extração até a apresentação dos resultados:

```text
Yahoo Finance → pandas → SQLite → SQL → Streamlit
   Extração    Transformação  Carga   Análise  Visualização
```

## ✨ Funcionalidades

- Coleta de dados históricos de ações da B3 com yfinance
- Tratamento e padronização dos dados com pandas
- Cálculo de médias móveis, retornos e volatilidade
- Persistência em banco de dados SQLite
- Consultas SQL para análise de risco, retorno e volume
- Registro das execuções do pipeline
- Dashboard interativo com Streamlit
- Geração de dados simulados como alternativa quando não há conexão

## 📊 Ações monitoradas

| Ticker | Empresa | Setor |
|---|---|---|
| PETR4.SA | Petrobras | Energia |
| VALE3.SA | Vale | Mineração |
| ITUB4.SA | Itaú Unibanco | Financeiro |
| BBDC4.SA | Bradesco | Financeiro |
| WEGE3.SA | WEG | Indústria |

## 🛠️ Tecnologias

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1?style=flat-square&logo=mysql&logoColor=white)

## 🚀 Como executar

### Pré-requisitos

- Python 3.10 ou superior
- pip

### Instalação

```bash
git clone https://github.com/Otavio-P7/pipeline-financeiro-b3.git
cd pipeline-financeiro-b3
pip install -r requirements.txt
```

### Executar o pipeline

```bash
python pipeline_.py
```

### Abrir o dashboard

```bash
streamlit run dashboard.py
```

> O pipeline tenta coletar dados reais pelo Yahoo Finance. Sem conexão, utiliza dados simulados por Movimento Browniano Geométrico para permitir a demonstração do fluxo.

## 🔧 Indicadores calculados

- Retorno percentual diário
- Médias móveis de 20 e 50 pregões
- Volatilidade de 30 dias
- Amplitude diária
- Indicador de preço acima da média móvel
- Proxy de Sharpe para comparação entre risco e retorno

## 🗄️ Banco de dados

O pipeline gera o arquivo `mercado_financeiro.db` com três tabelas principais:

| Tabela | Conteúdo |
|---|---|
| `precos` | Dados OHLCV e indicadores por pregão |
| `resumo_acoes` | Métricas consolidadas por ação |
| `log_execucao` | Histórico e auditoria das execuções |

## 📁 Estrutura do projeto

```text
pipeline-financeiro-b3/
├── pipeline_.py          # Extração, transformação, carga e análises
├── dashboard.py          # Dashboard interativo em Streamlit
├── requirements.txt      # Dependências do projeto
└── README.md             # Documentação
```

## 🗺️ Próximas melhorias

- [x] Dashboard interativo com Streamlit
- [ ] Agendamento automático do pipeline
- [ ] Migração para PostgreSQL em ambiente de produção
- [ ] Alertas de variação extrema
- [ ] Integração com Power BI

## 👤 Autor

**Otavio Felipe Pizzetti**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Otavio_Pizzetti-0A66C2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/otavio-felipe-pizzetti/)
