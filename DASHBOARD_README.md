# 🎯 Dashboard de Análise de OS - Data Plataform

Dashboard executivo completo para análise de Ordens de Serviço (OS) com **Row Level Security**, construído com Flask, Plotly e Tailwind CSS.

## 📊 Funcionalidades Implementadas

### 🔢 KPIs Principais (4 Cards no Topo)
1. **Faturamento Líquido** - Receita total das OS vendidas
2. **Quantidade de OS** - Total de ordens de serviço
3. **Ticket Médio** - Valor médio por OS
4. **Faturamento Acumulado** - Total acumulado no período

Cada KPI exibe:
- ✅ Valor atual
- ✅ Variação percentual vs período anterior (▲ verde / ▼ vermelho)

### 📈 Gráficos Principais
1. **Faturamento ao Longo do Tempo**
   - Gráfico de linha com evolução temporal
   - **Filtro dinâmico**: Mês ou Semana do Mês
   - Hover com valores formatados

2. **Faturamento por Loja**
   - Gráfico de barras horizontais
   - Ranking das lojas por performance
   - Top performers destacados

### 👥 Detalhamentos por Perfil (Com Scroll)

#### 📌 Detalhamento por Closer
3 gráficos de barras horizontais (Top 10):
- Faturamento Líquido por Closer
- Quantidade de OS por Closer
- Ticket Médio por Closer

#### 📌 Detalhamento por PVL (Pré-Vendedor Loja)
3 gráficos de barras horizontais (Top 10):
- Faturamento Líquido por PVL
- Quantidade de OS por PVL
- Ticket Médio por PVL

#### 📌 Detalhamento por PVE (Pré-Vendedor Externo)
3 gráficos de barras horizontais (Top 10):
- Faturamento Líquido por PVE
- Quantidade de OS por PVE
- Ticket Médio por PVE

### 🔒 Row Level Security (RLS)

Filtros de segurança aplicados automaticamente:

| Papel | Acesso aos Dados |
|-------|------------------|
| **Diretor** | Todas as OS de todas as lojas |
| **Gerente** | Apenas OS da sua loja |
| **Colaborador** | Apenas suas OS (como Closer, PVL, PVE ou PVO) |

## 🎨 Design

- ✅ Layout limpo e moderno (baseado no design fornecido)
- ✅ Sidebar branca com logo Data Plataform
- ✅ Cards com ícones SVG coloridos
- ✅ Gráficos interativos Plotly
- ✅ Scroll suave para navegação
- ✅ Responsivo (desktop/mobile)

## 📊 Estrutura de Dados

### Tabela: `os_view`

```sql
OS_ID               INT       -- ID da Ordem de Serviço
Data                DATE      -- Data da OS
Ano                 INT       -- Ano (2024, 2025)
Mes                 INT       -- Mês (1-12)
Trimestre           INT       -- Trimestre (1-4)
SemanaMes           INT       -- Semana do Mês (1-4)
Loja                VARCHAR   -- Nome da loja
Closer              VARCHAR   -- Nome do Closer
PVL                 VARCHAR   -- Pré-Vendedor Loja (NULL se não aplicável)
PVE                 VARCHAR   -- Pré-Vendedor Externo (NULL se não aplicável)
PVO                 VARCHAR   -- Pré-Vendedor Online (NULL se não aplicável)
Status              VARCHAR   -- 'Vendido' ou 'Cancelado'
FaturamentoBruto    DECIMAL   -- Faturamento bruto (R$)
FaturamentoLiquido  DECIMAL   -- Faturamento líquido (R$)
```

## 🚀 Como Executar

### 1. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 2. Gerar Dados de Teste
```bash
python seed_data.py
```

Isso criará:
- ~24.000 OS de exemplo
- 2 anos de dados (2024-2025)
- 13 lojas
- 13 Closers
- 14 PVLs
- 10 PVEs
- 2 PVOs

### 3. Executar Aplicação
```bash
python run.py
```

Acesse: `http://localhost:5000`

### 4. Credenciais de Login

| Email | Senha | Acesso |
|-------|-------|--------|
| diretor@empresa.com | diretor123 | Vê todas as OS |
| gerente@empresa.com | gerente123 | Vê OS da loja "Team A" |
| vendedor@empresa.com | vendedor123 | Vê apenas suas OS |

## 🎯 Filtros Disponíveis

### Agrupamento Temporal
- **Mês**: Agrupa faturamento por mês
- **Semana**: Agrupa faturamento por semana do mês

*Como usar*: Clique nos botões "Mês" ou "Semana" no topo do dashboard

### 📅 Comparação com Período Anterior (Planejado)
A estrutura já está preparada para comparar:
- Mês atual vs mês anterior
- Ano atual vs ano anterior
- Período customizado vs período anterior

## 🔧 Arquitetura

```
app/
├── dashboard/
│   └── routes.py          # Rotas e lógica de filtros
├── services/
│   ├── sql_service.py     # Conexão DB + RLS
│   └── graph_service.py   # Geração de KPIs e gráficos
├── templates/
│   ├── base.html          # Layout base com sidebar
│   ├── login.html         # Tela de login
│   └── dashboard.html     # Dashboard completo
└── models/
    └── user.py            # Modelo de usuário (RLS)
```

## 📈 Métricas Calculadas

### KPIs
- **Faturamento Líquido**: `SUM(FaturamentoLiquido WHERE Status='Vendido')`
- **Quantidade de OS**: `COUNT(*) WHERE Status='Vendido')`
- **Ticket Médio**: `Faturamento Líquido / Quantidade de OS`
- **Variação %**: `((Atual - Anterior) / Anterior) * 100`

### Gráficos
- **Top 10** vendedores em cada métrica
- **Barras horizontais** para melhor visualização de nomes
- **Cores diferenciadas** por tipo (Closer, PVL, PVE)

## 🌐 Conexão com Azure SQL

Para conectar ao Azure SQL Database:

1. Edite o `.env`:
```env
DB_MODE=azure
AZURE_SQL_SERVER=seu-servidor.database.windows.net
AZURE_SQL_DATABASE=seu-database
AZURE_SQL_UID=seu-usuario
AZURE_SQL_PWD=sua-senha
```

2. Crie a tabela `os_view` no Azure com a estrutura acima

3. Reinicie a aplicação

## 🎨 Customizações

### Alterar Cores dos Gráficos
Edite `app/services/graph_service.py`:
```python
# Cores padrão
cores_closer = ['#3b82f6', '#10b981', '#8b5cf6']  # Azul, Verde, Roxo
cores_pvl = ['#f59e0b', '#14b8a6', '#ec4899']     # Laranja, Teal, Pink
cores_pve = ['#ef4444', '#06b6d4', '#84cc16']     # Vermelho, Cyan, Lime
```

### Adicionar Novos Filtros
1. Adicione o filtro em `dashboard/routes.py`
2. Passe o parâmetro para o template
3. Atualize a query SQL conforme necessário

## 📱 Responsividade

- ✅ Desktop: 4 KPIs em linha, gráficos em grid 2x2
- ✅ Tablet: 2 KPIs em linha, gráficos empilhados
- ✅ Mobile: 1 KPI por linha, gráficos 100% largura

## 🔐 Segurança

- ✅ **RLS** aplicado na camada SQL
- ✅ **Queries parametrizadas** (previne SQL Injection)
- ✅ **Flask-Login** para autenticação
- ✅ **Validação de roles** antes de executar queries

## 📝 Próximas Melhorias

- [ ] Filtros de data customizados (DatePicker)
- [ ] Exportar dados para Excel
- [ ] Filtros por loja, closer, status
- [ ] Gráfico de comparação ano vs ano
- [ ] Drill-down nos gráficos
- [ ] Cache de consultas frequentes
- [ ] API REST para integração externa

---

**Desenvolvido com ❤️ usando Flask + Plotly + Tailwind CSS**
