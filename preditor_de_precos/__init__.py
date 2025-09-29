# preditor_de_precos/__init__.py

from flask import Flask
from flask_apscheduler import APScheduler # NOVO: Para agendamento
import os

# Função para agendar: Importamos a função de treinamento
from .routes import train_and_save_model 

class Config:
    # Configurações básicas do scheduler
    SCHEDULER_API_ENABLED = True
    SCHEDULER_JOBSTORES = {
        'default': {'type': 'memory'} # Armazena jobs na memória
    }
    SCHEDULER_EXECUTORS = {
        'default': {'type': 'threadpool', 'max_workers': 5}
    }

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config()) # Carrega a configuração do scheduler
    app.config['SECRET_KEY'] = 'chave_secreta_para_seguranca'

    # --- Inicialização do Scheduler ---
    scheduler = APScheduler()
    scheduler.init_app(app)
    
    # Adiciona o Job: Treinar o modelo diariamente
    scheduler.add_job(
        id='Retrain_Daily',
        func=train_and_save_model,
        trigger='interval',
        hours=24, # Agendamento diário (ou hours=1, minutes=5 para teste rápido)
        max_instances=1, # Garante que apenas uma instância rode por vez
        name='Treinamento Diário de ML'
    )

    scheduler.start()
    
    # Importa e registra rotas
    from .routes import main_bp
    app.register_blueprint(main_bp)

    return app