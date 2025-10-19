# CNPJ Analyzer IES - Documento de Arquitetura Backend

**Versão:** 2.0.0
**Última Atualização:** 2025-10-19
**Responsável pelo Documento:** Equipe de Arquitetura (Winston)

---

## Registro de Alterações

| Data | Versão | Descrição | Autor |
|------|---------|-------------|--------|
| 2025-10-19 | 2.0.0 | Tradução para português brasileiro | Claude |
| 2025-10-17 | 1.0 | Arquitetura backend inicial para MVP do CNPJ Analyzer IES | Winston (Arquiteto) |

---

## Introdução

Este documento descreve a arquitetura backend do **CNPJ Analyzer IES**, um sistema multi-agente de IA que automatiza a análise de CNPJ (cadastro nacional de pessoa jurídica) para instituições educacionais. Seu objetivo principal é servir como blueprint arquitetural orientador para desenvolvimento impulsionado por IA, garantindo consistência e aderência aos padrões e tecnologias escolhidos.

**Relação com a Arquitetura Frontend:**
Um Documento de Arquitetura Frontend separado detalhará o design do frontend Next.js 14+. Este documento de arquitetura backend é definitivo para todos os serviços backend, contratos de API, modelos de dados e decisões de infraestrutura.

### Template Inicial ou Projeto Existente

**N/A** - Este é um projeto greenfield construído do zero sem um template inicial. O backend será inicializado manualmente seguindo as melhores práticas do FastAPI e o padrão de monólito modular definido neste documento.

---

## Arquitetura de Alto Nível

### Resumo Técnico

O backend do CNPJ Analyzer é um **monólito modular** construído com Python 3.11+ e FastAPI, orquestrando três agentes de IA especializados via LangGraph: Data Collector, Risk Analyzer e Decision Engine. O sistema consome APIs externas (API CNPJ e e-MEC), aplica um framework de risco com 8 métricas, gera justificativas com LLM usando Claude Haiku ou GPT-4-mini, e produz relatórios PDF com marca usando ReportLab. A arquitetura prioriza entrega rápida do MVP com hospedagem em tier gratuito (Railway/Render) enquanto mantém separação limpa de responsabilidades para escalabilidade futura para 500+ análises/dia.

### Visão Geral de Alto Nível

**Estilo Arquitetural:** Monólito Modular com Padrão Multi-Agente de IA

**Justificativa:** O PRD especifica explicitamente um monólito modular (NÃO microsserviços) para balancear simplicidade no desenvolvimento do MVP com separação limpa de responsabilidades. Esta abordagem:
- Reduz complexidade operacional (unidade única de deployment)
- Simplifica debugging e desenvolvimento
- Permite refatoração futura para microsserviços se a escalabilidade demandar
- Mantém limites claros de módulos para testabilidade

**Estrutura de Repositórios:** Abordagem multi-repo
- **Repositório Backend:** `cnpj-analyzer-backend` (Python/FastAPI)
- **Repositório Frontend:** `cnpj-analyzer-frontend` (Next.js - documento separado)

**Justificativa do PRD:** Ciclos de deployment independentes, stacks tecnológicas diferentes, propriedade mais clara das equipes conforme a Principia escala.

**Arquitetura de Serviço:** Aplicação única FastAPI com módulos internos:
- `/app/agents/` - Implementações de agentes de IA (Data Collector, Risk Analyzer, Decision Engine)
- `/app/metrics/` - Módulos de cálculo das 8 métricas de risco
- `/app/api/` - Endpoints REST API
- `/app/models/` - Modelos de dados Pydantic
- `/app/utils/` - Utilitários compartilhados (cliente API, gerador PDF)

**Fluxo Principal do Usuário:**
1. Analista submete CNPJ via interface web (frontend chama POST /api/analyze)
2. Backend orquestra 3 agentes de IA sequencialmente:
   - **Data Collector**: Busca dados CNPJ da API CNPJ + scraping e-MEC
   - **Risk Analyzer**: Aplica 8 métricas ponderadas → calcula score (0-100)
   - **Decision Engine**: Classifica resultado + gera justificativa via LLM
3. Gerador PDF cria relatório com marca Principia
4. Relatório armazenado em storage compatível com S3 (retenção de 24h)
5. Frontend exibe resultados + link de download do PDF

**Decisões Arquiteturais Chave:**

1. **LangGraph para Orquestração Multi-Agente**
   - **Por quê:** Construído especificamente para orquestrar múltiplos agentes de IA com gerenciamento de estado
   - **Alternativa Considerada:** Orquestração manual com tarefas assíncronas
   - **Trade-off:** Adiciona dependência de framework mas fornece tratamento robusto de estado e observabilidade

2. **Monólito Modular ao invés de Microsserviços**
   - **Por quê:** Escopo do MVP não justifica complexidade de microsserviços
   - **Caminho Futuro:** Limites de módulos projetados para permitir extração futura de serviços

3. **Processamento Síncrono (MVP)**
   - **Por quê:** Tempo de análise sub-30 segundos atende requisitos sem complexidade assíncrona
   - **Futuro:** Pode adicionar Celery/Redis para processamento assíncrono se volume crescer além de 10 requisições simultâneas

4. **PostgreSQL para Estado Mínimo**
   - **Por quê:** Armazena apenas metadados de análise (histórico, referências PDF) - não dados completos de CNPJ
   - **Conformidade:** Sem armazenamento de PII além de 24 horas (consideração LGPD)

### Diagrama de Projeto de Alto Nível

```mermaid
graph TB
    subgraph "Frontend (Next.js - Repo Separado)"
        UI[Interface Web]
    end

    subgraph "Monólito Backend (FastAPI)"
        API[API Gateway<br/>FastAPI Routes]

        subgraph "Orquestrador Multi-Agente (LangGraph)"
            DC[Data Collector Agent]
            RA[Risk Analyzer Agent]
            DE[Decision Engine Agent]
        end

        subgraph "Módulos Centrais"
            M1[Métrica Regularidade]
            M2[Métrica Maturidade]
            M3[Métrica Capital Social]
            M4[Métrica Natureza Jurídica]
            M5[Métrica CNAE Educacional]
            M6[Métrica Integridade]
            M7[Métrica Situações Especiais]
            M8[Métrica Validação e-MEC]
            PDF[Gerador PDF<br/>ReportLab]
        end

        DB[(PostgreSQL<br/>Supabase)]
    end

    subgraph "Serviços Externos"
        CNPJ_API[API CNPJ<br/>open.cnpja.com]
        EMEC[Portal e-MEC<br/>Scraping via Playwright]
        LLM[LLM API<br/>Claude Haiku / GPT-4-mini]
        S3[Storage Compatível S3<br/>Arquivos PDF - 24h]
    end

    UI -->|POST /api/analyze| API
    UI -->|GET /api/analyses/history| API
    UI -->|GET /api/reports/{id}| API

    API --> DC
    DC -->|Buscar Dados CNPJ| CNPJ_API
    DC -->|Scraping Credenciais| EMEC
    DC --> RA

    RA --> M1
    RA --> M2
    RA --> M3
    RA --> M4
    RA --> M5
    RA --> M6
    RA --> M7
    RA --> M8

    RA --> DE
    DE -->|Gerar Justificativa| LLM
    DE --> PDF
    PDF -->|Upload Relatório| S3

    API -->|Armazenar Metadados| DB
    API -->|Consultar Histórico| DB
```

### Padrões Arquiteturais e de Design

**1. Padrão Multi-Agente (Orquestração de IA)**
- **Descrição:** LangGraph orquestra três agentes de IA sequenciais (Data Collector → Risk Analyzer → Decision Engine), cada um com responsabilidades distintas e gerenciamento de estado
- **Justificativa:** Alinha com requisito de arquitetura multi-agente do PRD. LangGraph fornece persistência de estado embutida, tratamento de erros e observabilidade para fluxos complexos de agentes. Permite testes independentes e evolução de cada agente.
- **Alternativa Considerada:** Cadeia manual de tarefas assíncronas com Celery - rejeitada para MVP devido à complexidade adicional de infraestrutura

**2. Padrão Repository (Acesso a Dados)**
- **Descrição:** Abstrai todas as operações de banco de dados por trás de interfaces de repository (`AnalysisRepository`, `UserRepository`)
- **Justificativa:** Permite fácil mocking para testes, potencial migração futura de banco de dados, e separação clara entre lógica de negócio e persistência de dados
- **Implementação:** Camada fina - MVP usa SQLAlchemy ORM com wrapper de repository

**3. Dependency Injection (Nativo FastAPI)**
- **Descrição:** Usa `Depends()` do FastAPI para injetar serviços, repositories e configuração
- **Justificativa:** Promove testabilidade, reduz acoplamento forte, alinha com melhores práticas do FastAPI
- **Exemplo:** `def analyze_cnpj(cnpj: str, orchestrator: Orchestrator = Depends(get_orchestrator))`

**4. Padrão Circuit Breaker (APIs Externas)**
- **Descrição:** Implementa circuit breaker para scraper e-MEC para falhar rapidamente após 3 falhas consecutivas (cooldown de 5 minutos)
- **Justificativa:** PRD Story 1.8 AC#6 requer explicitamente isso. Previne falhas em cascata quando e-MEC está indisponível
- **Biblioteca:** Implementação customizada usando Redis para rastreamento de estado (alternativa: biblioteca `pybreaker`)

**5. Retry com Exponential Backoff (Clientes HTTP)**
- **Descrição:** Todas chamadas de API externas (API CNPJ, LLM API) usam retry com exponential backoff (3 tentativas, delays 1s → 2s → 4s)
- **Justificativa:** PRD FR3 e Story 1.7 AC#2 requerem lógica de retry para requisições falhas
- **Biblioteca:** `httpx` com custom retry transport ou decorator `tenacity`

**6. Padrão Strategy (Cálculo de Métricas)**
- **Descrição:** Cada uma das 8 métricas implementa uma interface comum `MetricCalculator` com `calculate(cnpj_data) -> MetricResult`
- **Justificativa:** Permite testes independentes de cada métrica, fácil adição de novas métricas pós-MVP, separação clara da lógica de pontuação
- **Estrutura:**
  ```python
  class MetricCalculator(Protocol):
      def calculate(self, cnpj_data: CNPJData) -> MetricResult: ...
  ```

**7. Padrão Template Method (Geração de PDF)**
- **Descrição:** Classe base de gerador PDF define estrutura (cabeçalho → seções → rodapé), subclasses customizam conteúdo
- **Justificativa:** Marca consistente em todos os PDFs enquanto permite flexibilidade para diferentes tipos de relatório na Fase 2
- **Futuro:** Pode estender para diferentes formatos de relatório (detalhado vs resumo)

---

## Stack Tecnológica

### Infraestrutura Cloud

- **Provedor:** Nenhum (MVP) - Hospedagem PaaS tier gratuito
- **Serviços Chave:**
  - **Hospedagem:** Railway ou Render (tier gratuito para backend)
  - **Banco de Dados:** Supabase PostgreSQL (tier gratuito: 500MB storage, 2GB transfer)
  - **Storage:** Serviço compatível S3 via Supabase ou Cloudflare R2 (tier gratuito)
  - **Monitoramento:** Sentry (tier gratuito: 5k eventos/mês)
- **Regiões de Deployment:** US East (padrão para tiers gratuitos, latência aceitável para Brasil)
- **Justificativa:** PRD Seção 4.4 explicitamente visa $0 de custos de infraestrutura para MVP

### Tabela de Stack Tecnológica

| Categoria | Tecnologia | Versão | Propósito | Justificativa |
|----------|-----------|---------|-----------|---------------|
| **Linguagem** | Python | 3.11+ | Linguagem backend principal | Excelente ecossistema AI/ML (LangChain, LangGraph), forte suporte async, expertise da equipe, type hints para segurança |
| **Framework** | FastAPI | 0.109.0 | Framework web | Alta performance, documentação OpenAPI automática, async nativo, excelente sistema DI, integração Pydantic |
| **Orquestração IA** | LangGraph | 0.0.26 | Workflow multi-agente | Construído especificamente para orquestração de agentes, gerenciamento de estado, observabilidade, do ecossistema LangChain |
| **Framework IA** | LangChain | 0.1.11 | Integração LLM | Interface unificada para Claude/GPT-4, templates de prompt, parsers de output, composição de chains |
| **Cliente HTTP** | httpx | 0.26.0 | Chamadas API externas | Cliente HTTP async moderno, connection pooling, suporte retry, substitui requests |
| **Web Scraping** | Playwright | 1.41.0 | Scraping e-MEC | Automação de navegador headless, lida com conteúdo renderizado JS, mais confiável que BeautifulSoup para sites modernos |
| **Geração PDF** | ReportLab | 4.0.9 | Criação de relatórios PDF | Padrão da indústria para geração PDF em Python, controle fino de layout, suporta português brasileiro |
| **Validação** | Pydantic | 2.5.0 | Validação de dados | Nativo FastAPI, tipagem forte, validação automática request/response, mensagens de erro claras |
| **ORM Banco de Dados** | SQLAlchemy | 2.0.25 | Abstração de banco de dados | ORM maduro, suporte async, queries type-safe com plugin mypy, migração via Alembic |
| **Migração Banco de Dados** | Alembic | 1.13.1 | Migrações de schema | Ferramenta de migração do SQLAlchemy, controle de versão para schema de banco de dados |
| **Banco de Dados** | PostgreSQL | 15.x | Banco de dados relacional | Robusta conformidade ACID, suporte JSON para campos flexíveis, tier gratuito via Supabase |
| **Framework de Testes** | pytest | 8.0.0 | Testes unitários/integração | Padrão de fato para Python, rico ecossistema de plugins, sistema de fixtures, suporte async |
| **Cobertura de Testes** | pytest-cov | 4.1.0 | Relatórios de cobertura | PRD requer 70% de cobertura backend (NFR12) |
| **Mocking HTTP** | pytest-httpx | 0.29.0 | Mock de APIs externas | Mock de requisições httpx para testes offline, requisito Story 1.3 |
| **Autenticação** | PyJWT | 2.8.0 | Geração de token JWT | Implementação JWT leve para endpoints de autenticação |
| **Hashing de Senha** | passlib[bcrypt] | 1.7.4 | Armazenamento seguro de senha | Padrão da indústria para hashing de senha |
| **Config Ambiente** | python-dotenv | 1.0.0 | Carregar arquivos .env | Gerenciamento simples de variáveis de ambiente para dev local |
| **Formatação Código** | Black | 24.1.1 | Formatador de código | Formatador opinativo, zero config, consistência em toda codebase |
| **Ordenação Imports** | isort | 5.13.2 | Organização de imports | Compatível com Black, força ordem consistente de imports |
| **Linting** | Ruff | 0.2.0 | Linter Python rápido | Substitui Flake8, pycodestyle, pydocstyle - 10-100x mais rápido, ecossistema crescente |
| **Type Checking** | mypy | 1.8.0 | Análise de tipo estática | Detecta erros de tipo pré-runtime, força type hints, integra com Pydantic |
| **Gerenciador Processos** | uvicorn | 0.27.0 | Servidor ASGI | Servidor recomendado do FastAPI, hot reload para dev, pronto para produção |
| **Logging** | structlog | 24.1.0 | Logging estruturado | Logs JSON para integração Sentry, propagação de contexto, performance |
| **Agendamento Tarefas** | APScheduler | 3.10.4 | Jobs em background | Job diário de limpeza de PDF (deletar PDFs expirados do S3) |
| **Cliente S3** | boto3 | 1.34.34 | Storage compatível S3 | AWS SDK para Python, funciona com serviços compatíveis S3 |

**Dependências Adicionais (IA/LLM):**
- **anthropic** (0.18.1) - Cliente API Claude
- **openai** (1.12.0) - Cliente API GPT-4 (fallback)

**Ferramentas de Desenvolvimento:**
- **pre-commit** (3.6.0) - Git hooks para linting
- **ipython** (8.21.0) - REPL aprimorado para debugging

---

## Modelos de Dados

### Modelos de Domínio Centrais

**CNPJData** - Informações completas de CNPJ da API CNPJ (ver PRD FR1-FR5)
- Modelo Pydantic com todos os campos da API CNPJ
- Campos chave: cnpj, razao_social, situacao_cadastral, capital_social, data_inicio_atividade, cnae_fiscal_principal, situacao_especial

**EMecData** - Resultados do scraping e-MEC
- credentialed: bool, status_text: str, url: Optional[str]
- curso_livre_exemption: bool

**MetricResult** - Output padronizado de métrica
- metric_name, score, max_score, weight, details, requires_manual_review

**RiskAnalysisResult** - Análise agregada
- analysis_id, total_score (-70 a 100), metric_results, requires_manual_review

**FinalDecision** - Resultado completo
- Classificação (APROVADO/APROVADO COM RESSALVAS/ATENÇÃO/REPROVADO)
- justification (gerada por LLM), pdf_report_url

---

## Resumo de Componentes

### 1. Data Collector Agent (`/app/agents/data_collector.py`)
- Busca CNPJ da API CNPJ + scraping e-MEC
- httpx (retry 3x) + Playwright (circuit breaker)

### 2. Risk Analyzer Agent (`/app/agents/risk_analyzer.py`)
- Executa 8 métricas, agrega score
- Métricas em `/app/metrics/` (regularidade, maturidade, capital_social, etc.)

### 3. Decision Engine Agent (`/app/agents/decision_engine.py`)
- Classifica score, gera justificativa via LLM
- Claude Haiku → GPT-4-mini fallback

### 4. Gerador PDF (`/app/utils/pdf_generator.py`)
- ReportLab com marca Principia
- Upload para S3 (expiração 24h)

### 5. API Gateway (`/app/api/routes/`)
- 7 endpoints REST (ver PRD Story 1.4)
- Autenticação JWT, rate limiting, documentação OpenAPI

---

## Schema de Banco de Dados (PostgreSQL 15)

```sql
-- Tabela de usuários
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Metadados de análise (mínimo, sem dados completos de CNPJ)
CREATE TABLE analysis_metadata (
    analysis_id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    cnpj_masked VARCHAR(18) NOT NULL,  -- XX.XXX.XXX/****-**
    total_score INT NOT NULL,
    classification VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Relatórios PDF (temporário, retenção 24h)
CREATE TABLE pdf_reports (
    report_id UUID PRIMARY KEY,
    analysis_id UUID REFERENCES analysis_metadata(analysis_id),
    s3_key VARCHAR(500) NOT NULL,
    expires_at TIMESTAMP NOT NULL
);
```

---

## Árvore de Código Fonte

```
cnpj-analyzer-backend/
├── app/
│   ├── main.py                    # Aplicação FastAPI
│   ├── config.py                  # Configuração de ambiente
│   ├── api/routes/                # Endpoints REST
│   ├── agents/                    # 3 agentes de IA
│   ├── metrics/                   # 8 calculadores de métricas
│   ├── orchestrator/workflow.py   # LangGraph
│   ├── models/                    # Pydantic + SQLAlchemy
│   ├── repositories/              # Camada de acesso a dados
│   └── utils/                     # pdf_generator, api_client, etc.
├── tests/
│   ├── fixtures/                  # 10 fixtures JSON (Story 1.3)
│   ├── unit/                      # Testes de métricas + agentes
│   └── integration/               # Testes E2E de workflow
├── .env.example
├── pyproject.toml                 # Dependências Poetry
└── README.md
```

---

## Notas Críticas de Implementação

**Tratamento de Erros:**
- Retry com exponential backoff para todas APIs externas
- Circuit breaker para e-MEC (3 falhas → cooldown 5min)
- Logging estruturado com IDs de correlação

**Segurança:**
- Autenticação JWT (1h access, 7d refresh)
- Hashing de senha bcrypt
- CNPJ mascarado em logs: XX.XXX.XXX/****-**
- Sem armazenamento de PII além de 24h

**Testes:**
- 70%+ de cobertura requerida (pytest-cov)
- Usar fixtures JSON para dev offline
- Mock de todas APIs externas com pytest-httpx

**Padrões de Codificação:**
- Black + isort + Ruff + mypy (strict)
- Type hints obrigatórios
- Padrão Repository para acesso ao BD
- Ver Story 1.6 para diretrizes detalhadas

---

## Deployment

**Plataforma:** Railway ou Render (tier gratuito)

**CI/CD:** GitHub Actions (lint → test → deploy)

**Ambientes:**
- Local: arquivo .env
- Produção: variáveis de ambiente da plataforma

**Monitoramento:** Sentry (tier gratuito)

---

## Próximos Passos

1. **Criar 10 fixtures JSON** (Story 1.3) - bloqueador CRÍTICO
2. **Inicializar repositórios** (Stories 1.1, 1.2)
3. **Iniciar desenvolvimento Epic 1** (8 stories, ~2 semanas)

**Cronograma:** 4-6 semanas para MVP (1 desenvolvedor full-time)

**Referências:** PRD v1.1 para requisitos detalhados

---

_Fim do Documento de Arquitetura - Anexar ao architecture.md principal_
