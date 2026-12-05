import json
import os
import requests
from metricas import METRICAS, formatar


def chamar_modelo(mensagens, **opcoes):
    resposta = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
        json={"model": os.getenv("OPENROUTER_MODEL") or "openrouter/free", "messages": mensagens, **opcoes},
        timeout=(10, 45),
    )
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]


def responder(pergunta, df, categoria, modelo=chamar_modelo):
    ferramentas = [
        {"type": "function", "function": {"name": nome, "description": descricao,
         "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}}
        for nome, (_, _, _, descricao) in METRICAS.items()
    ]
    mensagens = [
        {"role": "system", "content": (
            "Responda em português sobre as métricas da loja. As ferramentas operam no filtro de categoria "
            f"atual ({categoria}) e em todo o período da amostra. Para uma pergunta que exige outro filtro, "
            "um dado indisponível ou conhecimento externo, explique a limitação sem inventar valores. "
            "Para toda pergunta sobre uma métrica suportada, chame a ferramenta correspondente.")},
        {"role": "user", "content": pergunta},
    ]
    pedido = modelo(mensagens, tools=ferramentas, tool_choice="auto")
    chamadas = pedido.get("tool_calls") or []
    if not chamadas:
        return "Não foi selecionada uma métrica. Pergunte sobre receita, pedidos, clientes, ticket ou cancelamentos no filtro atual.", []
    mensagens.append({"role": "assistant", "content": pedido.get("content"), "tool_calls": chamadas})
    resultados = []
    for chamada in chamadas:
        funcao = chamada["function"]
        nome = funcao["name"]
        if nome not in METRICAS or json.loads(funcao.get("arguments") or "{}") != {}:
            raise ValueError("O modelo solicitou uma operação fora das métricas do painel.")
        calcular, titulo, unidade, _ = METRICAS[nome]
        valor = calcular(df)
        fato = {"ferramenta": nome, "metrica": titulo, "resultado": formatar(valor, unidade), "categoria": categoria}
        resultados.append(fato)
        mensagens.append({"role": "tool", "tool_call_id": chamada["id"], "content": json.dumps(fato, ensure_ascii=False)})
    mensagens.append({"role": "user", "content": "Explique em uma frase o significado das métricas calculadas. Os valores já são exibidos diretamente. Não repita números nem faça comparações não calculadas."})
    explicacao = "Os valores abaixo foram calculados sobre a categoria selecionada."
    try:
        texto = modelo(mensagens).get("content") or ""
        if texto.strip() and not any(c.isdigit() for c in texto):
            explicacao = texto.strip()
    except (requests.RequestException, KeyError, IndexError, ValueError):
        pass  # Os resultados locais continuam disponíveis se a explicação falhar.
    return explicacao, resultados
