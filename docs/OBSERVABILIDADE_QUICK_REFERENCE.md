# 🔍 Observabilidade - Quick Reference

**TL;DR:** Sistema completo de observabilidade implementado com Sentry + Logs Estruturados + Métricas + Health Checks

---

## 🚀 Endpoints Criados

| Endpoint | Descrição | Uso |
|----------|-----------|-----|
| `GET /api/health` | Health check básico | Load balancers |
| `GET /api/health/detailed` | Health check com dependências | Monitoramento completo |
| `GET /api/metrics` | Métricas de performance | Dashboards, alertas |

---

## 📊 O Que Foi Implementado?

### ✅ 1. Sentry (Error Tracking)
- **Arquivo:** `app/observability/sentry_config.py`
- **Config:** `settings.SENTRY_DSN`
- **Features:**
  - Captura automática de exceções
  - Stack traces completos
  - Breadcrumbs (últimas 100 ações)
  - Performance monitoring
  - Release tracking

### ✅ 2. Logs Estruturados
- **Framework:** structlog (já configurado em `main.py`)
- **Formato:** JSON
- **Campos:** request_id, timestamp, level, cnpj (mascarado), duration_ms

### ✅ 3. Middleware de Métricas
- **Arquivo:** `app/observability/metrics_middleware.py`
- **Rastreia:**
  - Total de requisições
  - Requisições por endpoint
  - Tempo de resposta (duration_ms)
  - Taxa de erro
  - IPs anonimizados (LGPD compliant)

### ✅ 4. Health Checks
- **Arquivo:** `app/api/routes/health.py`
- **3 Níveis:**
  - Básico: OK/NOT OK
  - Detalhado: Com status de dependências
  - Métricas: CPU, memória, disco

---

## 🎯 Como Usar

### Adicionar Log em Código

```python
import structlog

logger = structlog.get_logger()

# Info
logger.info("cnpj_validated", cnpj="12345678****", valid=True)

# Warning
logger.warning("rate_limit_approaching", current=95, limit=100)

# Error
logger.error(
    "api_call_failed",
    api="API_CNPJ",
    error_type="TimeoutError",
    exc_info=True
)
```

### Capturar Erro no Sentry

```python
from app.observability import capture_exception_with_context

try:
    result = process_cnpj(cnpj)
except Exception as e:
    capture_exception_with_context(
        e,
        cnpj=cnpj[:8] + "****",
        analysis_id=analysis_id
    )
    raise
```

### Adicionar Breadcrumb

```python
from app.observability import add_breadcrumb

add_breadcrumb(
    message="CNPJ validado com sucesso",
    category="validation",
    level="info",
    cnpj=cnpj_masked
)
```

---

## 🐛 Debugging em Produção

### Encontrar Erro por Request ID

1. **Pegar Request ID** do header da resposta:
   ```
   X-Request-ID: abc-123-def-456
   ```

2. **Buscar nos logs:**
   ```bash
   grep "abc-123-def-456" logs/app.log
   ```

3. **Ver no Sentry:**
   ```
   Buscar: request_id:abc-123-def-456
   ```

### Investigar CNPJ Específico

```bash
# Todos os eventos
grep "12345678" logs/app.log | jq '.'

# Apenas erros
grep "12345678" logs/app.log | jq 'select(.level=="error")'
```

---

## 📈 Métricas Disponíveis

```bash
curl http://localhost:8000/api/metrics
```

**Resposta:**
```json
{
  "requests_total": 1543,
  "requests_by_endpoint": {
    "POST /api/analyze": 823,
    "GET /api/analyses/{id}": 456
  },
  "requests_by_status": {
    "200": 1234,
    "400": 123,
    "500": 3
  },
  "error_rate": 0.19,
  "system": {
    "cpu_percent": 34.5,
    "memory_percent": 62.3
  }
}
```

---

## 🏥 Health Check

```bash
# Básico
curl http://localhost:8000/api/health

# Detalhado
curl http://localhost:8000/api/health/detailed
```

**Resposta (Detalhado):**
```json
{
  "status": "healthy",
  "uptime_human": "1d 5h 30m",
  "dependencies": {
    "api_cnpj": {"status": "healthy"},
    "sentry": {"status": "healthy"}
  },
  "system": {
    "cpu": {"percent": 34.5},
    "memory": {"percent": 62.3}
  }
}
```

---

## ⚙️ Configuração Necessária

### 1. Instalar Dependência

```bash
pip install psutil==5.9.8  # Já adicionado em requirements.txt
```

### 2. Configurar Sentry

```bash
# .env
SENTRY_DSN=https://your-key@sentry.io/project-id
ENVIRONMENT=production
```

### 3. Testar

```bash
# Rodar backend
uvicorn app.main:app --reload

# Testar health check
curl http://localhost:8000/api/health/detailed

# Testar métricas
curl http://localhost:8000/api/metrics
```

---

## 📋 Arquivos Criados

```
app/
├── observability/
│   ├── __init__.py                 # Exports
│   ├── sentry_config.py            # Sentry integration
│   └── metrics_middleware.py       # Request tracking
├── api/routes/
│   └── health.py                   # Health check endpoints
└── main.py                         # Updated with middleware

docs/
├── OBSERVABILIDADE.md              # Documentação completa
└── OBSERVABILIDADE_QUICK_REFERENCE.md  # Este arquivo
```

---

## 🎯 Quick Wins

### Ver Requisições Mais Lentas

```bash
grep "request_completed" logs/app.log | jq 'select(.duration_ms > 3000)'
```

### Ver Taxa de Erro por Hora

```bash
grep "request_completed" logs/app.log | \
  jq -r '[.timestamp, .status_code] | @csv' | \
  awk -F, '{hour=substr($1,12,2); status=$2; count[hour,status]++} END {for (key in count) print key, count[key]}'
```

### Top 10 Endpoints Mais Usados

```bash
grep "request_completed" logs/app.log | \
  jq -r '.path' | \
  sort | uniq -c | sort -rn | head -10
```

---

## 🚨 Alertas Recomendados

### Sentry

1. **Taxa de Erro Alta:**
   - Condição: error_rate > 1% em 5min
   - Ação: Email + Slack

2. **Requisições Lentas:**
   - Condição: p95(duration) > 3000ms
   - Ação: Email

3. **Dependência Fora:**
   - Condição: health check degraded
   - Ação: PagerDuty

---

## 📚 Documentação Completa

Ver: [OBSERVABILIDADE.md](./OBSERVABILIDADE.md)

---

**Última Atualização:** 2025-10-18 | **Versão:** 2.0
