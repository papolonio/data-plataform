import plotly
import plotly.graph_objs as go
import pandas as pd
import json
from datetime import datetime, timedelta


class GraphService:
    """Serviço para geração de gráficos Plotly e KPIs do sistema de OS"""

    @staticmethod
    def _format_brl(valor):
        """Formata valor monetário para padrão PT-BR"""
        return f"R$ {valor:,.0f}".replace(',', 'X').replace('.', ',').replace('X', '.')

    @staticmethod
    def calculate_kpis(df, df_anterior=None, faturamento_acumulado_total=None):
        """
        Calcula KPIs principais a partir do DataFrame

        Args:
            df: DataFrame pandas com OS do período atual
            df_anterior: DataFrame pandas com OS do período anterior (para comparação)
            faturamento_acumulado_total: Faturamento acumulado total (sem filtro de data)

        Returns:
            dict com KPIs calculados e variações percentuais
        """
        if df.empty:
            return {
                'faturamento_liquido': 0,
                'quantidade_os': 0,
                'ticket_medio': 0,
                'faturamento_acumulado': faturamento_acumulado_total or 0,
                'var_faturamento': 0,
                'var_quantidade': 0,
                'var_ticket': 0,
                'var_acumulado': 0
            }

        # Filtrar apenas vendidos
        df_vendido = df[df['Status'] == 'Vendido']

        faturamento_liquido = df_vendido['FaturamentoLiquido'].sum()
        quantidade_os = len(df_vendido)
        ticket_medio = faturamento_liquido / quantidade_os if quantidade_os > 0 else 0

        kpis = {
            'faturamento_liquido': faturamento_liquido,
            'quantidade_os': quantidade_os,
            'ticket_medio': ticket_medio,
            'faturamento_acumulado': faturamento_acumulado_total or faturamento_liquido,
            'var_faturamento': 0,
            'var_quantidade': 0,
            'var_ticket': 0,
            'var_acumulado': 0
        }

        # Calcular variações se houver período anterior
        if df_anterior is not None and not df_anterior.empty:
            df_anterior_vendido = df_anterior[df_anterior['Status'] == 'Vendido']

            faturamento_anterior = df_anterior_vendido['FaturamentoLiquido'].sum()
            quantidade_anterior = len(df_anterior_vendido)
            ticket_anterior = faturamento_anterior / quantidade_anterior if quantidade_anterior > 0 else 0

            kpis['var_faturamento'] = ((faturamento_liquido - faturamento_anterior) / faturamento_anterior * 100) if faturamento_anterior > 0 else 0
            kpis['var_quantidade'] = ((quantidade_os - quantidade_anterior) / quantidade_anterior * 100) if quantidade_anterior > 0 else 0
            kpis['var_ticket'] = ((ticket_medio - ticket_anterior) / ticket_anterior * 100) if ticket_anterior > 0 else 0
            kpis['var_acumulado'] = kpis['var_faturamento']

        return kpis

    @staticmethod
    def create_faturamento_temporal(df, agrupamento='mes'):
        """Gráfico corporativo minimalista - barras verticais estilo SaaS"""
        if df.empty:
            return GraphService._empty_graph("Faturamento ao Longo do Tempo")

        df = df[df['Status'] == 'Vendido'].copy()
        df['Data'] = pd.to_datetime(df['Data'])

        # Tradução dos meses para português
        meses_pt = {
            'Jan': 'jan', 'Feb': 'fev', 'Mar': 'mar', 'Apr': 'abr',
            'May': 'mai', 'Jun': 'jun', 'Jul': 'jul', 'Aug': 'ago',
            'Sep': 'set', 'Oct': 'out', 'Nov': 'nov', 'Dec': 'dez'
        }

        if agrupamento == 'semana':
            df_grouped = df.groupby(['Ano', 'Mes', 'SemanaMes'])['FaturamentoLiquido'].sum().reset_index()
            df_grouped['Label'] = df_grouped.apply(lambda x: f"{x['Mes']:02d}/{x['Ano']} - S{x['SemanaMes']}", axis=1)
            x_data = df_grouped['Label'].tolist()
            y_data = df_grouped['FaturamentoLiquido'].tolist()
        else:
            df_grouped = df.groupby(df['Data'].dt.to_period('M'))['FaturamentoLiquido'].sum().reset_index()
            df_grouped['Data'] = df_grouped['Data'].dt.to_timestamp()
            df_grouped = df_grouped.sort_values('Data')

            # Formatar datas em português
            df_grouped['DataFormatada'] = df_grouped['Data'].dt.strftime('%b/%y')
            df_grouped['DataFormatada'] = df_grouped['DataFormatada'].replace(meses_pt, regex=True)

            x_data = df_grouped['DataFormatada'].tolist()
            y_data = df_grouped['FaturamentoLiquido'].tolist()

        # Formatar valores monetários em PT-BR
        text_values = [GraphService._format_brl(val) for val in y_data]

        max_value = max(y_data) if y_data else 0
        y_range_max = max_value * 1.3

        fig = go.Figure()

        # Barra com estilo corporativo minimalista
        fig.add_trace(go.Bar(
            x=x_data,
            y=y_data,
            marker=dict(
                color='#3b82f6',  # Tailwind Blue-500
                line=dict(width=0),  # Remove bordas
                opacity=0.95
            ),
            texttemplate='R$ %{y:.2s}',  # Abreviação inteligente (ex: R$ 2.5M)
            textposition='outside',
            cliponaxis=False,  # Permite que texto não seja cortado no topo
            textangle=0,  # Texto horizontal (sem rotação)
            textfont=dict(
                family="Inter, sans-serif",
                size=17,  # Tamanho grande com abreviação
                color='#1e293b'  # Cinza escuro para contraste
            ),
            hovertemplate='<b>%{x}</b><br><b>R$ %{y:,.0f}</b><extra></extra>',
            showlegend=False
        ))

        # Layout corporativo minimalista - FUNDO TRANSPARENTE
        fig.update_layout(
            template='plotly_white',
            paper_bgcolor='rgba(0,0,0,0)',  # Transparente
            plot_bgcolor='rgba(0,0,0,0)',    # Transparente
            font=dict(
                family="Inter, sans-serif",
                color='#475569'
            ),
            margin=dict(l=20, r=20, t=60, b=20),  # Margem balanceada
            height=400,
            showlegend=False,
            bargap=0.25,
            separators=', ',  # Separador PT-BR para texttemplate
            yaxis=dict(
                range=[0, y_range_max],
                showticklabels=False,  # Esconde números do eixo Y
                showgrid=False,         # Remove linhas de grade horizontais
                zeroline=False          # Remove linha do zero
            ),
            xaxis=dict(
                showgrid=False,
                zeroline=False,
                tickfont=dict(size=14, color='#475569')  # Fonte para datas
            ),
            hoverlabel=dict(
                bgcolor='#1e293b',
                font=dict(family="Inter, sans-serif", size=12, color='white')
            )
        )

        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    @staticmethod
    def create_faturamento_por_loja(df):
        """Cria gráfico moderno de barras HORIZONTAIS com todas as lojas e scroll"""
        if df.empty:
            return GraphService._empty_graph("Faturamento por Loja")

        df = df[df['Status'] == 'Vendido']
        df_grouped = df.groupby('Loja')['FaturamentoLiquido'].sum().reset_index()
        df_grouped = df_grouped.sort_values('FaturamentoLiquido', ascending=True)

        # Altura dinâmica para scroll: 50px por loja + margem base
        total_height = 200 + (len(df_grouped) * 50)

        # Formatar valores em PT-BR
        text_values = [GraphService._format_brl(val) for val in df_grouped['FaturamentoLiquido']]

        # Calcular range do eixo X para garantir que barras apareçam
        max_value = df_grouped['FaturamentoLiquido'].max()
        x_range_max = max_value * 1.25

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_grouped['FaturamentoLiquido'].tolist(),
            y=df_grouped['Loja'].tolist(),
            orientation='h',
            marker=dict(
                color='#3b82f6',
                line=dict(width=0),
                opacity=0.95
            ),
            text=text_values,
            textposition='outside',
            textfont=dict(size=13, color='#475569', family="Inter, sans-serif"),
            hovertemplate='<b>%{y}</b><br>R$ %{x:,.0f}<extra></extra>',
            cliponaxis=False
        ))

        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',  # Transparente
            paper_bgcolor='rgba(0,0,0,0)',  # Transparente
            font=dict(family="Inter, sans-serif", color='#475569'),
            margin=dict(l=20, r=20, t=50, b=20),  # Margens mínimas
            height=total_height,
            showlegend=False,
            bargap=0.2,
            xaxis=dict(
                fixedrange=True,
                range=[0, x_range_max],
                showgrid=True,
                gridwidth=0.5,
                gridcolor='#e2e8f0',
                zeroline=False,
                tickfont=dict(size=12, color='#64748b')
            ),
            yaxis=dict(
                showgrid=False,
                fixedrange=False,
                tickfont=dict(size=14, color='#475569')  # Fonte maior para lojas
            )
        )

        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    @staticmethod
    def create_detalhamento_closer(df):
        """Cria TRÊS gráficos para Closers: Faturamento, Quantidade OS, Ticket Médio"""
        if df.empty or df[df['Status'] == 'Vendido'].empty:
            empty_graph = GraphService._empty_graph("Closer")
            return {
                'faturamento': empty_graph,
                'quantidade': empty_graph,
                'ticket': empty_graph
            }

        df_vendido = df[df['Status'] == 'Vendido']

        # 1. Faturamento
        df_fat = df_vendido.groupby('Closer')['FaturamentoLiquido'].sum().reset_index()
        df_fat = df_fat.sort_values('FaturamentoLiquido', ascending=True)
        chart_faturamento = GraphService._create_chart_horizontal(
            df_fat, 'Closer', 'FaturamentoLiquido',
            'R$ %{text:,.0f}', '#6366f1'
        )

        # 2. Quantidade de OS
        df_qtd = df_vendido.groupby('Closer').size().reset_index(name='Quantidade')
        df_qtd = df_qtd.sort_values('Quantidade', ascending=True)
        chart_quantidade = GraphService._create_chart_horizontal(
            df_qtd, 'Closer', 'Quantidade',
            '%{text:,}', '#6366f1'
        )

        # 3. Ticket Médio
        df_ticket = df_vendido.groupby('Closer').agg({
            'FaturamentoLiquido': 'sum',
            'OS_ID': 'count'
        }).reset_index()
        df_ticket['TicketMedio'] = df_ticket['FaturamentoLiquido'] / df_ticket['OS_ID']
        df_ticket = df_ticket.sort_values('TicketMedio', ascending=True)
        chart_ticket = GraphService._create_chart_horizontal(
            df_ticket, 'Closer', 'TicketMedio',
            'R$ %{text:,.0f}', '#6366f1'
        )

        return {
            'faturamento': chart_faturamento,
            'quantidade': chart_quantidade,
            'ticket': chart_ticket
        }

    @staticmethod
    def _create_chart_horizontal(df, label_col, value_col, text_template, color):
        """Gráfico horizontal limpo e simples - Padrão PT-BR"""
        total_height = max(len(df) * 40, 400)

        max_value = df[value_col].max()
        x_range_max = max_value * 1.25

        # Formatar texto baseado no template em PT-BR
        if 'R$' in text_template:
            text_values = [GraphService._format_brl(val) for val in df[value_col]]
        else:
            text_values = [f'{int(val):,}'.replace(',', '.') for val in df[value_col]]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=df[label_col].tolist(),
            x=df[value_col].tolist(),
            orientation='h',
            marker=dict(
                color='#3b82f6',
                line=dict(width=0),
                opacity=0.95
            ),
            text=text_values,
            textposition='outside',
            textfont=dict(size=13, color='#475569', family="Inter, sans-serif"),
            hovertemplate='<b>%{y}</b><br>%{x:,.0f}<extra></extra>',
            cliponaxis=False
        ))

        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',  # Transparente
            paper_bgcolor='rgba(0,0,0,0)',  # Transparente
            font=dict(family="Inter, sans-serif", color='#475569'),
            margin=dict(l=20, r=20, t=50, b=20),  # Margens mínimas
            height=total_height,
            showlegend=False,
            bargap=0.2,
            xaxis=dict(
                fixedrange=True,
                range=[0, x_range_max],
                showgrid=True,
                gridwidth=0.5,
                gridcolor='#e2e8f0',
                zeroline=False,
                tickfont=dict(size=12, color='#64748b')
            ),
            yaxis=dict(
                showgrid=False,
                fixedrange=False,
                tickfont=dict(size=14, color='#475569')  # Fonte maior para labels
            )
        )

        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    @staticmethod
    def create_detalhamento_pvl(df):
        """Cria UM gráfico de faturamento para PVL"""
        df_filtrado = df[(df['Status'] == 'Vendido') & (df['PVL'].notna())]
        return GraphService._create_detalhamento_generico(df_filtrado, 'PVL', 'PVL', '#3b5998')

    @staticmethod
    def create_detalhamento_pve(df):
        """Cria UM gráfico de faturamento para PVE"""
        df_filtrado = df[(df['Status'] == 'Vendido') & (df['PVE'].notna())]
        return GraphService._create_detalhamento_generico(df_filtrado, 'PVE', 'PVE', '#3b5998')

    @staticmethod
    def _create_detalhamento_generico(df, coluna, titulo, cor='#3b82f6'):
        """Método genérico moderno - gráfico de FATURAMENTO (barras horizontais com valores PT-BR)"""
        if df.empty:
            return GraphService._empty_graph(f"Faturamento por {titulo}")

        # Agrupar e ordenar por faturamento
        df_fat = df.groupby(coluna)['FaturamentoLiquido'].sum().reset_index()
        df_fat = df_fat.sort_values('FaturamentoLiquido', ascending=True)

        # Altura do gráfico baseada na quantidade de itens
        total_height = max(len(df_fat) * 45, 400)

        # Formatar valores em PT-BR
        text_values = [GraphService._format_brl(val) for val in df_fat['FaturamentoLiquido']]

        # Calcular range do eixo X para garantir que barras apareçam
        max_value = df_fat['FaturamentoLiquido'].max()
        x_range_max = max_value * 1.25

        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=df_fat[coluna].tolist(),
            x=df_fat['FaturamentoLiquido'].tolist(),
            orientation='h',
            marker=dict(
                color=cor,
                line=dict(width=0),
                opacity=0.95
            ),
            text=text_values,
            textposition='outside',
            textfont=dict(size=13, color='#475569', family="Inter, sans-serif"),
            hovertemplate='<b>%{y}</b><br>R$ %{x:,.0f}<extra></extra>',
            cliponaxis=False
        ))

        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',  # Transparente
            paper_bgcolor='rgba(0,0,0,0)',  # Transparente
            font=dict(family="Inter, sans-serif", color='#475569'),
            margin=dict(l=20, r=20, t=50, b=20),  # Margens mínimas
            height=total_height,
            showlegend=False,
            bargap=0.2,
            xaxis=dict(
                fixedrange=True,
                range=[0, x_range_max],
                showgrid=True,
                gridwidth=0.5,
                gridcolor='#e2e8f0',
                zeroline=False,
                tickfont=dict(size=12, color='#64748b')
            ),
            yaxis=dict(
                showgrid=False,
                fixedrange=False,
                tickfont=dict(size=14, color='#475569')  # Fonte maior para labels
            )
        )

        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    @staticmethod
    def _empty_graph(title):
        """Retorna gráfico vazio - Padrão PT-BR corporativo"""
        fig = go.Figure()
        fig.update_layout(
            title='',
            annotations=[{
                'text': 'Sem dados disponíveis',
                'xref': 'paper',
                'yref': 'paper',
                'showarrow': False,
                'font': {'size': 14, 'color': '#9ca3af', 'family': 'Inter, sans-serif'}
            }],
            plot_bgcolor='rgba(0,0,0,0)',  # Transparente
            paper_bgcolor='rgba(0,0,0,0)',  # Transparente
            font=dict(family="Inter, sans-serif", size=12, color='#475569'),
            margin=dict(l=20, r=20, t=50, b=20),  # Margens mínimas
            height=300
        )
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
