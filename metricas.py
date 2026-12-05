from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import pandas as pd

RAIZ = Path(__file__).resolve().parent
BRUTO = RAIZ / "dados" / "sales.csv"
LIMPO = RAIZ / "dados" / "vendas_limpas.csv"


def preparar(origem=BRUTO, destino=LIMPO):
    df = pd.read_csv(origem, dtype={"pedido": str, "cliente": str})
    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="raise")
    df["status"] = df["status"].str.strip().str.casefold()
    df["categoria"] = df["categoria"].str.strip()
    df = df.drop_duplicates().copy()
    if df.isna().any().any() or not df["status"].isin(["concluído", "cancelado"]).all():
        raise ValueError("Há campos vazios ou status desconhecidos na base.")
    if df["pedido"].duplicated().any():
        raise ValueError("A base deve ter uma linha por pedido. Verifique pedidos conflitantes.")
    if (df[["quantidade", "preco_unitario"]] < 0).any().any():
        raise ValueError("Quantidade e preço devem ser não negativos.")
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    df.to_csv(destino, index=False, sep=";", decimal=",", date_format="%Y-%m-%d")


def carregar():
    if not LIMPO.exists():
        preparar()
    return pd.read_csv(LIMPO, sep=";", decimal=",", parse_dates=["data"], dtype={"pedido": str, "cliente": str})


def concluidos(df):
    return df.loc[df["status"].eq("concluído")]


def receita_total(df):
    return round(float(concluidos(df)["receita"].sum()), 2)


def pedidos(df):
    return int(len(concluidos(df)))


def media_monetaria(receita, denominador):
    if not denominador:
        return None
    media = Decimal(str(receita)) / Decimal(int(denominador))
    return float(media.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def ticket_medio(df):
    return media_monetaria(receita_total(df), pedidos(df))


def clientes_unicos(df):
    return int(concluidos(df)["cliente"].nunique())


def taxa_cancelamento(df):
    return round(100 * float(df["status"].eq("cancelado").mean()), 2) if len(df) else None


def receita_por_cliente(df):
    return media_monetaria(receita_total(df), clientes_unicos(df))


def receita_mensal(df):
    vendas = concluidos(df)
    return vendas.groupby(vendas["data"].dt.to_period("M").astype(str))["receita"].sum().round(2).rename_axis("mês").reset_index()


METRICAS = {
    "receita_total": (receita_total, "Receita total", "R$", "Soma em reais dos pedidos concluídos."),
    "pedidos": (pedidos, "Pedidos concluídos", "", "Contagem de pedidos concluídos."),
    "ticket_medio": (ticket_medio, "Ticket médio", "R$", "Receita por pedido concluído."),
    "clientes_unicos": (clientes_unicos, "Clientes únicos", "", "Clientes distintos que concluíram pelo menos um pedido."),
    "taxa_cancelamento": (taxa_cancelamento, "Taxa de cancelamento", "%", "Percentual de pedidos cancelados entre todos os pedidos do recorte."),
    "receita_por_cliente": (receita_por_cliente, "Receita por cliente", "R$", "Receita média em reais por cliente distinto que concluiu pedidos."),
}


def formatar(valor, unidade):
    if valor is None:
        return "Sem base de cálculo"
    if not unidade:
        return str(int(valor))
    texto = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}" if unidade == "R$" else f"{texto}%"


if __name__ == "__main__":
    preparar()
