# CNPJ Analyzer IES - Backend

Sistema automatizado de análise de CNPJ para Instituições de Ensino Superior (IES).

## Visão Geral

Este sistema automatiza a análise de registros de empresas brasileiras (CNPJs) para instituições de ensino, reduzindo o tempo de análise de 30 minutos para menos de 30 segundos. Utiliza uma arquitetura de IA multi-agente para coletar dados, analisar riscos usando 8 métricas ponderadas e gerar relatórios profissionais em PDF.

## Stack Tecnológico

- **Framework:** FastAPI 0.109+ (Python 3.11+)
- **Orquestração de IA:** LangGraph 0.0.26 + LangChain 0.1.11
- **LLM:** Claude Haiku (principal) / GPT-4-mini (fallback)
- **Database:** PostgreSQL 15.x (via Supabase)
- **Geração de PDF:** ReportLab 4.0.9
- **Web Scraping:** Playwright 1.41.0
- **Storage:** S3-compatible (boto3)
- **Testes:** pytest 8.0+ (cobertura mínima de 70%)

## Início Rápido

### Pré-requisitos

- Python 3.11+
- PostgreSQL 15.x (ou conta Supabase)
- Poetry (recomendado) ou pip

### Instalação

1. **Clone o repositório**
   ```bash
   git clone <repository-url>
   cd cnpj-analyzer-backend
   ```

2. **Crie o ambiente virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # No Windows: venv\Scripts\activate
   ```

3. **Instale as dependências**

   **Usando Poetry (recomendado):**
   ```bash
   poetry install
   ```

   **Usando pip:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Instale os navegadores do Playwright** (para scraping do e-MEC)
   ```bash
   playwright install chromium
   ```

5. **Configure as variáveis de ambiente**
   ```bash
   cp .env.example .env
   # Edite o arquivo .env com suas credenciais
   ```

6. **Execute as migrações do database**
   ```bash
   alembic upgrade head
   ```

### Executando a Aplicação

**Servidor de desenvolvimento:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Acesse a API:**
- Documentação da API (Swagger): http://localhost:8000/docs
- Documentação Alternativa (ReDoc): http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

### Executando os Testes

```bash
# Execute todos os testes com cobertura
pytest

# Execute um arquivo de teste específico
pytest tests/unit/test_metrics.py

# Execute com relatório de cobertura
pytest --cov=app --cov-report=html
```

## Estrutura do Projeto

```
cnpj-analyzer-backend/
├── app/
│   ├── main.py                    # Aplicação FastAPI
│   ├── config.py                  # Configuração de ambiente
│   ├── api/
│   │   └── routes/                # Endpoints da API
│   ├── agents/                    # Agentes de IA (Data Collector, Risk Analyzer, Decision Engine)
│   ├── metrics/                   # 8 calculadoras de métricas de risco
│   ├── models/                    # Modelos Pydantic & SQLAlchemy
│   ├── orchestrator/              # Workflow LangGraph
│   ├── repositories/              # Camada de acesso a dados
│   ├── utils/                     # Utilitários (PDF, cliente API, scraper)
│   └── prompts/                   # Templates de prompts LLM
├── tests/
│   ├── fixtures/                  # Fixtures JSON (10 cenários)
│   ├── unit/                      # Testes unitários
│   └── integration/               # Testes de integração
├── scripts/                       # Scripts utilitários
├── alembic/                       # Migrações de database
├── pyproject.toml                 # Dependências Poetry
├── requirements.txt               # Dependências Pip
└── README.md                      # Este arquivo
```

## Workflow de Desenvolvimento

### Qualidade de Código

**Formatar código:**
```bash
black app/ tests/
isort app/ tests/
```

**Lint de código:**
```bash
ruff check app/ tests/
mypy app/
```

**Hooks de pré-commit:**
```bash
pre-commit install
pre-commit run --all-files
```

### Migrações de Database

**Criar nova migração:**
```bash
alembic revision --autogenerate -m "description"
```

**Aplicar migrações:**
```bash
alembic upgrade head
```

**Reverter migração:**
```bash
alembic downgrade -1
```

## Variáveis de Ambiente

Veja `.env.example` para todas as variáveis de ambiente necessárias.

**Variáveis críticas:**
- `DATABASE_URL` - String de conexão PostgreSQL
- `ANTHROPIC_API_KEY` - Chave API Claude (LLM principal)
- `OPENAI_API_KEY` - Chave API OpenAI (LLM fallback)
- `S3_BUCKET_NAME`, `S3_ACCESS_KEY`, `S3_SECRET_KEY` - Storage S3 para PDFs
- `JWT_SECRET_KEY` - Segredo de autenticação (gere com `openssl rand -hex 32`)

## Documentação da API

### Endpoints Principais

- **POST /api/analyze** - Iniciar análise de CNPJ
- **GET /api/analyze/{id}/status** - Consultar progresso da análise
- **GET /api/analyses/{id}** - Obter resultado completo da análise
- **GET /api/analyses/history** - Listar análises recentes
- **GET /api/reports/{id}** - Baixar relatório PDF
- **POST /api/auth/login** - Autenticação de usuário
- **GET /health** - Health check

Documentação completa da API disponível em `/docs` quando o servidor estiver rodando.

## Estratégia de Testes

- **Testes Unitários:** Todas as 8 métricas, validação de CNPJ, geração de PDF
- **Testes de Integração:** Workflow completo com APIs mockadas
- **Fixtures:** 10 cenários JSON em `tests/fixtures/`
- **Meta de Cobertura:** 70%+ (obrigatório no CI)

## Deploy

**Plataforma:** Railway ou Render (tier gratuito)

**CI/CD:** GitHub Actions (lint → test → deploy)

**Monitoramento:** Sentry (tier gratuito, 5k eventos/mês)

## Documentação

- [PRD (Product Requirements Document)](./docs/prd/index.md)
- [Arquitetura Backend](./docs/architecture.md)
- [Arquitetura Frontend](./docs/frontend-architecture.md)
- [Brief do Projeto](./docs/brief.md)

## Contribuindo

1. Crie um branch de feature (`git checkout -b feature/story-1-3`)
2. Faça alterações e adicione testes
3. Execute testes e linters (`pytest && black . && ruff check .`)
4. Commit com conventional commits (`feat: add CNPJ validator`)
5. Push e crie pull request

## Licença

MIT License

## Suporte

Para questões ou problemas, contate a equipe de desenvolvimento ou consulte a documentação em `docs/`.

---

**Versão:** 2.0.0 | **Última Atualização:** 2025-10-19
