from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from app.services import SQLService, GraphService
from datetime import datetime, timedelta
import pandas as pd

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def index():
    """Página principal do dashboard com KPIs e gráficos"""
    try:
        # Parâmetros de filtro
        agrupamento = request.args.get('agrupamento', 'mes')  # 'mes' ou 'semana'

        # Obter dados com RLS aplicado
        sql_service = SQLService()
        df = sql_service.get_sales_data_with_rls(current_user)

        # Buscar faturamento acumulado total (sem filtro de data)
        faturamento_acumulado_total = sql_service.get_faturamento_acumulado_with_rls(current_user)

        # TODO: Implementar filtro de período anterior para comparação
        # Por enquanto, simular período anterior (mesmo período do ano anterior)
        df_anterior = None  # Placeholder para implementação futura

        # Preparar dados do dashboard
        graph_service = GraphService()

        # KPIs (passando faturamento acumulado total)
        kpis = graph_service.calculate_kpis(df, df_anterior, faturamento_acumulado_total)

        # Gráficos principais
        chart_faturamento_tempo = graph_service.create_faturamento_temporal(df, agrupamento)
        chart_faturamento_loja = graph_service.create_faturamento_por_loja(df)

        # Detalhamentos - Closer retorna dict com 3 gráficos
        charts_closer = graph_service.create_detalhamento_closer(df)
        charts_pvl = graph_service.create_detalhamento_pvl(df)
        charts_pve = graph_service.create_detalhamento_pve(df)

        return render_template(
            'dashboard.html',
            user=current_user,
            kpis=kpis,
            chart_faturamento_tempo=chart_faturamento_tempo,
            chart_faturamento_loja=chart_faturamento_loja,
            charts_closer=charts_closer,
            charts_pvl=charts_pvl,
            charts_pve=charts_pve,
            agrupamento=agrupamento
        )

    except Exception as e:
        print(f"Erro ao carregar dashboard: {e}")
        import traceback
        traceback.print_exc()

        return render_template(
            'dashboard.html',
            user=current_user,
            kpis={
                'faturamento_liquido': 0,
                'quantidade_os': 0,
                'ticket_medio': 0,
                'faturamento_acumulado': 0,
                'var_faturamento': 0,
                'var_quantidade': 0,
                'var_ticket': 0,
                'var_acumulado': 0
            },
            chart_faturamento_tempo='{}',
            chart_faturamento_loja='{}',
            charts_closer='{}',
            charts_pvl='{}',
            charts_pve='{}',
            agrupamento='mes',
            error="Erro ao carregar dados do dashboard."
        )
