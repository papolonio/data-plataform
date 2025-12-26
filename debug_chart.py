# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')

from app.services import SQLService, GraphService
from app.models.user import User
import json

user = User(1, 'diretor@empresa.com', 'Carlos Silva', 'Diretor', None)
sql = SQLService()
df = sql.get_sales_data_with_rls(user)

graph = GraphService()
chart = graph.create_faturamento_por_loja(df)

chart_obj = json.loads(chart)
print('=== ESTRUTURA DO JSON ===')
print(f'Tipo: {type(chart_obj)}')
print(f'Keys: {list(chart_obj.keys())}')

if 'data' in chart_obj:
    print(f'\nData length: {len(chart_obj["data"])}')
    if len(chart_obj['data']) > 0:
        trace = chart_obj['data'][0]
        print(f'\nPrimeiro trace keys: {list(trace.keys())}')
        print(f'Tipo de marker: {type(trace.get("marker"))}')
        print(f'x length: {len(trace.get("x", []))}')
        print(f'y length: {len(trace.get("y", []))}')
        print(f'\nPrimeiros 3 valores X: {trace.get("x", [])[:3]}')
        print(f'Primeiras 3 lojas Y: {trace.get("y", [])[:3]}')
        print(f'\nOrientation: {trace.get("orientation")}')
        print(f'Type: {trace.get("type")}')

if 'layout' in chart_obj:
    layout = chart_obj['layout']
    print(f'\n=== LAYOUT ===')
    print(f'xaxis range: {layout.get("xaxis", {}).get("range")}')
    print(f'Height: {layout.get("height")}')
