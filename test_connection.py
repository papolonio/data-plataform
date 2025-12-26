"""
Script para testar conexão com Azure SQL Database
"""
from config import Config
from app.services import SQLService
from sqlalchemy import create_engine, text
import pandas as pd


def test_basic_connection():
    """Testa conexão básica com o banco"""
    print("=" * 60)
    print("TESTANDO CONEXÃO COM AZURE SQL DATABASE")
    print("=" * 60)

    try:
        conn_str = Config.get_sqlalchemy_connection_string()
        print(f"\n+ Connection string gerada")
        print(f"  Modo: {Config.DB_MODE}")

        engine = create_engine(conn_str)
        print(f"+ Engine SQLAlchemy criada")

        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 AS test"))
            print(f"+ Conexao estabelecida com sucesso!")

        return True
    except Exception as e:
        print(f"\n[X] Erro na conexao: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_query_fact_ordens_servico():
    """Testa query na tabela Fact_Ordens_Servico"""
    print("\n" + "=" * 60)
    print("TESTANDO QUERY NA TABELA dw.Fact_Ordens_Servico")
    print("=" * 60)

    try:
        conn_str = Config.get_sqlalchemy_connection_string()
        engine = create_engine(conn_str)

        # Query de teste simples
        query = """
        SELECT TOP 5
            id,
            CAST(data AS DATE) AS data,
            cidade_loja,
            funcionario_formatado,
            status,
            status_venda_automacao,
            CAST(valor_liquido AS DECIMAL(18,2)) AS valor_liquido
        FROM dw.Fact_Ordens_Servico
        WHERE status IN ('ENTREGUE', 'ABERTO')
          AND status_venda_automacao = 'Vendido'
        """

        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)

        print(f"\n+ Query executada com sucesso!")
        print(f"+ Registros retornados: {len(df)}")
        print(f"\nAmostra dos dados:")
        print(df.to_string())

        return True
    except Exception as e:
        print(f"\n[X] Erro na query: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_kpis():
    """Testa cálculo dos KPIs"""
    print("\n" + "=" * 60)
    print("TESTANDO CÁLCULO DE KPIs")
    print("=" * 60)

    try:
        conn_str = Config.get_sqlalchemy_connection_string()
        engine = create_engine(conn_str)

        # Query para KPIs
        query = """
        SELECT
            -- Faturamento Líquido
            SUM(CAST(valor_liquido AS DECIMAL(18,2))) AS Faturamento_Liquido,

            -- Quantidade de OS
            COUNT(DISTINCT id) AS Quantidade_OS
        FROM dw.Fact_Ordens_Servico
        WHERE status IN ('ENTREGUE', 'ABERTO')
          AND status_venda_automacao = 'Vendido'
        """

        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)

        faturamento = df['Faturamento_Liquido'].iloc[0]
        quantidade = df['Quantidade_OS'].iloc[0]
        ticket_medio = faturamento / quantidade if quantidade > 0 else 0

        print(f"\n+ KPIs calculados com sucesso!")
        print(f"\n[KPI] Faturamento Liquido: R$ {faturamento:,.2f}")
        print(f"[KPI] Quantidade de OS: {quantidade:,}")
        print(f"[KPI] Ticket Medio: R$ {ticket_medio:,.2f}")

        return True
    except Exception as e:
        print(f"\n[X] Erro no calculo de KPIs: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_faturamento_por_loja():
    """Testa query de faturamento por loja"""
    print("\n" + "=" * 60)
    print("TESTANDO FATURAMENTO POR LOJA")
    print("=" * 60)

    try:
        conn_str = Config.get_sqlalchemy_connection_string()
        engine = create_engine(conn_str)

        query = """
        SELECT
            cidade_loja,
            SUM(CAST(valor_liquido AS DECIMAL(18,2))) AS Faturamento_Liquido_OS,
            COUNT(DISTINCT id) AS Quantidade_OS
        FROM dw.Fact_Ordens_Servico
        WHERE status IN ('ENTREGUE', 'ABERTO')
          AND status_venda_automacao = 'Vendido'
        GROUP BY cidade_loja
        ORDER BY Faturamento_Liquido_OS DESC
        """

        with engine.connect() as conn:
            df = pd.read_sql(text(query), conn)

        print(f"\n+ Query executada com sucesso!")
        print(f"+ Lojas encontradas: {len(df)}")
        print(f"\nTop 10 Lojas por Faturamento:")
        print(df.head(10).to_string(index=False))

        return True
    except Exception as e:
        print(f"\n[X] Erro na query por loja: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    print("\nINICIANDO TESTES DE CONEXAO COM AZURE SQL\n")

    # Teste 1: Conexão básica
    if not test_basic_connection():
        print("\n[ERRO] Falha na conexao basica. Verifique as credenciais.")
        exit(1)

    # Teste 2: Query na tabela
    if not test_query_fact_ordens_servico():
        print("\n[ERRO] Falha ao consultar tabela Fact_Ordens_Servico.")
        exit(1)

    # Teste 3: Cálculo de KPIs
    if not test_kpis():
        print("\n[ERRO] Falha ao calcular KPIs.")
        exit(1)

    # Teste 4: Faturamento por loja
    if not test_faturamento_por_loja():
        print("\n[ERRO] Falha ao consultar faturamento por loja.")
        exit(1)

    print("\n" + "=" * 60)
    print("[SUCESSO] TODOS OS TESTES PASSARAM COM SUCESSO!")
    print("=" * 60)
    print("\nAgora voce pode executar o dashboard:")
    print("   python run.py")
    print()
