# preditor_de_precos/routes.py

from flask import Blueprint, render_template, request, jsonify
import joblib
import json
import numpy as np
import os
import datetime as dt

# NOVAS IMPORTAÇÕES NECESSÁRIAS PARA TREINAMENTO DIRETO
import pandas as pd
import yfinance as yf
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import requests_cache

# Configurações
TICKER = "ITUB4.SA" 
MODEL_FILE = 'modelo_previsao.pkl'
METADATA_FILE = 'model_metadata.json'
requests_cache.install_cache('yfinance_cache', expire_after='6h')

main_bp = Blueprint('main', __name__)

# --- FUNÇÃO AUXILIAR: TREINA E SALVA O MODELO ---
def train_and_save_model():
    """Coleta dados, treina o modelo de 4 features e salva no disco."""
    END_DATE = dt.datetime.now()
    START_DATE = END_DATE - dt.timedelta(days=365*2)
    
    print(f"\n[ML-TRAINING] Buscando dados para {TICKER}...")

    try:
        dados = yf.download(TICKER, start=START_DATE, end=END_DATE, progress=False)
    except Exception as e:
        print(f"[ERRO ML] Falha ao baixar dados: {e}")
        return False

    # Engenharia de Features (4 Features)
    dados['Preco_Anterior'] = dados['Close'].shift(1)
    dados['Volume_Anterior'] = dados['Volume'].shift(1)
    dados['Amplitude'] = dados['High'] - dados['Low']
    dados['Retorno'] = dados['Close'].pct_change() * 100
    dados.dropna(inplace=True) 

    if dados.empty:
        print("[ERRO ML] Dados insuficientes após limpeza.")
        return False
        
    y = dados['Close']
    X = dados[['Preco_Anterior', 'Volume_Anterior', 'Amplitude', 'Retorno']]

    # Treinamento (usando todos os dados limpos para o modelo final)
    modelo = LinearRegression()
    modelo.fit(X, y)
    
    # Salvar o Modelo e Metadados (tipagem segura)
    try:
        joblib.dump(modelo, MODEL_FILE)
        
        metadata = {
            'ticker': TICKER,
            'ultimo_preco': float(dados['Close'].iloc[-1]),
            'data_ultimo_preco': dados.index[-1].strftime('%Y-%m-%d')
        }
        with open(METADATA_FILE, 'w') as f:
            json.dump(metadata, f, indent=4)
            
        print("[ML-TRAINING] Modelo e metadados salvos com sucesso.")
        return True

    except Exception as e:
        print(f"[ERRO ML] Falha ao salvar modelo/metadata: {e}")
        return False

# --- ROTA PRINCIPAL (FRONTEND) ---
@main_bp.route('/')
def home():
    # Garante que o modelo existe na inicialização (se não, treina)
    if not os.path.exists(MODEL_FILE):
        train_and_save_model()
        
    return render_template('predict.html')

# --- ROTA DA API DE RETREINAMENTO ---
@main_bp.route('/api/retrain', methods=['POST'])
def retrain():
    # Chama a função de treinamento e verifica o resultado
    if train_and_save_model():
        return jsonify({'status': 'sucesso', 'mensagem': 'Modelo atualizado com sucesso!'})
    else:
        return jsonify({
            'status': 'erro', 
            'mensagem': 'Falha crítica ao treinar. Verifique o console do servidor.'
        }), 500

# --- ROTA DA API DE PREVISÃO ---
@main_bp.route('/api/predict', methods=['GET'])
def predict():
    if not os.path.exists(MODEL_FILE) or not os.path.exists(METADATA_FILE):
        return jsonify({
            'erro': 'Modelo não encontrado.', 
            'mensagem': 'O servidor precisa treinar o modelo. Recarregue a página.'
        }), 500

    try:
        # 1. Carregar o modelo e metadados
        modelo = joblib.load(MODEL_FILE)
        with open(METADATA_FILE, 'r') as f:
            metadata = json.load(f)
            
        ultimo_preco = metadata['ultimo_preco']
        
        # Features assumidas (0.0 para as features não-preço)
        volume_prev = 0.0
        amplitude_prev = 0.0
        retorno_prev = 0.0
        
        try:
            dias = int(request.args.get('dias', 5)) 
            if dias <= 0: dias = 5
        except ValueError:
            dias = 5
        
        previsoes = []
        preco_atual = ultimo_preco
        
        # 2. Fazer previsões sequenciais (requer 4 valores de entrada)
        for i in range(dias):
            
            # Array de 4 features: [Preco_Atual, Volume, Amplitude, Retorno]
            input_features = np.array([
                float(preco_atual), 
                volume_prev, 
                amplitude_prev, 
                retorno_prev
            ]).reshape(1, -1)
            
            # Previsão
            prox_preco = modelo.predict(input_features)[0] 
            
            previsoes.append(float(prox_preco)) 
            
            # Atualiza o preço para a próxima iteração
            preco_atual = prox_preco 

        # 3. Retorna o resultado
        return jsonify({
            'ticker': metadata['ticker'],
            'data_inicial': metadata['data_ultimo_preco'],
            'previsoes': [round(p, 2) for p in previsoes],
            'ultimo_preco': round(metadata['ultimo_preco'], 2)
        })

    except Exception as e:
        print("\n" + "="*50)
        print(f"ERRO CRÍTICO NA API /API/PREDICT: {e}")
        print("="*50 + "\n")
        
        return jsonify({
            'erro': 'Erro interno no servidor.',
            'mensagem': f'Erro: {str(e)}'
        }), 500