# Dashboard Logístico - AMT01

Projeto desenvolvido para o desafio **AMT01: Visualização de dados - dashboards**.

O objetivo é criar um dashboard funcional para monitoramento de atrasos em entregas logísticas, com indicadores, filtros, gráficos, ranking de entregas críticas e explicação da lógica utilizada.

## Estrutura do projeto

```text
dashboard-logistico-vivo/
├── app.py
├── requirements.txt
├── README.md
├── resposta_formulario.txt
├── data/
│   └── entregas.csv
└── .streamlit/
    └── config.toml
```

## Como rodar no Visual Studio Code

1. Abra a pasta do projeto no VS Code.
2. Abra o terminal.
3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Rode o dashboard:

```bash
streamlit run app.py
```

5. O dashboard abrirá no navegador em um endereço parecido com:

```text
http://localhost:8501
```

Esse link local serve apenas para teste. Para entregar no formulário, publique o projeto no Streamlit Community Cloud e use o link público gerado.

## Como publicar

1. Crie um repositório no GitHub.
2. Envie todos os arquivos deste projeto.
3. Acesse o Streamlit Community Cloud.
4. Crie um novo app conectado ao repositório.
5. Selecione o arquivo principal `app.py`.
6. Publique o app.
7. Teste o link em uma aba anônima antes de enviar.

## Lógica do dashboard

Uma entrega está atrasada quando:

```text
dias_reais > prazo_dias
```

O cálculo de atraso é:

```text
dias_atraso = dias_reais - prazo_dias
```

Quando não há atraso, o valor de `dias_atraso` é considerado zero.

Critérios de prioridade:

- Crítica: atraso maior ou igual a 5 dias
- Alta: atraso entre 3 e 4 dias
- Média: atraso entre 1 e 2 dias
- Normal: sem atraso
