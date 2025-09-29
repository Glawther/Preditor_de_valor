# 📈 Painel de Previsão de Preços de Ações (MLOps com Flask)

Este projeto demonstra um pipeline completo de Machine Learning (MLOps) integrado a um painel web interativo. O sistema treina um modelo de Regressão Linear para prever preços de ações com base em dados históricos do mercado (usando 4 features técnicas).

## 💡 Arquitetura e Fluxo MLOps

O projeto é estruturado para simular um ciclo de MLOps:

1.  **Orquestração (APScheduler):** O agendador garante que o modelo se retreine automaticamente em segundo plano para capturar novos dados e evitar a "deriva".
2.  **Treinamento:** A API dispara a função de coleta (`yfinance`) e treinamento (`scikit-learn`) que usa 4 features preditivas.
3.  **Versionamento (MLflow):** Cada ciclo de treinamento registra métricas (MSE) e o modelo serializado, permitindo rastrear o desempenho de cada versão.
4.  **Serviço:** O Flask carrega o melhor modelo salvo (`.pkl`) e expõe um endpoint de previsão para o frontend.

## 🚀 Tecnologias Utilizadas

- **Backend/API:** Python 3.x, Flask (Factory Pattern).
- **Machine Learning:** Pandas, Scikit-learn.
- **Coleta de Dados:** YFinance (Dados de Ações Brasileiras - ITUB4.SA).
- **MLOps:** **MLflow** (Rastreamento e Versionamento) e **Flask-APScheduler** (Agendamento de Treinamento).
- **Frontend:** Chart.js (Visualização de Séries Temporais).
- **Gerenciamento de Dependências:** Pipenv.

## ⚙️ Instalação e Execução

Siga os passos abaixo na raiz do projeto para configurar e rodar a aplicação.

### 1. Clonar o Repositório e Instalar Dependências

```bash
# 1. Clonar
git clone [https://github.com/seuusuario/preditor-de-precos.git](https://github.com/seuusuario/preditor-de-precos.git)
cd preditor-de-precos

# 2. Instalar todas as dependências do Pipfile.lock e criar o ambiente virtual
pipenv install

2. Treinar e Versionar o Modelo (Passo Inicial MLOps)
Você deve executar o script de treinamento pelo menos uma vez para criar o modelo (.pkl) e os arquivos de rastreamento do MLflow.

Bash

# Entra no shell do ambiente virtual
pipenv shell

# Executa o script de treinamento
python data_prep.py
3. Rodar a Aplicação (Frontend e Agendador)
Inicie o servidor Flask e o Agendador MLOps:

Bash

python run.py
Acesse a API e o painel em http://127.0.0.1:5000/.

4. Acessar o Painel de MLOps (Versionamento de Modelos)
Para ver o histórico de treinamento, o MSE e comparar versões do modelo:

Mantenha o servidor Flask rodando em uma janela (porta 5000).

Abra um novo terminal e execute o MLflow em uma porta diferente (5001):

Bash

# Não precisa de pipenv shell, o 'pipenv run' cuida disso
pipenv run mlflow ui --port 5001
Acesse o painel do MLflow em http://127.0.0.1:5001.