# Painel de Previsão de Preços de Ações

Painel web que prevê o preço de uma ação com um modelo que se mantém atualizado sozinho.
O projeto simula um ciclo de MLOps em pequena escala: coleta dados de mercado, treina, registra
cada versão do modelo e serve a previsão por uma API. A ação acompanhada é a ITUB4.SA.

## Como funciona

1. **Agendamento:** o Flask-APScheduler retreina o modelo em segundo plano, para ele acompanhar os dados novos.
2. **Treinamento:** a aplicação baixa o histórico com o `yfinance` e treina uma regressão linear com 4 variáveis técnicas.
3. **Versionamento:** cada treino registra no MLflow o erro quadrático médio (MSE) e o modelo gerado.
4. **Serviço:** o Flask carrega o modelo salvo e expõe a previsão para o painel.

## Tecnologias

- Python e Flask (Application Factory)
- pandas e scikit-learn
- yfinance para os dados de mercado
- MLflow para rastrear e versionar os modelos
- Flask-APScheduler para o retreino automático
- Chart.js para os gráficos
- Pipenv

## Como rodar

1. Clone o repositório e instale as dependências:

   ```bash
   git clone https://github.com/Glawther/Preditor_de_valor.git
   cd Preditor_de_valor
   pipenv install
   ```

2. Inicie a aplicação, que sobe o painel e o agendador:

   ```bash
   pipenv run python run.py
   ```

3. Abra `http://127.0.0.1:5000/`.

Para ver o histórico de treinos e comparar versões do modelo, abra o painel do MLflow em outro terminal:

```bash
pipenv run mlflow ui --port 5001
```

Ele fica em `http://127.0.0.1:5001`.

## Rotas

| Rota | Método | O que faz |
| --- | --- | --- |
| `/` | GET | Painel |
| `/api/predict` | GET | Devolve a previsão do modelo atual |
| `/api/retrain` | POST | Retreina o modelo na hora |

## Observação

Projeto de estudo. As previsões não são recomendação de investimento.
