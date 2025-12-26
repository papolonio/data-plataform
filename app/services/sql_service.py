import pandas as pd
import pyodbc
from sqlalchemy import create_engine, text
from config import Config


class SQLService:
    """Serviço para conexão e queries no banco de dados com RLS"""

    def __init__(self):
        self.config = Config()
        self.engine = None

    def get_engine(self):
        """Retorna engine SQLAlchemy"""
        if not self.engine:
            conn_str = self.config.get_sqlalchemy_connection_string()
            self.engine = create_engine(conn_str)
        return self.engine

    def get_sales_data_with_rls(self, user):
        """
        Retorna dados de vendas aplicando RLS baseado no papel do usuário

        Args:
            user: Objeto User com atributos role, team_id, email

        Returns:
            DataFrame pandas com os dados filtrados
        """
        engine = self.get_engine()

        # Construir query SQL com RLS
        query, params = self._build_rls_query(user)

        try:
            # Executar query com parâmetros para prevenir SQL Injection
            if Config.DB_MODE == 'azure':
                # Para Azure SQL com pyodbc
                with engine.connect() as conn:
                    df = pd.read_sql(text(query), conn, params=params)
            else:
                # Para SQLite
                with engine.connect() as conn:
                    if params:
                        df = pd.read_sql(text(query), conn, params=params)
                    else:
                        df = pd.read_sql(text(query), conn)

            return df

        except Exception as e:
            print(f"Erro ao executar query: {e}")
            raise

    def get_faturamento_acumulado_with_rls(self, user):
        """
        Retorna faturamento acumulado SEM filtro de data, apenas RLS

        Args:
            user: Objeto User com atributos role, team_id, email

        Returns:
            float: Faturamento acumulado total
        """
        engine = self.get_engine()

        # Query base SEM filtro de ano
        base_query = """
        SELECT
            SUM(CAST(valor_liquido AS DECIMAL(18,2))) AS FaturamentoAcumulado
        FROM dw.Fact_Ordens_Servico
        WHERE status IN ('ENTREGUE', 'ABERTO')
          AND status_venda_automacao = 'Vendido'
        """

        # Aplicar filtros RLS
        if user.role == 'Diretor':
            query = base_query
            params = {}
        elif user.role == 'Gerente':
            query = base_query + " AND cidade_loja = :team_id"
            params = {'team_id': user.team_id}
        elif user.role == 'Colaborador':
            query = base_query + " AND funcionario_formatado = :name"
            params = {'name': user.name}
        else:
            query = base_query + " AND 1=0"
            params = {}

        try:
            if Config.DB_MODE == 'azure':
                with engine.connect() as conn:
                    result = pd.read_sql(text(query), conn, params=params)
            else:
                with engine.connect() as conn:
                    if params:
                        result = pd.read_sql(text(query), conn, params=params)
                    else:
                        result = pd.read_sql(text(query), conn)

            return result['FaturamentoAcumulado'].iloc[0] if not result.empty else 0

        except Exception as e:
            print(f"Erro ao buscar faturamento acumulado: {e}")
            return 0

    def _build_rls_query(self, user):
        """
        Constrói query SQL com filtros RLS baseado no papel do usuário

        Returns:
            tuple: (query_string, params_dict)
        """
        base_query = """
        SELECT
            id AS OS_ID,
            CAST(data AS DATE) AS Data,
            YEAR(data) AS Ano,
            MONTH(data) AS Mes,
            DATEPART(QUARTER, data) AS Trimestre,
            DATEPART(WEEK, data) - DATEPART(WEEK, DATEADD(DAY, 1 - DAY(data), data)) + 1 AS SemanaMes,
            cidade_loja AS Loja,
            funcionario_formatado AS Closer,
            CAST(NULL AS VARCHAR) AS PVL,
            CAST(NULL AS VARCHAR) AS PVE,
            CAST(NULL AS VARCHAR) AS PVO,
            status_venda_automacao AS Status,
            CAST(valor_bruto AS DECIMAL(18,2)) AS FaturamentoBruto,
            CAST(valor_liquido AS DECIMAL(18,2)) AS FaturamentoLiquido
        FROM dw.Fact_Ordens_Servico
        WHERE status IN ('ENTREGUE', 'ABERTO')
          AND status_venda_automacao = 'Vendido'
          AND YEAR(data) = 2025
        """

        if user.role == 'Diretor':
            # Diretor vê todos os dados
            return base_query, {}

        elif user.role == 'Gerente':
            # Gerente vê apenas sua loja/equipe
            query = base_query + " AND cidade_loja = :team_id"
            return query, {'team_id': user.team_id}

        elif user.role == 'Colaborador':
            # Colaborador vê apenas suas OS
            query = base_query + " AND funcionario_formatado = :name"
            return query, {'name': user.name}

        else:
            # Papel desconhecido - retorna vazio por segurança
            return base_query + " AND 1=0", {}

    def test_connection(self):
        """Testa conexão com o banco de dados"""
        try:
            engine = self.get_engine()
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                return True
        except Exception as e:
            print(f"Erro na conexão: {e}")
            return False
