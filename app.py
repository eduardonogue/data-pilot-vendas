import os
import plotly.express as px
import requests
import streamlit as st
from dotenv import load_dotenv
from agente import responder
from metricas import METRICAS, RAIZ, carregar, formatar, receita_mensal

load_dotenv(RAIZ / ".env")
st.set_page_config(page_title="Data Pilot · Vendas", layout="wide")
df = carregar()
st.sidebar.title("Data Pilot")
pagina = st.sidebar.radio("Navegação", ["Painel", "Conversa com os dados"])
categoria = st.sidebar.selectbox("Categoria", ["Todas", *sorted(df.categoria.unique())])
recorte = df if categoria == "Todas" else df.loc[df.categoria.eq(categoria)]
if pagina == "Painel":
    st.title("Vendas da loja")
    st.caption(f"{categoria} · {df.data.min():%d/%m/%Y} a {df.data.max():%d/%m/%Y} · Dados de demonstração")
    for coluna, (_, (calcular, titulo, unidade, _)) in zip(st.columns(3) + st.columns(3), METRICAS.items()):
        coluna.metric(titulo, formatar(calcular(recorte), unidade))
    mensal = receita_mensal(recorte)
    fig = px.bar(mensal, x="mês", y="receita", title="Receita mensal dos pedidos concluídos",
                 labels={"receita":"Receita (R$)", "mês":"Mês"}, color_discrete_sequence=["#247c70"])
    fig.update_layout(xaxis_type="category")
    st.plotly_chart(fig, width="stretch")
else:
    st.title("Conversa com os dados")
    st.caption(f"Categoria atual · {categoria}")
    if not os.getenv("OPENROUTER_API_KEY"):
        st.info("O chat livre usa uma chave do OpenRouter no arquivo .env. Explore as mesmas funções abaixo na demonstração local.")
        escolha = st.selectbox("Métrica para consultar", METRICAS, format_func=lambda nome: METRICAS[nome][1])
        funcao, titulo, unidade, _ = METRICAS[escolha]
        st.metric(titulo, formatar(funcao(recorte), unidade))
        st.caption(f"Função executada · {escolha}")
    else:
        historico = st.session_state.setdefault("conversas", {}).setdefault(categoria, [])
        for papel, texto in historico:
            st.chat_message(papel).write(texto)
        pergunta = st.chat_input("Qual foi a receita média por cliente?", max_chars=600)
        if pergunta:
            st.chat_message("user").write(pergunta)
            historico.append(("user", pergunta))
            try:
                with st.spinner("Consultando as métricas…"):
                    texto, fatos = responder(pergunta, recorte, categoria)
                resposta = "\n\n".join([texto] + [f"**{f['metrica']}** · {f['resultado']} (`{f['ferramenta']}`)" for f in fatos])
            except (requests.RequestException, KeyError, IndexError, ValueError):
                resposta = "Não foi possível concluir a consulta ao modelo. Confira a chave, a disponibilidade do provedor e o suporte a ferramentas."
            historico.append(("assistant", resposta))
            st.chat_message("assistant").write(resposta)
