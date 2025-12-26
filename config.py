import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()


class Config:
    """Configuração base da aplicação"""

    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')

    # Database Mode
    DB_MODE = os.getenv('DB_MODE', 'azure')  # Mudado para 'azure' como padrão

    # Azure SQL Database - Configuração fixa
    SCHEMA_API_SSOTICA = "dw"

    CONFIG_CONNECTION_DATABASE = (
        'Driver={ODBC Driver 18 for SQL Server};'
        'Server=tcp:dataup-server.database.windows.net,1433;'
        'Database=global-optica-db;'
        'Uid=global_optica_user;'
        'Pwd=Jx95pQv2dLm&YtB3;'
        'Encrypt=yes;'
        'TrustServerCertificate=no;'
        'Connection Timeout=30;'
    )

    @staticmethod
    def get_sqlalchemy_connection_string():
        """Retorna a connection string para SQLAlchemy"""
        if Config.DB_MODE == 'azure':
            return f"mssql+pyodbc:///?odbc_connect={quote_plus(Config.CONFIG_CONNECTION_DATABASE)}"
        else:
            return "sqlite:///sales_data.db"


class DevelopmentConfig(Config):
    """Configuração de desenvolvimento"""
    DEBUG = True


class ProductionConfig(Config):
    """Configuração de produção"""
    DEBUG = False
    DB_MODE = 'azure'


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
