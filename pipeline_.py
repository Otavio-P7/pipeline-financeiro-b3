"""
Pipeline de Dados do Mercado Financeiro Brasileiro
Projeto de Engenharia de Dados
Autor: [Otavio Felipe Pizzetti]
Descrição: ETL completo de ações da B3 via yfinance → pandas → SQLite
"""

import yfinance as yf
import pandas as pd
import numpy as np
import sqlite3
import os
from datetime import datetime

# ─────────────────────────────────────────────────
# CONFIGURAÇÕES
# ─────────────────────────────────────────────────
ACOES      = ["PETR4.SA", "VALE3.SA", "ITUB4.SA", "BBDC4.SA", "WEGE3.SA"]
DATA_INICIO = "2023-01-01"
DATA_FIM    = "2024-12-31"
DB_PATH     = "mercado_financeiro.db"


# ─────────────────────────────────────────────────
# DADOS SIMULADOS — fallback sem internet
# Usa Movimento Browniano Geométrico (GBM), modelo
# padrão de precificação em finanças quantitativas
# ─────────────────────────────────────────────────
def gerar_dados_simulados() -> pd.DataFrame:
    np.random.seed(42)
    datas = pd.bdate_range(start=DATA_INICIO, end=DATA_FIM)

    params = {
        "PETR4.SA": {"preco_inicial": 27.0, "mu": 0.18, "sigma": 0.35},
        "VALE3.SA": {"preco_inicial": 88.0, "mu": 0.12, "sigma": 0.30},
        "ITUB4.SA": {"preco_inicial": 25.0, "mu": 0.22, "sigma": 0.25},
        "BBDC4.SA": {"preco_inicial": 16.0, "mu": 0.08, "sigma": 0.28},
        "WEGE3.SA": {"preco_inicial": 39.0, "mu": 0.25, "sigma": 0.22},
    }

    frames = []
    dt = 1 / 252  # fração de ano por pregão

    for ticker, p in params.items():
        n = len(datas)
        retornos = np.random.normal(
            (p["mu"] - 0.5 * p["sigma"] ** 2) * dt,
            p["sigma"] * np.sqrt(dt),
            n
        )
        precos   = p["preco_inicial"] * np.exp(np.cumsum(retornos))
        ruido    = np.random.uniform(0.005, 0.025, n)
        abertura = precos * (1 + np.random.uniform(-0.01, 0.01, n))
        maxima   = precos * (1 + ruido)
        minima   = precos * (1 - ruido)
        volume   = np.random.randint(10_000_000, 80_000_000, n)

        frames.append(pd.DataFrame({
            "Date":   datas,
            "Open":   abertura.round(2),
            "High":   maxima.round(2),
            "Low":    minima.round(2),
            "Close":  precos.round(2),
            "Volume": volume,
            "Ticker": ticker
        }))

    return pd.concat(frames, ignore_index=True)


# ─────────────────────────────────────────────────
# ETAPA 1 — EXTRAÇÃO
# ─────────────────────────────────────────────────
def extrair_dados() -> pd.DataFrame:
    print(f"\n{'='*55}")
    print("  ETAPA 1 — Extração de dados")
    print(f"{'='*55}")
    print(f"  Ações  : {', '.join(ACOES)}")
    print(f"  Período: {DATA_INICIO} → {DATA_FIM}")

    try:
        raw = yf.download(
            ACOES, start=DATA_INICIO, end=DATA_FIM,
            group_by="ticker", auto_adjust=True,
            progress=False, timeout=10
        )
        frames = []
        for ticker in ACOES:
            try:
                df_t = raw[ticker].copy()
                if df_t.empty:
                    raise ValueError("vazio")
                df_t["Ticker"] = ticker
                frames.append(df_t.reset_index())
            except Exception:
                pass

        if frames:
            df = pd.concat(frames, ignore_index=True)
            print(f"  ✓ [API] {len(df):,} registros coletados")
            return df
        raise ValueError("Sem dados da API")

    except Exception as e:
        print(f"  ⚠  API indisponível ({e})")
        print("  → Fallback: dados simulados via GBM")
        df = gerar_dados_simulados()
        print(f"  ✓ [SIMULADO] {len(df):,} registros gerados")
        return df


# ─────────────────────────────────────────────────
# ETAPA 2 — TRANSFORMAÇÃO
# ─────────────────────────────────────────────────
def transformar_dados(df: pd.DataFrame) -> tuple:
    print(f"\n{'='*55}")
    print("  ETAPA 2 — Transformação com pandas")
    print(f"{'='*55}")

    df.columns = [c.strip() for c in df.columns]
    df = df.rename(columns={
        "Date":"data","Open":"abertura","High":"maxima",
        "Low":"minima","Close":"fechamento","Volume":"volume","Ticker":"ticker"
    })
    df["data"] = pd.to_datetime(df["data"])
    df = df.dropna(subset=["fechamento","volume"])
    df = df.sort_values(["ticker","data"]).reset_index(drop=True)
    print("  ✓ Limpeza e padronização de colunas")

    grp = df.groupby("ticker")
    df["retorno_diario_pct"] = grp["fechamento"].pct_change() * 100
    df["mm20"]               = grp["fechamento"].transform(lambda x: x.rolling(20,1).mean())
    df["mm50"]               = grp["fechamento"].transform(lambda x: x.rolling(50,1).mean())
    df["volatilidade_30d"]   = grp["retorno_diario_pct"].transform(lambda x: x.rolling(30,5).std())
    df["amplitude"]          = (df["maxima"] - df["minima"]).round(4)
    df["acima_mm20"]         = (df["fechamento"] > df["mm20"]).astype(int)
    df["ano"]                = df["data"].dt.year
    df["mes"]                = df["data"].dt.month

    for col in ["fechamento","abertura","maxima","minima","mm20","mm50",
                "retorno_diario_pct","volatilidade_30d"]:
        df[col] = df[col].round(4)

    print("  ✓ Indicadores: retorno diário, MM20, MM50, volatilidade 30d, amplitude")

    resumo = df.groupby("ticker").agg(
        preco_medio        =("fechamento",        "mean"),
        preco_min          =("fechamento",        "min"),
        preco_max          =("fechamento",        "max"),
        retorno_medio_pct  =("retorno_diario_pct","mean"),
        volatilidade_media =("volatilidade_30d",  "mean"),
        volume_total       =("volume",            "sum"),
        volume_medio_dia   =("volume",            "mean"),
        total_pregoes      =("data",              "count"),
        data_inicio        =("data",              "min"),
        data_fim           =("data",              "max"),
    ).reset_index()

    resumo["sharpe_proxy"] = resumo["retorno_medio_pct"] / resumo["volatilidade_media"]
    for col in ["preco_medio","preco_min","preco_max","retorno_medio_pct",
                "volatilidade_media","sharpe_proxy"]:
        resumo[col] = resumo[col].round(4)

    print("  ✓ Tabela resumo com Sharpe Proxy gerada")
    return df, resumo


# ─────────────────────────────────────────────────
# ETAPA 3 — CARGA (SQLite)
# ─────────────────────────────────────────────────
def carregar_banco(df_precos: pd.DataFrame, df_resumo: pd.DataFrame):
    print(f"\n{'='*55}")
    print("  ETAPA 3 — Carga no SQLite")
    print(f"{'='*55}")

    conn = sqlite3.connect(DB_PATH)
    cur  = conn.cursor()

    df_precos.to_sql("precos", conn, if_exists="replace", index=False)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_ticker_data ON precos (ticker, data)")
    print(f"  ✓ Tabela 'precos'        → {len(df_precos):,} linhas")

    df_resumo.to_sql("resumo_acoes", conn, if_exists="replace", index=False)
    print(f"  ✓ Tabela 'resumo_acoes'  → {len(df_resumo)} linhas")

    log = pd.DataFrame([{
        "executado_em":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_registros": len(df_precos),
        "acoes":           df_precos["ticker"].nunique(),
        "data_inicio":     str(df_precos["data"].min().date()),
        "data_fim":        str(df_precos["data"].max().date()),
        "status":          "SUCESSO"
    }])
    log.to_sql("log_execucao", conn, if_exists="append", index=False)
    print("  ✓ Tabela 'log_execucao'  → log registrado")

    conn.commit()
    conn.close()
    print(f"\n  Banco salvo em: {os.path.abspath(DB_PATH)}")


# ─────────────────────────────────────────────────
# ETAPA 4 — ANÁLISES SQL
# ─────────────────────────────────────────────────
def executar_analises():
    print(f"\n{'='*55}")
    print("  ETAPA 4 — Análises em SQL")
    print(f"{'='*55}")

    conn = sqlite3.connect(DB_PATH)

    queries = {
        "Ranking Risco x Retorno (Sharpe Proxy)": """
            SELECT ticker,
                   ROUND(retorno_medio_pct,  4) AS retorno_medio_pct,
                   ROUND(volatilidade_media, 4) AS volatilidade,
                   ROUND(sharpe_proxy,       4) AS sharpe_proxy
              FROM resumo_acoes
             ORDER BY sharpe_proxy DESC
        """,
        "Top 10 pregões com maior volume — PETR4": """
            SELECT DATE(data)                   AS data,
                   ROUND(fechamento, 2)         AS fechamento,
                   ROUND(retorno_diario_pct, 2) AS retorno_pct,
                   CAST(volume AS INTEGER)       AS volume
              FROM precos
             WHERE ticker = 'PETR4.SA'
             ORDER BY volume DESC
             LIMIT 10
        """,
        "Dias com variação extrema (> 3%)": """
            SELECT ticker,
                   DATE(data)                   AS data,
                   ROUND(fechamento, 2)         AS fechamento,
                   ROUND(retorno_diario_pct, 2) AS retorno_pct
              FROM precos
             WHERE ABS(retorno_diario_pct) > 3
             ORDER BY ABS(retorno_diario_pct) DESC
             LIMIT 12
        """,
        "Retorno acumulado total por ação": """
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
             ORDER BY retorno_acumulado_pct DESC
        """,
        "Média mensal de fechamento — VALE3 (2023)": """
            SELECT strftime('%Y-%m', data)    AS mes,
                   ROUND(AVG(fechamento), 2)  AS media_fechamento,
                   ROUND(MIN(fechamento), 2)  AS minima_mes,
                   ROUND(MAX(fechamento), 2)  AS maxima_mes,
                   ROUND(SUM(volume)/1e6, 1)  AS volume_MM
              FROM precos
             WHERE ticker = 'VALE3.SA' AND ano = 2023
             GROUP BY mes
             ORDER BY mes
        """
    }

    for titulo, sql in queries.items():
        print(f"\n  ┌─ {titulo}")
        resultado = pd.read_sql_query(sql, conn)
        print(resultado.to_string(index=False))

    conn.close()


# ─────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────
def main():
    print("\n" + "═"*55)
    print("  Pipeline Financeiro | Ações B3")
    print("═"*55)

    df_raw            = extrair_dados()
    df_precos, df_res = transformar_dados(df_raw)
    carregar_banco(df_precos, df_res)
    executar_analises()

    print(f"\n{'═'*55}")
    print("  Pipeline concluído com sucesso!")
    print("  Banco   : mercado_financeiro.db")
    print("  Tabelas : precos | resumo_acoes | log_execucao")
    print(f"{'═'*55}\n")


if __name__ == "__main__":
    main()
