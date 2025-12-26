"""
Script para explorar a estrutura da tabela Fact_Ordens_Servico
"""
from config import Config
from sqlalchemy import create_engine, text
import pandas as pd


def explore_table():
    """Explora a estrutura da tabela"""
    print("=" * 60)
    print("EXPLORANDO TABELA dw.Fact_Ordens_Servico")
    print("=" * 60)

    try:
        conn_str = Config.get_sqlalchemy_connection_string()
        engine = create_engine(conn_str)

        # Listar as primeiras 5 linhas para ver a estrutura
        query = """
        SELECT TOP 5 *
        FROM dw.Fact_Ordens_Servico
        """

        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)

        print(f"\n+ Total de colunas: {len(df.columns)}")
        print(f"\n+ Nomes das colunas:")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i}. {col}")

        print(f"\n+ Amostra dos dados (primeiras 5 linhas):")
        print(df.head().to_string())

        print(f"\n+ Tipos de dados:")
        print(df.dtypes)

    except Exception as e:
        print(f"\n[X] Erro: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    explore_table()
