"""
Ponto de entrada da aplicação Flask
"""
import os
from app import create_app

# Determinar ambiente
env = os.getenv('FLASK_ENV', 'development')
app = create_app(env)

if __name__ == '__main__':
    # Verificar se o banco SQLite existe (modo desenvolvimento)
    if app.config.get('DB_MODE') == 'sqlite':
        import os.path
        if not os.path.exists('sales_data.db'):
            print("=" * 60)
            print("AVISO: Banco de dados não encontrado!")
            print("Execute: python seed_data.py")
            print("=" * 60)

    # Iniciar aplicação
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=(env == 'development')
    )
