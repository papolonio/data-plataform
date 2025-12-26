"""
Script para criar dados de teste em SQLite
Simula a estrutura de Ordens de Serviço (OS) com estrutura real
"""

import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import random


def create_sample_data():
    """Gera dados de OS (Ordens de Serviço) de exemplo"""

    # Configurações - 13 meses de dados (ano atual + ano anterior)
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)

    # Lojas
    lojas = ['Acopiara', 'Solonopole', 'Jaguaribe', 'Milha', 'Senador Pompeu',
             'Irapuan Pinheiro', 'Mombaca', 'Piquet Carneiro', 'Pedra Branca',
             'Banabuiu', 'Jaguaretama', 'Quixelo', 'Oros']

    # Closers (Vendedores/Fechadores)
    closers = ['Sara Silva', 'Daniel Lopes', 'Douglas Moura', 'Pedro Henrique',
               'Danilo Pinheiro', 'Jefferson Pinheiro', 'Marinho', 'Davy Pinheiro',
               'Rafael Barros', 'Karina Pamela', 'Valdimar Nobre', 'Jardel Araujo', 'Erizete Bezerra']

    # PVL (Pré-Vendedores Loja)
    pvls = ['Karina Pamela', 'Laiara Oliveira', 'Liana Ferreira', 'Raynna Lessa',
            'Aldeniza Pinheiro', 'Derly de Oliveira', 'Nubia Pinheiro', 'Gidiliane Rodrigues',
            'Beatriz Lima', 'Marcos Souza', 'Deidy Lopes', 'Itamara Barroso', 'Erizete Bezerra', 'Mirian Maia']

    # PVE (Pré-Vendedores Externo)
    pves = ['Valdimar Nobre', 'Rodrigo Rocha', 'Diones Pinheiro', 'Viadino Lopes',
            'Vania Silva', 'Ronieli Pinheiro', 'Ronildo', 'Mateus Ribeiro',
            'Jakciliano Pinheiro', 'Leojaime']

    # PVO (Pré-Vendedores Online)
    pvos = ['Sintia Fernandes', 'Lara Lopes']

    data = []
    os_id = 1

    current_date = start_date
    while current_date <= end_date:
        # Gerar entre 15-40 OS por dia
        num_os = random.randint(15, 40)

        for _ in range(num_os):
            loja = random.choice(lojas)
            closer = random.choice(closers)

            # Determinar origem da venda
            tipo_venda = random.choices(['PVL', 'PVE', 'PVO', 'DIRETA'], weights=[50, 30, 10, 10])[0]

            if tipo_venda == 'PVL':
                pvl = random.choice(pvls)
                pve = None
                pvo = None
            elif tipo_venda == 'PVE':
                pvl = None
                pve = random.choice(pves)
                pvo = None
            elif tipo_venda == 'PVO':
                pvl = None
                pve = None
                pvo = random.choice(pvos)
            else:  # DIRETA
                pvl = None
                pve = None
                pvo = None

            # Faturamento Bruto (varia entre R$ 200 e R$ 8.000)
            faturamento_bruto = round(random.uniform(200, 8000), 2)

            # Faturamento Líquido (85% a 95% do bruto)
            percentual_liquido = random.uniform(0.85, 0.95)
            faturamento_liquido = round(faturamento_bruto * percentual_liquido, 2)

            # Status
            status = random.choices(['Vendido', 'Cancelado'], weights=[95, 5])[0]

            # Definir semana do mês (1-4)
            day_of_month = current_date.day
            if day_of_month <= 7:
                semana_mes = 1
            elif day_of_month <= 14:
                semana_mes = 2
            elif day_of_month <= 21:
                semana_mes = 3
            else:
                semana_mes = 4

            data.append({
                'OS_ID': os_id,
                'Data': current_date.strftime('%Y-%m-%d'),
                'Ano': current_date.year,
                'Mes': current_date.month,
                'Trimestre': (current_date.month - 1) // 3 + 1,
                'SemanaMes': semana_mes,
                'Loja': loja,
                'Closer': closer,
                'PVL': pvl,
                'PVE': pve,
                'PVO': pvo,
                'Status': status,
                'FaturamentoBruto': faturamento_bruto if status == 'Vendido' else 0,
                'FaturamentoLiquido': faturamento_liquido if status == 'Vendido' else 0,
            })

            os_id += 1

        current_date += timedelta(days=1)

    return pd.DataFrame(data)


def init_database():
    """Cria o banco de dados SQLite e popula com dados"""

    print("Gerando dados de OS (Ordens de Serviço)...")
    df = create_sample_data()

    print(f"Criando banco de dados com {len(df)} OS...")

    # Conectar ao SQLite
    conn = sqlite3.connect('sales_data.db')

    # Criar tabela
    df.to_sql('os_view', conn, if_exists='replace', index=False)

    # Verificar
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM os_view")
    count = cursor.fetchone()[0]

    print(f"✓ Banco criado com sucesso! Total de OS: {count}")

    # Estatísticas
    df_vendido = df[df['Status'] == 'Vendido']

    print("\n=== ESTATÍSTICAS ===")
    print(f"Faturamento Líquido Total: R$ {df_vendido['FaturamentoLiquido'].sum():,.2f}")
    print(f"Faturamento Bruto Total: R$ {df_vendido['FaturamentoBruto'].sum():,.2f}")
    print(f"Total de OS Vendidas: {len(df_vendido):,}")
    print(f"Total de OS Canceladas: {len(df[df['Status'] == 'Cancelado']):,}")
    print(f"Ticket Médio: R$ {df_vendido['FaturamentoLiquido'].sum() / len(df_vendido):,.2f}")

    print(f"\nFaturamento por Loja (Top 5):")
    top_lojas = df_vendido.groupby('Loja')['FaturamentoLiquido'].sum().sort_values(ascending=False).head(5)
    for loja, valor in top_lojas.items():
        print(f"  {loja}: R$ {valor:,.2f}")

    print(f"\nFaturamento por Closer (Top 5):")
    top_closers = df_vendido.groupby('Closer')['FaturamentoLiquido'].sum().sort_values(ascending=False).head(5)
    for closer, valor in top_closers.items():
        print(f"  {closer}: R$ {valor:,.2f}")

    conn.close()
    print("\n✓ Dados inseridos com sucesso!")


if __name__ == '__main__':
    init_database()
