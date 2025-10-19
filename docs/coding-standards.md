# Padrões de Codificação - CNPJ Analyzer IES

**Versão:** 2.0.0
**Última Atualização:** 2025-10-19
**Time:** Principia Dev Team

---

## Índice

1. [Guia de Estilo Python](#guia-de-estilo-python)
2. [Guia de Estilo TypeScript/JavaScript](#guia-de-estilo-typescriptjavascript)
3. [Convenções de Commit Git](#convenções-de-commit-git)
4. [Padrões de Testes](#padrões-de-testes)
5. [Padrões de Documentação](#padrões-de-documentação)
6. [Checklist de Revisão de Código](#checklist-de-revisão-de-código)

---

## Guia de Estilo Python

### 1. Formatação de Código

**Ferramenta:** Black (comprimento de linha 100)

```bash
black --line-length 100 app/ tests/
```

**Configuração:** `pyproject.toml`
```toml
[tool.black]
line-length = 100
target-version = ['py311']
```

### 2. Ordenação de Imports

**Ferramenta:** isort (compatível com Black)

```bash
isort --profile black app/ tests/
```

**Ordem de Imports:**
1. Imports da biblioteca padrão
2. Imports de terceiros
3. Imports da aplicação local

**Exemplo:**
```python
# Standard library
import os
from datetime import datetime
from typing import Optional

# Third-party
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import structlog

# Local
from app.config import settings
from app.models.analysis import Analysis
from app.agents.data_collector import DataCollectorAgent
```

### 3. Linting

**Ferramenta:** Ruff (substitui flake8, pylint, isort, pyupgrade)

```bash
ruff check app/ tests/
```

**Configuração:** `pyproject.toml`
```toml
[tool.ruff]
line-length = 100
select = ["E", "F", "I", "N", "W", "UP", "B", "C4", "SIM"]
ignore = ["E501"]  # Black handles line length
```

**Regras:**
- `E`: pycodestyle errors
- `F`: pyflakes
- `I`: isort
- `N`: pep8-naming
- `W`: pycodestyle warnings
- `UP`: pyupgrade (Python 3.11+ syntax)
- `B`: flake8-bugbear
- `C4`: flake8-comprehensions
- `SIM`: flake8-simplify

### 4. Verificação de Tipos

**Ferramenta:** mypy (modo estrito)

```bash
mypy app/
```

**Configuração:** `pyproject.toml`
```toml
[tool.mypy]
python_version = "3.11"
strict = true
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

**Type Hints Obrigatórios:**
```python
# ✅ BOM
def calculate_metric(cnpj: str, weight: float) -> dict[str, float]:
    score = len(cnpj) * weight
    return {"score": score, "weight": weight}

# ❌ RUIM (sem type hints)
def calculate_metric(cnpj, weight):
    score = len(cnpj) * weight
    return {"score": score, "weight": weight}
```

### 5. Convenções de Nomenclatura

| Tipo | Convenção | Exemplo |
|------|-----------|---------|
| Funções | `snake_case` | `calculate_risk_score()` |
| Variáveis | `snake_case` | `total_score`, `cnpj_data` |
| Constantes | `UPPER_SNAKE_CASE` | `MAX_RETRIES`, `API_TIMEOUT` |
| Classes | `PascalCase` | `DataCollectorAgent`, `RiskAnalyzer` |
| Métodos privados | `_leading_underscore` | `_validate_cnpj()` |
| Variáveis de tipo | `PascalCase` | `T`, `ModelType` |

### 6. Docstrings

**Formato:** Google Style

```python
def analyze_cnpj(cnpj: str, timeout: int = 30) -> Analysis:
    """
    Analisa um CNPJ e retorna avaliação de risco.

    Args:
        cnpj: Número CNPJ de 14 dígitos (string numérica)
        timeout: Tempo máximo de execução em segundos (padrão: 30)

    Returns:
        Objeto Analysis contendo métricas, classificação e decisão

    Raises:
        ValueError: Se o formato do CNPJ for inválido
        TimeoutError: Se a análise exceder o timeout
        ExternalAPIError: Se API CNPJ ou e-MEC estiverem indisponíveis

    Example:
        >>> result = analyze_cnpj("12345678000195")
        >>> print(result.classification.level)
        "APROVADO"
    """
    pass
```

**Obrigatório para:**
- Todas as funções/métodos públicos
- Todas as classes
- Métodos privados complexos

### 7. Tratamento de Erros

**Exceções Customizadas:**
```python
# app/exceptions.py
class CNPJAnalyzerError(Exception):
    """Exceção base para CNPJ Analyzer"""
    pass

class InvalidCNPJError(CNPJAnalyzerError):
    """Lançada quando o formato do CNPJ é inválido"""
    pass

class ExternalAPIError(CNPJAnalyzerError):
    """Lançada quando chamadas a APIs externas falham"""
    pass
```

**Uso:**
```python
# ✅ BOM (exceção específica)
if not cnpj.isdigit() or len(cnpj) != 14:
    raise InvalidCNPJError(f"CNPJ must be 14 digits, got: {cnpj}")

# ❌ RUIM (exceção genérica)
if not cnpj.isdigit():
    raise Exception("Invalid CNPJ")
```

### 8. Logging

**Ferramenta:** structlog (logging estruturado JSON)

```python
import structlog

logger = structlog.get_logger()

# ✅ BOM (estruturado)
logger.info(
    "cnpj_analysis_completed",
    cnpj=cnpj,
    score=total_score,
    classification=classification.level,
    duration_seconds=duration,
)

# ❌ RUIM (não estruturado)
logger.info(f"Analysis completed for {cnpj} with score {total_score}")
```

**Níveis de Log:**
- `DEBUG`: Informações de diagnóstico detalhadas (desabilitado em produção)
- `INFO`: Mensagens informativas gerais (operações bem-sucedidas)
- `WARNING`: Eventos inesperados que não impedem a operação
- `ERROR`: Eventos de erro que impedem operações específicas
- `CRITICAL`: Falhas no nível do sistema que requerem atenção imediata

### 9. Async/Await

**Sempre use `async`/`await` para operações de I/O:**

```python
# ✅ BOM
async def fetch_cnpj_data(cnpj: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.API_CNPJ_BASE_URL}/{cnpj}")
        return response.json()

# ❌ RUIM (I/O bloqueante em contexto async)
async def fetch_cnpj_data(cnpj: str) -> dict:
    response = requests.get(f"{settings.API_CNPJ_BASE_URL}/{cnpj}")  # Blocks!
    return response.json()
```

### 10. Gerenciamento de Configuração

**Use Pydantic Settings:**

```python
# app/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ANTHROPIC_API_KEY: str
    DATABASE_URL: str
    ENVIRONMENT: str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True
    )

settings = Settings()
```

**❌ Nunca codifique secrets diretamente:**
```python
# RUIM
ANTHROPIC_API_KEY = "sk-ant-1234567890"  # ❌ NUNCA FAÇA ISSO
```

---

## Guia de Estilo TypeScript/JavaScript

### 1. Formatação de Código

**Ferramenta:** Prettier

```bash
prettier --write "src/**/*.{ts,tsx,js,jsx}"
```

**Configuração:** `.prettierrc`
```json
{
  "semi": true,
  "trailingComma": "es5",
  "singleQuote": false,
  "printWidth": 100,
  "tabWidth": 2
}
```

### 2. Linting

**Ferramenta:** ESLint com TypeScript

```bash
eslint "src/**/*.{ts,tsx}"
```

**Configuração:** `.eslintrc.json`
```json
{
  "extends": [
    "next/core-web-vitals",
    "plugin:@typescript-eslint/recommended"
  ],
  "rules": {
    "@typescript-eslint/no-unused-vars": "error",
    "@typescript-eslint/explicit-function-return-type": "warn"
  }
}
```

### 3. Convenções de Nomenclatura

| Tipo | Convenção | Exemplo |
|------|-----------|---------|
| Components | `PascalCase` | `CNPJForm`, `ResultsDisplay` |
| Funções | `camelCase` | `handleSubmit`, `fetchAnalysis` |
| Variáveis | `camelCase` | `totalScore`, `cnpjData` |
| Constantes | `UPPER_SNAKE_CASE` | `API_BASE_URL`, `MAX_RETRIES` |
| Types/Interfaces | `PascalCase` | `Analysis`, `MetricDetail` |
| Hooks | prefixo `use` | `useAnalysis`, `usePoll` |

### 4. Componentes React

**Componentes Funcionais com TypeScript:**

```typescript
// ✅ BOM
interface CNPJFormProps {
  onSubmit: (cnpj: string) => void;
  isLoading?: boolean;
}

export function CNPJForm({ onSubmit, isLoading = false }: CNPJFormProps) {
  const [cnpj, setCnpj] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(cnpj);
  };

  return (
    <form onSubmit={handleSubmit}>
      {/* ... */}
    </form>
  );
}
```

**❌ Evite exports padrão:**
```typescript
// RUIM
export default function CNPJForm() { ... }

// BOM
export function CNPJForm() { ... }
```

### 5. Segurança de Tipos

**Use TypeScript estrito:**

```typescript
// tsconfig.json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitAny": true
  }
}
```

**Defina tipos de API:**
```typescript
// types/api.ts
export interface Analysis {
  analysis_id: string;
  cnpj: string;
  status: "PENDING" | "IN_PROGRESS" | "COMPLETED" | "FAILED";
  risk_metrics: RiskMetrics;
  classification: Classification;
}
```

---

## Convenções de Commit Git

### 1. Formato de Mensagem de Commit

**Estrutura:**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Exemplo:**
```
feat(analyzer): add e-MEC credential validation

Implement Playwright-based web scraper to extract credentialing status
from e-MEC portal. Includes circuit breaker pattern for resilience.

Closes #42
```

### 2. Tipos

| Tipo | Descrição | Exemplo |
|------|-----------|---------|
| `feat` | Nova funcionalidade | `feat(api): add POST /api/analyze endpoint` |
| `fix` | Correção de bug | `fix(metrics): correct capital social calculation` |
| `docs` | Documentação | `docs(readme): update installation instructions` |
| `style` | Formatação (sem mudança de código) | `style: run black on analyzer module` |
| `refactor` | Reestruturação de código | `refactor(agents): extract common base class` |
| `test` | Adicionar/atualizar testes | `test(metrics): add fixtures for all scenarios` |
| `chore` | Tarefas de manutenção | `chore: update dependencies` |
| `perf` | Melhoria de performance | `perf(db): add index on cnpj column` |
| `ci` | Mudanças em CI/CD | `ci: add pytest coverage check` |

### 3. Escopos

Escopos comuns neste projeto:
- `api` - endpoints REST API
- `agents` - sistema multi-agente
- `metrics` - calculadores de métricas de risco
- `analyzer` - lógica de análise principal
- `reports` - geração de PDF
- `frontend` - UI Next.js
- `db` - Database/models
- `auth` - autenticação

### 4. Regras da Linha de Assunto

- Use modo imperativo ("add" não "added" ou "adds")
- Sem ponto final
- Máximo de 72 caracteres
- Comece com letra minúscula

### 5. Nomenclatura de Branches

**Formato:** `<type>/<ticket-id>-<short-description>`

**Exemplos:**
```
feat/123-add-emec-scraper
fix/456-cnpj-validation
docs/789-update-api-spec
```

---

## Padrões de Testes

### 1. Requisitos de Cobertura de Testes

**Mínimo:** 70% de cobertura geral
**Meta:** 80%+ de cobertura

**Verificar cobertura:**
```bash
pytest --cov=app --cov-report=term-missing --cov-report=html
coverage report --fail-under=70
```

### 2. Estrutura de Testes

**Use pytest com padrão AAA (Arrange-Act-Assert):**

```python
def test_calculate_cadastral_status_metric_ativa():
    # Arrange
    cnpj_data = {"situacao_cadastral": "ATIVA"}
    metric = CadastralStatusMetric()

    # Act
    result = metric.calculate(cnpj_data)

    # Assert
    assert result["score"] == 25
    assert result["weight"] == 25
    assert result["weighted_score"] == 25
    assert "ATIVA" in result["justification"]
```

### 3. Organização de Testes

```
tests/
├── fixtures/              # JSON test data
│   ├── cnpj_aprovado_completo.json
│   └── ...
├── unit/                  # Unit tests
│   ├── test_metrics.py
│   ├── test_agents.py
│   └── test_utils.py
├── integration/           # Integration tests
│   ├── test_api_endpoints.py
│   ├── test_agent_orchestration.py
│   └── test_pdf_generation.py
└── conftest.py           # Shared fixtures
```

### 4. Fixtures

**Use fixtures pytest para configuração compartilhada:**

```python
# conftest.py
import pytest
from app.models.analysis import Analysis

@pytest.fixture
def sample_cnpj_data():
    return {
        "cnpj": "12345678000195",
        "razao_social": "UNIVERSIDADE EXEMPLO S.A.",
        "situacao_cadastral": "ATIVA",
    }

@pytest.fixture
def mock_api_cnpj_client(mocker):
    client = mocker.Mock()
    client.fetch_cnpj.return_value = {"situacao_cadastral": "ATIVA"}
    return client
```

### 5. Mocking de APIs Externas

**Use pytest-mock para mocking:**

```python
def test_data_collector_agent_with_api_failure(mocker):
    # Mock external API to raise exception
    mocker.patch(
        "app.agents.data_collector.fetch_cnpj_data",
        side_effect=ExternalAPIError("API unavailable")
    )

    agent = DataCollectorAgent()

    with pytest.raises(ExternalAPIError):
        agent.collect("12345678000195")
```

### 6. Nomenclatura de Testes

**Padrão:** `test_<function_name>_<scenario>_<expected_outcome>`

**Exemplos:**
```python
def test_validate_cnpj_valid_format_returns_true()
def test_validate_cnpj_invalid_length_raises_error()
def test_calculate_metric_missing_data_returns_zero()
```

### 7. Testes de Frontend

**Use Jest + React Testing Library:**

```typescript
// CNPJForm.test.tsx
import { render, screen, fireEvent } from "@testing-library/react";
import { CNPJForm } from "./CNPJForm";

describe("CNPJForm", () => {
  it("submits valid CNPJ", () => {
    const onSubmit = jest.fn();
    render(<CNPJForm onSubmit={onSubmit} />);

    const input = screen.getByLabelText(/CNPJ/i);
    fireEvent.change(input, { target: { value: "12345678000195" } });

    const button = screen.getByRole("button", { name: /Analisar/i });
    fireEvent.click(button);

    expect(onSubmit).toHaveBeenCalledWith("12345678000195");
  });
});
```

---

## Padrões de Documentação

### 1. Estrutura do README

Todo repositório deve ter um README com:
- Descrição do projeto
- Pré-requisitos
- Instruções de instalação
- Executando a aplicação
- Testes
- Deploy
- Diretrizes de contribuição

### 2. Documentação de API

- OpenAPI/Swagger para REST APIs
- Descrições abrangentes de endpoints
- Exemplos de requisição/resposta
- Códigos e mensagens de erro

### 3. Comentários no Código

**Comente apenas o "porquê", não o "o quê":**

```python
# ✅ BOM (explica o "porquê")
# Retry 3 times because e-MEC is occasionally flaky during peak hours
@retry(max_attempts=3, backoff=2.0)
async def scrape_emec(cnpj: str) -> dict:
    pass

# ❌ RUIM (explica o "o quê" - código é auto-explicativo)
# This function scrapes e-MEC
async def scrape_emec(cnpj: str) -> dict:
    pass
```

### 4. Diagramas de Arquitetura

Use Mermaid para diagramas em Markdown:

```mermaid
graph TD
    A[API Request] --> B[Data Collector Agent]
    B --> C[Risk Analyzer Agent]
    C --> D[Decision Engine Agent]
    D --> E[Report Generator Agent]
```

---

## Checklist de Revisão de Código

### Para Revisores

- [ ] Código segue o guia de estilo (Black, Ruff, mypy passam)
- [ ] Todas as funções têm type hints
- [ ] Funções públicas têm docstrings
- [ ] Testes estão incluídos (70%+ de cobertura)
- [ ] Sem secrets ou credenciais no código
- [ ] Tratamento de erros é apropriado
- [ ] Logging usa formato estruturado
- [ ] Endpoints de API têm documentação OpenAPI
- [ ] Mensagem de commit Git segue convenções
- [ ] Sem código comentado
- [ ] Dependências adicionadas ao `requirements.txt`/`package.json`

### Para Autores (Antes do PR)

```bash
# Backend
black app/ tests/
isort app/ tests/
ruff check app/ tests/
mypy app/
pytest --cov=app --cov-report=term-missing

# Frontend
npm run lint
npm run type-check
npm run test
npm run build
```

---

## Resumo de Ferramentas

### Backend (Python)

| Ferramenta | Propósito | Comando |
|------------|-----------|---------|
| **Black** | Formatação de código | `black app/` |
| **isort** | Ordenação de imports | `isort app/` |
| **Ruff** | Linting | `ruff check app/` |
| **mypy** | Verificação de tipos | `mypy app/` |
| **pytest** | Testes | `pytest --cov=app` |

### Frontend (TypeScript)

| Ferramenta | Propósito | Comando |
|------------|-----------|---------|
| **Prettier** | Formatação de código | `prettier --write src/` |
| **ESLint** | Linting | `eslint src/` |
| **TypeScript** | Verificação de tipos | `tsc --noEmit` |
| **Jest** | Testes | `npm test` |

### Git

| Ferramenta | Propósito | Comando |
|------------|-----------|---------|
| **Commitizen** | Commits interativos | `cz commit` |
| **Husky** | Git hooks | (executa automaticamente no commit) |

---

## Pre-commit Hooks

**Instalação:** `.pre-commit-config.yaml`

```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 24.1.1
    hooks:
      - id: black
        language_version: python3.11

  - repo: https://github.com/pycqa/isort
    rev: 5.13.2
    hooks:
      - id: isort

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.15
    hooks:
      - id: ruff

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.8.0
    hooks:
      - id: mypy
```

**Instalar hooks:**
```bash
pip install pre-commit
pre-commit install
```

---

**Fim dos Padrões de Codificação**
