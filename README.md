# Dashboard Corporativo - Flask + Azure SQL Database

Aplicação Web (Dashboard Corporativo) em **Flask** com **Row Level Security (RLS)**, conectada a **Azure SQL Database** e visual moderno com **Tailwind CSS**.

## 🚀 Tecnologias

### Backend
- **Flask** (Application Factory Pattern)
- **pyodbc** + **SQLAlchemy** (Azure SQL Server)
- **Pandas** (Manipulação de dados)
- **Plotly** (Gráficos interativos)
- **Flask-Login** (Autenticação)
- **python-dotenv** (Variáveis de ambiente)

### Frontend
- **Tailwind CSS** (Estilização)
- **Font Awesome** (Ícones)
- **Plotly.js** (Renderização de gráficos)

### Infraestrutura
- **Docker** (Containerização com drivers ODBC)
- **Azure SQL Database** (Produção)
- **SQLite** (Desenvolvimento/Teste)

## 📊 Funcionalidades

### Row Level Security (RLS)
O sistema aplica filtros de segurança automaticamente baseado no papel do usuário:

| Papel | Acesso aos Dados |
|-------|------------------|
| **Diretor** | Vê todos os dados (`SELECT * FROM sales_view`) |
| **Gerente** | Vê apenas seu time (`WHERE Team = ?`) |
| **Colaborador** | Vê apenas suas vendas (`WHERE SellerEmail = ?`) |

### Dashboard
- **3 KPI Cards**: Faturação Total, Total de Vendas, Ticket Médio
- **2 Gráficos Interativos**:
  - Evolução Temporal (Line Chart)
  - Performance por Categoria (Bar Chart)

## 🔧 Instalação

### 1. Clonar o Repositório
```bash
git clone <repository-url>
cd data-plataform
```

### 2. Configurar Variáveis de Ambiente
```bash
cp .env.example .env
```

Edite o `.env`:
```env
SECRET_KEY=your-secret-key-here
FLASK_ENV=development

# Para usar Azure SQL Database
DB_MODE=azure
AZURE_SQL_SERVER=your-server.database.windows.net
AZURE_SQL_DATABASE=your-database-name
AZURE_SQL_UID=your-username
AZURE_SQL_PWD=your-password

# Para usar SQLite (desenvolvimento)
DB_MODE=sqlite
```

### 3. Executar com Docker (Recomendado)

```bash
# Build da imagem
docker-compose build

# Iniciar aplicação
docker-compose up
```

Acesse: http://localhost:5000

### 4. Executar Localmente (Sem Docker)

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Criar dados de teste (SQLite)
python seed_data.py

# Iniciar aplicação
python run.py
```

## 👤 Credenciais de Demonstração

| Usuário | Email | Senha | Acesso |
|---------|-------|-------|--------|
| **Diretor** | diretor@empresa.com | diretor123 | Todos os dados |
| **Gerente** | gerente@empresa.com | gerente123 | Team A apenas |
| **Colaborador** | vendedor@empresa.com | vendedor123 | Suas vendas |

## 🗂️ Estrutura do Projeto

```
data-plataform/
├── app/
│   ├── __init__.py                 # Application Factory
│   ├── auth/                       # Módulo de Autenticação
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── dashboard/                  # Módulo Dashboard
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── models/                     # Modelos de Dados
│   │   ├── __init__.py
│   │   └── user.py
│   ├── services/                   # Lógica de Negócio
│   │   ├── __init__.py
│   │   ├── sql_service.py         # Conexão DB + RLS
│   │   └── graph_service.py       # Geração de Gráficos
│   ├── static/                     # Arquivos Estáticos
│   └── templates/                  # Templates HTML
│       ├── base.html
│       ├── login.html
│       └── dashboard.html
├── config.py                       # Configurações
├── run.py                          # Ponto de Entrada
├── seed_data.py                    # Geração de Dados Teste
├── Dockerfile                      # Imagem Docker com ODBC
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## 🔒 Segurança

### Implementações de Segurança
✅ **RLS (Row Level Security)** aplicado na camada de serviço
✅ **Queries Parametrizadas** (`pd.read_sql` com params) - Previne SQL Injection
✅ **Flask-Login** para gerenciamento de sessões
✅ **SECRET_KEY** em variáveis de ambiente
✅ **Validação de Papéis** antes de executar queries

### Produção
⚠️ **IMPORTANTE**: Em produção, implemente:
- Hash de senhas (bcrypt, argon2)
- HTTPS obrigatório
- Rate limiting
- Logs de auditoria
- Backup do banco de dados

## 🎨 Customização

### Adicionar Novo Gráfico
1. Edite `app/services/graph_service.py`
2. Adicione método `create_new_chart(df)`
3. Atualize `prepare_dashboard_data()` para incluir o novo gráfico
4. Adicione div no `dashboard.html`
5. Renderize com `Plotly.newPlot()`

### Adicionar Nova Métrica (KPI)
1. Edite `calculate_kpis()` em `graph_service.py`
2. Adicione card no `dashboard.html`

## 📝 Migração para Azure SQL

### 1. Criar Tabela no Azure
```sql
CREATE TABLE sales_view (
    SaleID INT PRIMARY KEY,
    Date DATE NOT NULL,
    SellerEmail NVARCHAR(100) NOT NULL,
    Team NVARCHAR(50) NOT NULL,
    Category NVARCHAR(50) NOT NULL,
    Product NVARCHAR(100) NOT NULL,
    Qty INT NOT NULL,
    Revenue DECIMAL(18,2) NOT NULL
);
```

### 2. Alterar `.env`
```env
DB_MODE=azure
AZURE_SQL_SERVER=your-server.database.windows.net
AZURE_SQL_DATABASE=your-database-name
AZURE_SQL_UID=your-username
AZURE_SQL_PWD=your-password
```

### 3. Reiniciar Aplicação
```bash
docker-compose restart
```

## 🐛 Troubleshooting

### Erro: "ODBC Driver not found"
Certifique-se que o Dockerfile instalou os drivers corretamente:
```dockerfile
RUN ACCEPT_EULA=Y apt-get install -y msodbcsql18
```

### Erro: "No module named 'app'"
Execute do diretório raiz:
```bash
python run.py
```

### Banco SQLite não encontrado
Execute:
```bash
python seed_data.py
```

## 📄 Licença

MIT License - use livremente para projetos pessoais e comerciais.

## 👨‍💻 Suporte

Para dúvidas ou problemas, abra uma issue no repositório.

---

**Desenvolvido com ❤️ usando Flask + Azure SQL Database**
# data-plataform
