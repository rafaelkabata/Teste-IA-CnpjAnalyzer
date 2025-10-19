![Diagrama](https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer/blob/main/assets/logo.png)

# CNPJ Analyzer IES - Análise Automatizada com IA Multi-Agente

> Sistema inteligente de análise de CNPJ para Instituições de Ensino Superior, reduzindo tempo de análise de 30 minutos para menos de 30 segundos.

![Diagrama](https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer/blob/main/assets/cnpj_init.png)
![Diagrama](https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer/blob/main/assets/cnpj_2.png)
![Diagrama](https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer/blob/main/assets/cnpj_3.png)
![Diagrama](https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer/blob/main/assets/cnpj_4.png)
![Diagrama](https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer/blob/main/assets/cnpj_5.png)

## 📋 Índice

- [1. Guia de Instalação](#1-guia-de-instalação)
- [2. Visão Geral da Solução](#2-visão-geral-da-solução)
- [3. Arquitetura de Agentes](#3-arquitetura-de-agentes)
- [4. Estratégia de Análise](#4-estratégia-de-análise)
- [5. Stack Tecnológico](#5-stack-tecnológico)
- [6. Estratégia de Implementação](#6-estratégia-de-implementação)
- [7. Observabilidade e Monitoramento](#7-observabilidade-e-monitoramento)

---

## 1. Guia de Instalação

### 1.1 Pré-requisitos

Antes de começar, certifique-se de ter instalado:

**Backend (Python):**

- Python 3.11 ou superior ([Download](https://www.python.org/downloads/))
- pip (gerenciador de pacotes Python - instalado com Python)

**Frontend (Node.js):**

- Node.js 18+ ([Download](https://nodejs.org/))
- npm (gerenciador de pacotes Node - instalado com Node.js)

**Banco de Dados:**

- PostgreSQL 15+ ([Download](https://www.postgresql.org/download/))
  - Alternativa: Usar Supabase (banco de dados PostgreSQL na nuvem, gratuito)

**API Keys (Opcional - apenas para modo LLM):**

- ⚠️ **Não obrigatório:** O sistema funciona sem API Keys usando modo Template
- **Opcional:** Para usar IA na geração de justificativas:
  - Anthropic API Key (Claude) - [Criar conta](https://console.anthropic.com/)
  - OU OpenAI API Key (GPT-4) - [Criar conta](https://platform.openai.com/)

### 1.2 Instalação Rápida (Recomendado - Windows)

A forma mais fácil de iniciar o sistema completo (backend + frontend) no Windows é usar o script `start.bat`:

**Passo 1: Clone o repositório**

```bash
git clone https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer.git
cd Teste-IA-CnpjAnalyzer
```

**Passo 2: Configure as variáveis de ambiente**

```bash
# Copie o arquivo de exemplo
copy .env.example .env

# Edite o arquivo .env:
# DATABASE_URL=postgresql://user:pass@localhost:5432/cnpj_analyzer

# OPCIONAL - Apenas se quiser usar modo LLM (IA):
# ANTHROPIC_API_KEY=sk-ant-...
# ou
# OPENAI_API_KEY=sk-...
```

> **💡 Nota:** O sistema funciona perfeitamente **sem API Keys** usando o modo Template.
> As chaves de IA são necessárias apenas se você quiser justificativas geradas por LLM.

**Passo 3: Instale as dependências do backend**

```bash
# Crie um ambiente virtual Python
python -m venv venv

# Ative o ambiente virtual
venv\Scripts\activate

# Instale as dependências
pip install -r requirements.txt

# Instale o navegador para web scraping
playwright install chromium
```

**Passo 4: Instale as dependências do frontend**

```bash
cd cnpj-analyzer-frontend
npm install
cd ..
```

**Passo 5: Execute o sistema**

```bash
# Execute o script start.bat (abre backend e frontend automaticamente)
start.bat
```

O script `start.bat` irá:

1. Iniciar o backend na porta 8000 (FastAPI)
2. Iniciar o frontend na porta 3000 (Next.js)
3. Abrir automaticamente o navegador em http://localhost:3000

**Acessar a aplicação:**

- **Frontend (Interface Web):** http://localhost:3000
- **Backend (API Swagger):** http://localhost:8000/docs
- **Backend (ReDoc):** http://localhost:8000/redoc

### 1.3 Instalação Manual (Linux/Mac ou Desenvolvimento)

Se preferir instalar e executar manualmente cada componente:

#### Backend

**1. Clone e acesse o repositório:**

```bash
git clone https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer.git
cd Teste-IA-CnpjAnalyzer
```

**2. Crie ambiente virtual Python:**

```bash
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

**3. Instale dependências do backend:**

```bash
# Usando pip (recomendado)
pip install -r requirements.txt

# Ou usando Poetry
poetry install

# Instale o navegador Chromium para scraping do e-MEC
playwright install chromium
```

**4. Configure variáveis de ambiente:**

```bash
# Linux/Mac
cp .env.example .env

# Windows
copy .env.example .env

# Edite o arquivo .env:
# DATABASE_URL=postgresql://user:pass@localhost:5432/cnpj_analyzer

# OPCIONAL - Para usar modo LLM com IA:
# ANTHROPIC_API_KEY=sk-ant-...
# ou OPENAI_API_KEY=sk-...
```

> **💡 Nota:** As API Keys são opcionais. O sistema funciona sem elas usando templates.

**5. Configure o banco de dados:**

```bash
# Execute as migrations
alembic upgrade head
```

**6. Inicie o servidor backend:**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

**1. Acesse a pasta do frontend:**

```bash
cd cnpj-analyzer-frontend
```

**2. Instale as dependências:**

```bash
npm install
```

**3. Inicie o servidor de desenvolvimento:**

```bash
npm run dev
```

O frontend estará disponível em http://localhost:3000

### 1.4 Verificando a Instalação

Após iniciar o sistema, você pode verificar se tudo está funcionando:

**1. Teste o Backend:**
Acesse http://localhost:8000/docs e você verá a documentação interativa da API (Swagger UI).

**2. Teste o Frontend:**
Acesse http://localhost:3000 e você verá a interface web do CNPJ Analyzer.

**3. Teste a API (opcional):**

```bash
# Exemplo de chamada para análise de CNPJ
curl -X POST "http://localhost:8000/api/analyze" \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "00000000000191"}'
```

### 1.5 Habilitando o Modo LLM (Opcional)

Por padrão, o sistema usa **templates estruturados** para gerar justificativas (modo Template). Se você quiser usar **IA para justificativas mais elaboradas**, siga estes passos:

**Passo 1: Obtenha uma API Key**

Escolha um dos provedores:

**Opção A - Anthropic Claude (Recomendado):**

1. Acesse: https://console.anthropic.com/
2. Crie uma conta
3. Vá em "API Keys"
4. Crie uma nova chave
5. Copie a chave (formato: `sk-ant-...`)

**Opção B - OpenAI GPT:**

1. Acesse: https://platform.openai.com/
2. Crie uma conta
3. Vá em "API Keys"
4. Crie uma nova chave
5. Copie a chave (formato: `sk-...`)

**Passo 2: Configure a API Key no .env**

```bash
# Abra o arquivo .env
notepad .env  # Windows
nano .env     # Linux/Mac

# Adicione sua chave (escolha uma):
ANTHROPIC_API_KEY=sk-ant-sua-chave-aqui
# ou
OPENAI_API_KEY=sk-sua-chave-aqui
```

**Passo 3: Reinicie o backend**

```bash
# Pare o backend (Ctrl+C) e reinicie
uvicorn app.main:app --reload
# ou simplesmente execute start.bat novamente
```

**Como funciona:**

- ✅ **Sem API Key:** Sistema usa templates → Justificativas estruturadas e rápidas
- ✅ **Com API Key:** Sistema usa LLM → Justificativas mais naturais e elaboradas

**Custos estimados (modo LLM):**

- Claude Haiku: ~$0.25 por 1M tokens (~3.000 análises)
- Muito econômico para uso profissional

### 1.6 Estrutura de Dependências

**Backend (Python):**

```
Core Framework:
- FastAPI 0.109.0 (API REST)
- Uvicorn 0.27.0 (servidor ASGI)
- Pydantic 2.5.0 (validação de dados)

AI/LLM:
- LangChain 0.1.11 (orquestração de LLMs)
- LangGraph 0.0.26 (workflows de agentes)
- Anthropic API (Claude Haiku)

Database:
- SQLAlchemy 2.0.25 (ORM)
- PostgreSQL (via psycopg2-binary)
- Alembic 1.13.1 (migrations)

Outras:
- ReportLab 4.0.9 (geração de PDFs)
- Playwright 1.41.0 (web scraping e-MEC)
- httpx 0.26.0 (cliente HTTP assíncrono)
```

**Frontend (Node.js):**

```
Framework:
- Next.js 14.1.0 (React framework)
- React 18.2.0 (biblioteca UI)
- TypeScript 5+ (tipagem estática)

Bibliotecas:
- Recharts 3.3.0 (gráficos e visualizações)
- html2pdf.js 0.12.1 (exportação de PDFs)
```

### 1.7 Executando Testes

**Backend:**

```bash
# Todos os testes
pytest

# Com cobertura
pytest --cov=app --cov-report=html

# Apenas testes unitários
pytest tests/unit/

# Teste específico
pytest tests/unit/test_metrics.py::test_cadastral_status_metric
```

**Frontend:**

```bash
cd cnpj-analyzer-frontend
npm run lint
```

### 1.8 Solução de Problemas Comuns

**Problema: "playwright not found"**

```bash
# Solução: Instale o navegador Chromium
playwright install chromium
```

**Problema: "ModuleNotFoundError: No module named 'app'"**

```bash
# Solução: Certifique-se de estar na pasta raiz do projeto
cd Teste-IA-CnpjAnalyzer
# E que o ambiente virtual está ativado
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

**Problema: "Database connection error"**

```bash
# Solução: Verifique se o PostgreSQL está rodando
# e se as credenciais no .env estão corretas
# DATABASE_URL=postgresql://user:pass@localhost:5432/cnpj_analyzer
```

**Problema: "Port 8000 already in use"**

```bash
# Solução: Mude a porta ou mate o processo na porta 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -ti:8000 | xargs kill -9
```

**Problema: Frontend não carrega após npm install**

```bash
# Solução: Limpe o cache e reinstale
cd cnpj-analyzer-frontend
rm -rf node_modules package-lock.json  # Linux/Mac
rmdir /s /q node_modules & del package-lock.json  # Windows
npm install
```

### 1.9 Deploy em Produção

Para deploy em produção, recomendamos:

**Backend:**

- Railway (recomendado - free tier disponível)
- Render
- AWS EC2 + RDS
- Google Cloud Run

**Frontend:**

- Vercel (recomendado para Next.js)
- Netlify
- Railway

**Banco de Dados:**

- Supabase (recomendado - free tier generoso)
- Railway PostgreSQL
- AWS RDS

**Exemplo de deploy no Railway:**

```bash
# Instale Railway CLI
npm i -g @railway/cli

# Login e deploy
railway login
railway init
railway up
```

Consulte a [documentação de deploy](./docs/deployment.md) para mais detalhes.

---

## 2. Visão Geral da Solução

### 2.1 Descrição de Alto Nível

O CNPJ Analyzer é uma solução baseada em **arquitetura de IA multi-agente** que automatiza a análise de viabilidade de parcerias com Instituições de Ensino Superior (IES). O sistema consome dados de múltiplas fontes públicas, aplica critérios objetivos de risco através de 8 métricas ponderadas, e gera decisões justificadas em linguagem natural usando Large Language Models (LLMs).

### 2.2 Principais Componentes

```
┌─────────────────────────────────────────────────────────────────┐
│                        API REST (FastAPI)                        │
│                     Endpoints /analyze, /reports                 │
└────────────────────┬────────────────────────────────────────────┘
                     │
         ┌───────────▼──────────────┐
         │  Analysis Orchestrator    │
         │     (LangGraph)           │
         └───────────┬──────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
┌───────▼──────┐ ┌──▼────────┐ ┌▼──────────────┐
│Data Collector│ │   Risk    │ │   Decision    │
│    Agent     │ │  Analyzer │ │    Engine     │
│              │ │   Agent   │ │    (LLM)      │
└──────┬───────┘ └─────┬─────┘ └───────┬───────┘
       │               │               │
   ┌───▼───┐      ┌────▼────┐    ┌────▼────┐
   │ReceitaWS│     │8 Metrics│    │Claude   │
   │e-MEC   │     │Calculators│   │Haiku    │
   └────────┘     └─────────┘    └─────────┘
```

### 2.3 Comunicação Entre Componentes

1. **API Layer → Orchestrator**: Requisições HTTP síncronas (REST)
2. **Orchestrator → Agents**: Chamadas assíncronas via LangGraph state machine
3. **Agents → External APIs**: HTTP requests com circuit breaker e retry logic
4. **Agents → LLMs**: Chamadas via LangChain com fallback (Claude → GPT-4)
5. **State Persistence**: PostgreSQL para armazenamento de análises e resultados

**Padrões de Comunicação:**

- **Request/Response** para APIs síncronas
- **State Machine** (LangGraph) para orquestração de agentes
- **Event-driven** para logging e observabilidade (Sentry, estrutlog)

---

## 3. Arquitetura de Agentes

### 3.1 Agentes Propostos

O sistema implementa **3 agentes especializados** orquestrados por um workflow LangGraph:

#### **Agent 1: Data Collector**

**Responsabilidade:** Coleta e enriquecimento de dados de CNPJ

**Fontes de Dados:**

- ReceitaWS API (dados cadastrais, situação, capital social)
- e-MEC (credenciamento de IES, reconhecimento de cursos)
- CNPJs públicos (natureza jurídica, CNAEs)

**Saída:** Objeto estruturado `CNPJData` com todos os dados brutos coletados

**Tratamento de Falhas:**

- Circuit breaker para APIs indisponíveis
- Retry com backoff exponencial (3 tentativas)
- Fallback: dados parciais marcados como "incompletos"

#### **Agent 2: Risk Analyzer**

**Responsabilidade:** Cálculo objetivo de score de risco (0-100 pontos)

**Entradas:** Dados coletados pelo Data Collector

**Processamento:**

- Executa 8 calculadoras de métricas independentes
- Cada métrica retorna: `{score: 0-100, weight: float, justification: string}`
- Agrega scores ponderados: `Σ(score × weight)`

**Métricas Implementadas:**

1. **Situação Cadastral** (peso 0.25) - ATIVA = 100, SUSPENSA = 50, BAIXADA/NULA/INAPTA = 0 + **BLOQUEIO**
2. **Tempo de Registro** (peso 0.10) - Escala linear: <1 ano = 0, >10 anos = 100
3. **Capital Social** (peso 0.15) - Thresholds: <R$50k=0, R$100k=50, R$500k=100
4. **Natureza Jurídica** (peso 0.10) - S.A. = 100, LTDA = 80, outros = 60
5. **Match de CNAE** (peso 0.15) - Verifica CNAEs educacionais (8511, 8512, 8513) - Sem match = **BLOQUEIO**
6. **Credenciamento e-MEC** (peso 0.15) - Ativa=100, Em Processo=50, Sem Cred.=0
7. **Qualidade de Contato** (peso 0.05) - Valida email/telefone cadastrados
8. **Situação Especial** (peso 0.05) - Falência/Liquidação/Intervenção/**Recup. Judicial** = 0 + **BLOQUEIO**, Normal = 100

**Saída:** `RiskMetrics` com score total e breakdown detalhado

#### **Agent 3: Decision Engine (LLM-Powered)**

**Responsabilidade:** Geração de decisão final e justificativa em linguagem natural

**⚙️ Modos de Operação:**

- **Modo Template (Padrão):** Funciona **SEM necessidade de API Keys** - gera justificativas baseadas em templates estruturados
- **Modo LLM (Opcional):** Usa IA para justificativas mais elaboradas - requer configuração de API Keys

**Entradas:**

- Dados brutos do CNPJ
- Scores calculados pelo Risk Analyzer

**Processamento (Modo LLM):**

- Prompt engineering com Claude Haiku (fallback: GPT-4-mini)
- Context window: ~4k tokens (dados + métricas + template)
- Temperature: 0.3 (determinístico)

**Processamento (Modo Template):**

- Templates pré-configurados baseados em thresholds de score
- Justificativas estruturadas e determinísticas
- Zero custo, latência mínima

**Saída:** `Decision` contendo:

```python
{
  "approved": bool,
  "classification": {
    "level": "APROVADO" | "ATENÇÃO" | "REPROVADO",
    "description": str
  },
  "justification": str,  # 3-5 parágrafos
  "recommendations": List[str]  # 2-3 itens
}
```

**Thresholds de Classificação:**

- **APROVADO**: score ≥ 80
- **ATENÇÃO**: 60 ≤ score < 80
- **REPROVADO**: score < 60

### 3.2 Fluxo de Informação (LangGraph Workflow)

```python
START
  │
  ▼
┌─────────────────┐
│ collect_data    │  ← Data Collector Agent
└────────┬────────┘
         │ [CNPJData]
         ▼
┌─────────────────┐
│ analyze_risk    │  ← Risk Analyzer Agent
└────────┬────────┘
         │ [RiskMetrics]
         ▼
┌─────────────────┐
│ make_decision   │  ← Decision Engine
└────────┬────────┘
         │ [Decision]
         ▼
┌─────────────────┐
│ generate_pdf    │  ← PDF Report Generator
└────────┬────────┘
         │
         ▼
       END
```

**Estados Intermediários:**

- Cada agente atualiza o `state` compartilhado (dict)
- Falhas em qualquer etapa param o workflow e retornam erro estruturado
- State é persistido em PostgreSQL após cada transição

### 3.3 Justificativa das Escolhas

**Por que LangGraph?**

- Orquestração declarativa de agentes (vs. código imperativo)
- Rastreabilidade: cada transição de estado é logada
- Resilience: retry automático, checkpoints, rollback

**Por que separar em 3 agentes?**

- **Separation of Concerns**: dados ≠ análise ≠ decisão
- **Testabilidade**: cada agente pode ser testado isoladamente
- **Escalabilidade**: agentes podem ser paralelizados no futuro
- **Manutenibilidade**: mudanças em métricas não afetam coleta de dados

**Por que LLM apenas no final?**

- Custo: LLMs são caros (Claude Haiku ~$0.25/1M tokens)
- Determinismo: Cálculos numéricos devem ser exatos, não probabilísticos
- Auditabilidade: Métricas objetivas são rastreáveis; justificativas LLM são interpretativas

---

## 4. Estratégia de Análise

### 4.1 Dados Analisados

**Fontes Primárias:**

1. **ReceitaWS API** (`GET /cnpj/{cnpj}`)

   - Razão social, nome fantasia
   - Situação cadastral + data da situação
   - Data de abertura
   - Capital social declarado
   - Natureza jurídica (código e descrição)
   - CNAEs (principal + secundários)
   - Endereço completo
   - Email e telefone
2. **e-MEC Portal** (Web Scraping com Playwright)

   - Status de credenciamento (Ativa, Em Processo, Não Credenciada)
   - Cursos reconhecidos
   - Modalidades (presencial, EAD)
   - Conceito institucional (CI) se disponível

**Dados Derivados (Calculados):**

- Tempo de atividade (anos desde abertura)
- Match de CNAEs educacionais (booleano + lista de códigos)
- Completude de dados cadastrais (% de campos preenchidos)

### 4.2 Critérios de Classificação

**Sistema de Scoring Ponderado:**

| Métrica               | Peso | Critério de Aprovação                                                            |
| ---------------------- | ---- | ----------------------------------------------------------------------------------- |
| Situação Cadastral   | 0.25 | ATIVA = aprovado, outros =**BLOQUEIO**                                        |
| Tempo de Registro      | 0.10 | >5 anos = bom, <1 ano = risco                                                       |
| Capital Social         | 0.15 | >R$500k = ótimo, <R$50k = alto risco                                               |
| Natureza Jurídica     | 0.10 | S.A./EIRELI = melhor, MEI = inadequado                                              |
| Match CNAE Educacional | 0.15 | 100% match = aprovado, 0% =**BLOQUEIO**                                       |
| Credenciamento e-MEC   | 0.15 | Ativa = aprovado, sem credenc. = reprovado                                          |
| Qualidade de Contato   | 0.05 | Email + tel válidos = ok                                                           |
| Situação Especial    | 0.05 | Falência/Liquidação/Intervenção/**Recup. Judicial** = **BLOQUEIO** |

**Fórmula de Score Final:**

```python
total_score = min(100, Σ(metric.score × metric.weight))
```

**Regras de Bloqueio (overrides):**

- Situação cadastral != ATIVA (BAIXADA, NULA, INAPTA) → automático REPROVADO (score = 0)
- Situação especial = "Falência" → automático REPROVADO (score = 0)
- Situação especial = "Liquidação" → automático REPROVADO (score = 0)
- Situação especial = "Intervenção" → automático REPROVADO (score = 0)
- **Situação especial = "Recuperação Judicial" → automático REPROVADO (score = 0)**
- Sem CNAE educacional → automático REPROVADO (score = 0)

**Nota:** As regras de bloqueio utilizam normalização de texto (remoção de acentos) para garantir que variações como "Recuperação Judicial" ou "RECUPERACAO JUDICIAL" sejam detectadas corretamente.

### 4.3 Decisão Final

**Processo de Decisão:**

1. **Análise Quantitativa (Risk Analyzer)**

   - Calcula score 0-100
   - Aplica regras de bloqueio
   - Gera classificação preliminar
2. **Análise Qualitativa (Decision Engine - LLM)**

   - Recebe dados brutos + scores
   - Gera narrativa explicativa
   - Identifica nuances não captadas por métricas
   - Propõe recomendações de due diligence
3. **Consolidação**

   - Se regra de bloqueio = TRUE: `approved = False` (override)
   - Caso contrário: `approved = (score >= 80)`
   - Justificativa combina: scores objetivos + análise LLM

### 4.4 Formato de Saída

**JSON Response (`/api/analyze`):**

```json
{
  "id": "uuid",
  "cnpj": "12.345.678/0001-90",
  "status": "completed",
  "total_score": 87.5,
  "classification": {
    "level": "APROVADO",
    "description": "IES com credenciamento ativo e situação cadastral regular"
  },
  "decision": {
    "approved": true,
    "justification": "A UNIVERSIDADE EXEMPLO S.A. apresenta excelente perfil...",
    "recommendations": [
      "Validar documentação de credenciamento no e-MEC",
      "Confirmar ausência de processos trabalhistas pendentes"
    ]
  },
  "risk_metrics": {
    "cadastral_status": {"score": 100, "weight": 0.25, "justification": "..."},
    "registration_time": {"score": 95, "weight": 0.10, "justification": "..."},
    ...
  },
  "company_data": {
    "razao_social": "UNIVERSIDADE EXEMPLO S.A.",
    "situacao_cadastral": "ATIVA",
    "capital_social": "5000000.00",
    ...
  },
  "pdf_url": "https://s3.../report_uuid.pdf",
  "analyzed_at": "2025-10-19T12:34:56Z"
}
```

**Relatório PDF:**

- Header com logo configurável
- Seção 1: Dados cadastrais da empresa
- Seção 2: Classificação e score visual (badge colorido)
- Seção 3: Justificativa narrativa (2-4 parágrafos)
- Seção 4: Breakdown de métricas (tabela)
- Seção 5: Recomendações (bullet points)
- Footer: timestamp, watermark "CONFIDENCIAL"

---

## 5. Stack Tecnológico

### 5.1 Backend

| Categoria                   | Tecnologia   | Versão | Justificativa                                        |
| --------------------------- | ------------ | ------- | ---------------------------------------------------- |
| **Framework**         | FastAPI      | 0.109+  | Performance (async), auto-docs (OpenAPI), type hints |
| **Linguagem**         | Python       | 3.11+   | Ecossistema ML/AI maduro, produtividade              |
| **Orquestração IA** | LangGraph    | 0.0.26  | State machines para workflows complexos              |
|                             | LangChain    | 0.1.11  | Abstrações para LLMs, prompt templates             |
| **LLMs**              | Claude Haiku | 3.5     | Custo/performance (principal)                        |
|                             | GPT-4-mini   | -       | Fallback para redundância                           |
| **Database**          | PostgreSQL   | 15.x    | ACID, estruturação de dados, histó rico           |
| **ORM**               | SQLAlchemy   | 2.0+    | Type-safe, migrations (Alembic)                      |
| **PDF Generation**    | ReportLab    | 4.0.9   | Controle fino de layout, renderização rápida      |
| **Web Scraping**      | Playwright   | 1.41.0  | Headless browser, suporta JavaScript (e-MEC)         |
| **HTTP Client**       | httpx        | 0.26.0  | Async, connection pooling, retry                     |
| **Validation**        | Pydantic     | 2.5+    | Type safety, auto-validation, serialização         |
| **Testing**           | pytest       | 8.0+    | Fixtures, mocking, cobertura                         |
| **Logging**           | structlog    | 24.1+   | Logs estruturados (JSON), context injection          |
| **Monitoring**        | Sentry       | 1.40+   | Error tracking, performance monitoring               |

### 5.2 Frontend (Opcional - já implementado)

| Categoria           | Tecnologia | Versão | Justificativa                          |
| ------------------- | ---------- | ------- | -------------------------------------- |
| **Framework** | Next.js    | 14+     | SSR, file-based routing, otimizações |
| **Linguagem** | TypeScript | 5+      | Type safety, melhor DX                 |
| **UI**        | React      | 18+     | Componentização, ecossistema         |

### 5.3 Infraestrutura

| Serviço             | Provider Sugerido | Tier       | Custo Estimado/Mês |
| -------------------- | ----------------- | ---------- | ------------------- |
| **Hosting**    | Railway/Render    | Free/Hobby | $0-7                |
| **Database**   | Supabase          | Free       | $0 (500MB)          |
| **Storage**    | AWS S3            | Free tier  | $0 (<5GB)           |
| **Monitoring** | Sentry            | Free       | $0 (5k events/mês) |

### 5.4 Justificativa de Escolhas Técnicas

**Por que FastAPI?**

- **Performance:** 10-20x mais rápido que Flask (benchmarks uvicorn)
- **Developer Experience:** Auto-geração de docs, validação automática
- **Async nativo:** Crucial para I/O-bound tasks (APIs externas, LLMs)

**Por que Python?**

- Ecossistema de IA/ML mais maduro (LangChain, transformers, etc)
- Curva de aprendizado menor para cientistas de dados
- Bibliotecas robustas: ReportLab (PDF), Playwright (scraping)

**Por que Claude Haiku?**

- **Custo:** ~$0.25/1M tokens (vs GPT-4: $30/1M)
- **Latência:** ~500ms (vs GPT-4: 2-3s)
- **Qualidade:** Suficiente para geração de justificativas estruturadas

**Por que PostgreSQL?**

- ACID compliance para auditoria
- JSONB para armazenar análises complexas
- Full-text search para buscas em justificativas
- Supabase oferece tier gratuito generoso

**Por que LangGraph (não apenas LangChain)?**

- LangChain: ótimo para chains lineares, ruim para fluxos condicionais
- LangGraph: state machines explícitas, retry logic, checkpoints
- Rastreabilidade: cada transição é logada automaticamente

### 5.5 Considerações de Custo

**Estimativa Mensal (100 análises/dia, ~3k/mês):**

| Item                  | Quantidade    | Custo Unitário           | Total/Mês       |
| --------------------- | ------------- | ------------------------- | ---------------- |
| Claude Haiku tokens   | ~1.5M tokens  | $0.25/1M          | $0.38 |                  |
| ReceitaWS API calls   | 3k requests   | Grátis                   | $0               |
| e-MEC scraping        | 3k page loads | Custo computacional       | $2-5             |
| PostgreSQL (Supabase) | <500MB        | Grátis                   | $0               |
| S3 Storage            | ~300MB (PDFs) | $0.023/GB         | $0.01 |                  |
| Hosting (Railway)     | 1 app         | Hobby tier                | $5               |
| Sentry                | <5k events    | Grátis                   | $0               |
| **TOTAL**       |               |                           | **~$5-10** |

**Otimizações de Custo:**

- Cache de resultados e-MEC (90% hit rate esperado)
- Batch processing para reduzir cold starts
- GPT-4-mini fallback (20% mais barato que Claude)
- Compressão de PDFs antes de upload no S3

---

## 6. Estratégia de Implementação

### 6.1 MVP (Mínimo Viável)

**Funcionalidades Core:**

✅ **Fase 1 (2 semanas):** Coleta de Dados + Análise Básica

- [ ] API endpoint `POST /analyze` (síncrono, timeout 30s)
- [ ] Integração ReceitaWS (dados cadastrais)
- [ ] Cálculo de 4 métricas essenciais:
  - Situação cadastral
  - Tempo de registro
  - Capital social
  - Match de CNAE
- [ ] Decisão binária (APROVADO/REPROVADO) baseada em thresholds
- [ ] Response JSON estruturado
- [ ] Testes unitários para métricas

✅ **Fase 2 (1 semana):** LLM + PDF

- [ ] Integração Claude Haiku (justificativas)
- [ ] Gerador de PDF básico (ReportLab)
- [ ] Endpoint `GET /reports/{id}/pdf`
- [ ] Storage local (./reports)

✅ **Fase 3 (1 semana):** Web Scraping + Métricas Avançadas

- [ ] Scraper e-MEC (Playwright)
- [ ] Métrica de credenciamento
- [ ] Métricas restantes (natureza jurídica, contato, situação especial)
- [ ] Classificação em 3 níveis (APROVADO/ATENÇÃO/REPROVADO)

**MVP Final (4 semanas):**

- Input: CNPJ
- Output: JSON + PDF
- Cobertura: 8 métricas + LLM
- Infraestrutura: Local (desenvolvimento)

**Fora do Escopo MVP:**

- Autenticação
- Database persistence
- Frontend web
- Cloud deployment
- Circuit breakers avançados

### 6.2 Roadmap de Evolução

**V1.0 (MVP + 4 semanas):**

- [ ] Autenticação JWT
- [ ] PostgreSQL + migrations (Alembic)
- [ ] Histórico de análises (`GET /analyses`)
- [ ] Circuit breaker + retry logic
- [ ] Logs estruturados (structlog)
- [ ] Deploy Railway (free tier)
- [ ] CI/CD básico (GitHub Actions)

**V1.5 (+2 semanas):**

- [ ] Frontend Next.js (interface web)
- [ ] Busca e filtros de análises
- [ ] Upload de lote (CSV com CNPJs)
- [ ] Notificações por email (análise concluída)
- [ ] S3 storage para PDFs

**V2.0 (+4 semanas):**

- [ ] Análise assíncrona (Celery + Redis)
- [ ] Webhooks (callback quando análise completa)
- [ ] Machine Learning: modelo preditivo de inadimplência
  - Features: scores históricos + outcome real
  - Target: default em 12 meses (binary classification)
  - Modelo: LightGBM ou XGBoost
- [ ] Dashboard de métricas (Grafana)
- [ ] Multi-tenancy (suporte a múltiplos clientes)

**V3.0 (Futuro):**

- [ ] Análise de crédito completa (integração Serasa, SPC)
- [ ] OCR para upload de documentos (CNH, contratos)
- [ ] Workflow de aprovação (múltiplos níveis)
- [ ] Exportação para CRM (Salesforce, HubSpot)
- [ ] Mobile app (React Native)

### 6.3 Principais Desafios Técnicos

**1. Web Scraping do e-MEC**

- **Problema:** Portal não tem API pública, requer navegação JavaScript
- **Solução:** Playwright headless + estratégias anti-bloqueio:
  - User-Agent rotation
  - Rate limiting (max 10 req/min)
  - Caching agressivo (TTL 7 dias)
  - Fallback: marcar como "credenciamento não verificado"

**2. Latência de LLMs**

- **Problema:** Claude pode levar 2-5s para responder
- **Solução:**
  - Streaming de resposta (não implementado no MVP)
  - Prompts otimizados (<2k tokens)
  - Temperatura baixa (0.3) para respostas mais curtas
  - Fallback GPT-4-mini se Claude timeout (>10s)

**3. Consistência de Métricas**

- **Problema:** Dados de ReceitaWS podem estar desatualizados
- **Solução:**
  - Timestamp de coleta em cada análise
  - Disclaimer no PDF: "Dados coletados em DD/MM/YYYY"
  - Revalidação manual recomendada após 30 dias

**4. Custo de LLMs em Escala**

- **Problema:** 10k análises/mês = $25/mês apenas em LLM
- **Solução:**
  - Cache de justificativas para CNPJs repetidos (hit rate ~40%)
  - Modelos menores (Llama 3 8B local?) para casos simples
  - Justificativas template para scores extremos (>95 ou <20)

**5. Rastreabilidade de Decisões**

- **Problema:** Necessário explicar "por que foi reprovado?" para compliance
- **Solução:**
  - Logs estruturados: cada métrica justificada
  - Versionamento de prompts (Git)
  - Reproduzibilidade: seed fixo + temperatura baixa
  - Armazenamento de prompts/responses no DB

### 6.4 Estratégia de Testes

**Pirâmide de Testes:**

```
       /\
      /E2E\         (10%) - 2 cenários críticos
     /------\
    /Integração\    (30%) - APIs mockadas
   /------------\
  / Unitários   \   (60%) - Métricas, validators
 /----------------\
```

**1. Testes Unitários (60% cobertura):**

```python
# Cada métrica tem teste isolado
def test_cadastral_status_metric():
    metric = CadastralStatusMetric()
    result = metric.calculate({"situacao": "ATIVA"})
    assert result.score == 100
    assert result.justification contains "situação cadastral ativa"

# 10 fixtures JSON (cenários reais)
@pytest.fixture
def cnpj_aprovado_completo():
    return load_json("tests/fixtures/cnpj_aprovado_completo.json")
```

**2. Testes de Integração (30%):**

```python
# Workflow completo com APIs mockadas
@mock.patch("app.clients.api_cnpj.ReceitaWSClient.get_cnpj")
@mock.patch("app.clients.emec_scraper.EMecScraper.get_credentials")
def test_full_analysis_workflow(mock_emec, mock_receita):
    mock_receita.return_value = {...}  # Dados fake
    mock_emec.return_value = {"status": "ATIVA"}

    result = orchestrator.analyze("12345678000190")

    assert result.total_score > 80
    assert result.decision.approved == True
```

**3. Testes E2E (10%):**

- Cenário 1: CNPJ válido, IES credenciada → APROVADO
- Cenário 2: CNPJ com situação BAIXADA → REPROVADO

**Fixtures (10 cenários):**

1. `cnpj_aprovado_completo.json` - IES ideal (score ~95)
2. `cnpj_aprovado_ressalvas.json` - Score 82 (marginal)
3. `cnpj_atencao.json` - Score 68
4. `cnpj_reprovado.json` - Score 45
5. `cnpj_suspensa.json` - Situação suspensa
6. `cnpj_falencia.json` - Situação especial
7. `cnpj_sem_cnae_educacional.json` - CNAE incompatível
8. `cnpj_curso_livre.json` - Sem credenciamento e-MEC
9. `cnpj_dados_incompletos.json` - Missing fields
10. `cnpj_recuperacao_judicial.json` - Recuperação judicial

**Meta de Cobertura:**

- Unitários: 80%+
- Integração: 70%+
- Overall: 75%+

**CI/CD Pipeline (GitHub Actions):**

```yaml
on: [push, pull_request]
jobs:
  test:
    - lint (black, ruff, mypy)
    - unit tests (pytest)
    - integration tests (mocked APIs)
    - coverage report (fail se <70%)
  deploy:
    - if: branch == main && tests pass
    - deploy to Railway
```

---

## 7. Observabilidade e Monitoramento

### 7.1 Rastreabilidade de Decisões

**Princípio:** Toda decisão deve ser auditável e reproduzível.

**1. Logging Estruturado (structlog)**

Cada etapa do workflow gera logs JSON:

```python
logger.info(
    "metric_calculated",
    metric="cadastral_status",
    cnpj="12345678000190",
    score=100,
    justification="Situação cadastral ativa desde 2010",
    timestamp=datetime.utcnow().isoformat()
)
```

**Campos Obrigatórios em Todos os Logs:**

- `analysis_id` (UUID)
- `cnpj` (mascarado: 12.345.678/****-**)
- `step` (collect_data | analyze_risk | make_decision | generate_pdf)
- `timestamp` (ISO 8601)
- `user_id` (se autenticado)

**2. Database Persistence**

Tabela `analyses`:

```sql
CREATE TABLE analyses (
    id UUID PRIMARY KEY,
    cnpj VARCHAR(18) NOT NULL,
    total_score DECIMAL(5,2),
    classification VARCHAR(20),  -- APROVADO/ATENÇÃO/REPROVADO
    approved BOOLEAN,
    company_data JSONB,          -- Dados brutos ReceitaWS
    risk_metrics JSONB,          -- Breakdown de métricas
    decision JSONB,              -- Justification + recommendations
    llm_prompt TEXT,             -- Prompt enviado ao LLM
    llm_response TEXT,           -- Response completo do LLM
    llm_model VARCHAR(50),       -- claude-3-haiku-20240307
    llm_tokens_used INT,
    analyzed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_analyses_cnpj ON analyses(cnpj);
CREATE INDEX idx_analyses_created_at ON analyses(created_at DESC);
```

**Vantagens:**

- Reprodução exata: re-run do prompt com mesmos dados
- Auditoria: quem aprovou/reprovou, quando, por quê
- Debugging: comparação side-by-side de análises

**3. Versionamento de Prompts**

Prompts armazenados em arquivos Git (`app/prompts/decision_engine_v1.txt`):

```python
PROMPT_VERSION = "v1.2.0"  # Incrementado em cada mudança

# No log
logger.info("llm_call", prompt_version=PROMPT_VERSION, ...)
```

### 7.2 Métricas e KPIs

**Métricas Técnicas (exportadas para Sentry/Grafana):**

| Métrica                        | Tipo      | Threshold Alerta |
| ------------------------------- | --------- | ---------------- |
| `analysis.duration_seconds`   | Histogram | P95 > 30s        |
| `llm.latency_seconds`         | Histogram | P95 > 5s         |
| `api.receita_ws.error_rate`   | Counter   | >5%              |
| `emec.scrape_success_rate`    | Gauge     | <90%             |
| `pdf.generation_time_seconds` | Histogram | P95 > 10s        |

**Métricas de Negócio:**

| Métrica                | Cálculo               | Objetivo  |
| ----------------------- | ---------------------- | --------- |
| Taxa de Aprovação     | Aprovados / Total      | Monitorar |
| Score Médio            | AVG(total_score)       | ~70-80    |
| % Análises Incompletas | Missing data / Total   | <5%       |
| Custo por Análise      | Total LLM cost / Total | <$0.01    |

**Alertas Críticos:**

1. **ReceitaWS indisponível** (>50% error rate em 5min)

   - Ação: Pausar análises, notificar Slack
2. **e-MEC bloqueando requests** (>80% falhas)

   - Ação: Aumentar delay entre requisições
3. **LLM timeout** (>10% das chamadas)

   - Ação: Aumentar timeout, trocar modelo

### 7.3 Identificação e Correção de Erros

**1. Error Tracking (Sentry)**

```python
try:
    data = receita_client.get_cnpj(cnpj)
except HTTPError as e:
    sentry_sdk.capture_exception(e)
    logger.error("receita_api_error", cnpj=cnpj, status=e.status_code)
    raise AnalysisError("Falha ao coletar dados da Receita")
```

**Categorias de Erros Monitoradas:**

- `APIError` - Falhas em APIs externas
- `ValidationError` - Dados inválidos/incompletos
- `LLMError` - Timeout ou erro do LLM
- `BusinessLogicError` - Regras de negócio violadas

**2. Retry Logic com Backoff**

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(HTTPError)
)
def get_cnpj_data(cnpj: str):
    return requests.get(f"https://api.receitaws.com.br/cnpj/{cnpj}")
```

**3. Circuit Breaker**

```python
from app.utils.circuit_breaker import CircuitBreaker

emec_breaker = CircuitBreaker(
    failure_threshold=5,     # Abre após 5 falhas consecutivas
    recovery_timeout=60,     # Reabre após 60s
    expected_exception=HTTPError
)

@emec_breaker
def scrape_emec(cnpj):
    # Se circuit aberto, raise CircuitBreakerError
    return playwright.scrape(...)
```

**4. Debugging de Decisões LLM**

**Problema:** "Por que esse CNPJ foi reprovado?"

**Solução - Endpoint de Debug:**

```bash
GET /api/analyses/{id}/debug

Response:
{
  "analysis_id": "uuid",
  "total_score": 72,
  "metrics_breakdown": {
    "cadastral_status": {"score": 100, "weight": 0.25, "contribution": 25},
    "emec_credentials": {"score": 0, "weight": 0.15, "contribution": 0},  # ← Problema!
    ...
  },
  "llm_prompt": "Você é um analista...",
  "llm_response": "A IES não possui credenciamento...",
  "classification": "REPROVADO",
  "reason": "Score < 80 threshold"
}
```

**5. Health Checks**

```python
@app.get("/health")
def health_check():
    checks = {
        "database": check_db_connection(),
        "receita_api": check_receita_availability(),
        "llm": check_llm_availability(),
        "s3": check_s3_connection()
    }

    status = "healthy" if all(checks.values()) else "degraded"

    return {"status": status, "checks": checks}
```

**Monitoramento Externo:**

- UptimeRobot: ping `/health` a cada 5min
- Alerta se status != "healthy" por >10min

### 7.4 Dashboard de Observabilidade

**Grafana Panels (Sugestão):**

1. **Performance Panel**

   - Análises por hora (line chart)
   - P50/P95/P99 latency (heatmap)
   - Taxa de erro por componente (bar chart)
2. **Business Panel**

   - Taxa de aprovação (gauge)
   - Distribuição de scores (histogram)
   - Top 5 motivos de reprovação (pie chart)
3. **Cost Panel**

   - LLM tokens consumidos (counter)
   - Custo acumulado ($ / dia)
   - Projeção mensal

---

## 📊 Métricas de Sucesso

- **Tempo de análise:** <30 segundos (vs. 30 minutos manual)
- **Cobertura de testes:** >70%
- **Disponibilidade:** >99% uptime
- **Custo operacional:** <$10/mês (até 3k análises/mês)
- **Precisão:** >90% concordância com análise humana (após calibração)

---

## 📚 Documentação Adicional

- [Arquitetura Detalhada](./docs/architecture.md)
- [Especificação de API](./docs/api-specification.md)
- [Product Requirements](./docs/prd/index.md)
- [Guia de Contribuição](./CONTRIBUTING.md)

---


## 👤 Autor

**Rafael Kabata**

- GitHub: [@rafaelkabata](https://github.com/rafaelkabata)
- Email: rafaelkabata@icloud.com

---

**Versão:** 2.0.0 | **Última Atualização:** 2025-10-19
