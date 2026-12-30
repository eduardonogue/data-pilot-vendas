# Data Pilot · Vendas

Painel de vendas e chat em português sobre o mesmo recorte de dados. O painel apresenta receita mensal e seis indicadores. No chat, o modelo do OpenRouter escolhe uma função e a aplicação executa o cálculo em Python. O valor exibido ao lado do nome da ferramenta vem diretamente dessa função.

![Receita mensal de pedidos concluídos, de janeiro a junho de 2025. Abril teve o maior valor, R$ 433,80.](receita-mensal.svg)

**Experimente sem chave de API.** Abra o painel, escolha **Livros** e confira a receita por cliente na consulta demonstrativa. O resultado esperado é **R$ 89,73**. Para testar outras perguntas, configure o chat conforme as instruções abaixo.

[Interface](app.py) · [Cálculos](metricas.py) · [Agente](agente.py) · [Dados de exemplo](dados/vendas_limpas.csv)

## Executar

Use Python 3.12. Na pasta do projeto, execute:

```text
python -m venv .venv
```

Ative o ambiente com `.venv\Scripts\activate` no Windows ou `source .venv/bin/activate` no macOS e Linux. Depois, execute:

```text
python -m pip install -r requirements.txt
python metricas.py
python -m streamlit run app.py
```

O painel e a consulta demonstrativa funcionam localmente. Para usar perguntas livres, copie `.env.example` para `.env`, configure `OPENROUTER_API_KEY` e reinicie o Streamlit. O modelo padrão é `openrouter/free`. O provedor precisa oferecer suporte a chamadas de ferramentas. O chat envia ao provedor a pergunta, a categoria e as métricas calculadas. A tabela de vendas permanece local.

## Dados e regras de cálculo

A amostra fictícia em [dados/sales.csv](dados/sales.csv) foi criada para este projeto. Representa pedidos de uma loja entre janeiro e junho de 2025, com um registro por pedido. A limpeza padroniza o status, converte datas, remove uma linha duplicada e multiplica a quantidade pelo preço unitário. O arquivo [dados/vendas_limpas.csv](dados/vendas_limpas.csv) usa ponto e vírgula entre campos e vírgula decimal.

| Ferramenta | Cálculo no filtro atual |
|---|---|
| `receita_total` | Soma do valor dos pedidos concluídos |
| `pedidos` | Quantidade de pedidos concluídos |
| `ticket_medio` | Receita dividida pelos pedidos concluídos |
| `clientes_unicos` | Clientes distintos com compra concluída |
| `taxa_cancelamento` | Pedidos cancelados divididos pelo total de pedidos |
| `receita_por_cliente` | Receita por cliente distinto com compra concluída |

A melhoria escolhida foi **receita por cliente**. Um cliente que fez mais de um pedido entra uma vez no denominador. Para conferir o resultado, selecione **Livros** e compare o cartão do painel com a resposta a “Qual foi a receita média por cliente?”. A amostra tem R$ 358,90 em livros vendidos a quatro clientes, ou R$ 89,73 por cliente com arredondamento comercial. Os dois menus usam a mesma função.

As perguntas do chat consultam a categoria escolhida na barra lateral e todos os meses da amostra. Cada consulta é independente. Se o provedor estiver indisponível, o painel e a consulta demonstrativa continuam acessíveis.
