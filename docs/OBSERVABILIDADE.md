# 🔍 Guia Completo de Observabilidade

**Versão:** 2.0 | **Data:** 2025-10-18

---

## 📋 Sumário

1. [Visão Geral](#visão-geral)
2. [Logs Estruturados](#logs-estruturados)
3. [Monitoramento de Erros (Sentry)](#monitoramento-de-erros-sentry)
4. [Métricas de Performance](#métricas-de-performance)
5. [Health Checks](#health-checks)
6. [Alertas e Notificações](#alertas-e-notificações)
7. [Debugging em Produção](#debugging-em-produção)
8. [Dashboard e Visualização](#dashboard-e-visualização)

---

## 🎯 Visão Geral

O sistema agora possui **observabilidade completa** com:

- ✅ **Logs Estruturados** (structlog + JSON)
- ✅ **Error Tracking** (Sentry)
- ✅ **Métricas de Performance** (Request tracking, latência)
- ✅ **Health Checks** (3 níveis: básico, detalhado, métricas)
- ✅ **Monitoramento de Sistema** (CPU, memória, disco)
- ✅ **Anonimização de Dados** (LGPD/GDPR compliance)

---

## 📝 Logs Estruturados

### Configuração

Todos os logs são gerados em formato JSON estruturado usando `structlog`:

```python
import structlog

logger = structlog.get_logger()

# Log simples
logger.info("request_started", user_id="123", endpoint="/api/analyze")

# Log com contexto
logger.error(
    "cnpj_validation_failed",
    cnpj="12345678****",  # Mascarado
    error_type="InvalidCNPJError",
    exc_info=True  # Inclui stack trace
)
```

### Formato de Log

```json
{
  "event": "request_completed",
  "timestamp": "2025-10-18T10:30:45.123Z",
  "level": "info",
  "request_id": "abc-123-def-456",
  "method": "POST",
  "path": "/api/analyze",
  "status_code": 200,
  "duration_ms": 2345.67,
  "client_ip": "192.168.1.0",
  "user_agent": "Mozilla/5.0...",
  "error": false
}
```

### Níveis de Log

| Nível | Uso | Exemplo |
|-------|-----|---------|
| **debug** | Informação detalhada para debugging | Valores de variáveis, estados internos |
| **info** | Eventos normais da aplicação | Request iniciado, análise concluída |
| **warning** | Situações anormais mas não críticas | CNPJ inválido, rate limit, timeout |
| **error** | Erros que precisam atenção | API externa falhou, erro ao processar |
| **critical** | Erros críticos que param o sistema | Database down, configuração faltando |

### Campos Padrão em Todos os Logs

```python
{
    "event": "nome_do_evento",          # Identificador único
    "timestamp": "ISO 8601",            # Data/hora
    "level": "info|warning|error",      # Nível de severidade
    "logger": "app.api.routes.analyze", # Módulo que gerou

    # Contexto da requisição (quando aplicável)
    "request_id": "uuid",               # ID único da requisição
    "method": "POST",                   # HTTP method
    "path": "/api/analyze",             # Endpoint
    "client_ip": "192.168.1.0",         # IP anonimizado

    # Contexto do negócio
    "cnpj": "12345678****",             # CNPJ mascarado
    "analysis_id": "uuid",              # ID da análise
    "user_id": "uuid",                  # ID do usuário (quando autenticado)
}
```

---

## 🚨 Monitoramento de Erros (Sentry)

### Configuração

```bash
# .env
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id
ENVIRONMENT=production
```

### Inicialização Automática

O Sentry é inicializado automaticamente no `main.py`:

```python
from app.observability import init_sentry

init_sentry()  # Lê settings.SENTRY_DSN
```

### Capturar Exceções com Contexto

```python
from app.observability import capture_exception_with_context

try:
    # Código que pode falhar
    result = process_cnpj(cnpj)
except Exception as e:
    capture_exception_with_context(
        e,
        cnpj=cnpj,
        analysis_id=analysis_id,
        user_id=user_id,
        additional_context="Análise falhou na etapa X"
    )
    raise
```

### Capturar Mensagens

```python
from app.observability import capture_message

capture_message(
    "Rate limit quase atingido",
    level="warning",
    current_requests=95,
    limit=100
)
```

### Adicionar Breadcrumbs

```python
from app.observability import add_breadcrumb

# Rastrear ações do usuário
add_breadcrumb(
    message="CNPJ validado",
    category="validation",
    level="info",
    cnpj=cnpj_masked
)

add_breadcrumb(
    message="Iniciando análise de risco",
    category="analysis",
    level="info"
)
```

### Contexto de Usuário

```python
from app.observability import set_user_context

# Após autenticação
set_user_context(
    user_id=user.id,
    email=user.email,
    company=user.company_name
)
```

### O Que é Enviado para o Sentry?

**Automaticamente:**
- ✅ Todas as exceções não tratadas
- ✅ Stack traces completos
- ✅ Request/Response data
- ✅ Breadcrumbs (últimas 100 ações)
- ✅ Environment (dev/staging/prod)
- ✅ Release version

**Filtrado:**
- ❌ Erros 400 (validation) - muito barulho
- ❌ Dados sensíveis (passwords, tokens)
- ✅ CNPJs são mascarados (12345678****)

---

## 📊 Métricas de Performance

### Middleware de Métricas

Todas as requisições são rastreadas automaticamente pelo `MetricsMiddleware`:

```python
# Adicionado automaticamente em main.py
app.add_middleware(MetricsMiddleware)
```

### Métricas Coletadas

| Métrica | Descrição | Uso |
|---------|-----------|-----|
| **requests_total** | Total de requisições | Tráfego geral |
| **requests_by_endpoint** | Requisições por endpoint | Endpoints mais usados |
| **requests_by_status** | Requisições por status code | Taxa de sucesso/erro |
| **duration_ms** | Tempo de resposta | Performance |
| **error_rate** | % de erros 5xx | Saúde da aplicação |
| **client_error_rate** | % de erros 4xx | Problemas de validação |

### Endpoint de Métricas

```bash
GET /api/metrics
```

**Resposta:**
```json
{
  "requests_total": 1543,
  "requests_by_endpoint": {
    "POST /api/analyze": 823,
    "GET /api/analyses/{id}": 456,
    "GET /health": 264
  },
  "requests_by_status": {
    "200": 1234,
    "400": 123,
    "404": 45,
    "429": 12,
    "500": 3
  },
  "error_rate": 0.19,
  "client_error_rate": 7.99,
  "system": {
    "cpu_percent": 34.5,
    "memory_percent": 62.3,
    "disk_percent": 45.8
  },
  "uptime_seconds": 86400
}
```

### Alertas de Performance

**Requisições Lentas (>5s):**
```json
{
  "event": "slow_request_detected",
  "level": "warning",
  "request_id": "abc-123",
  "method": "POST",
  "path": "/api/analyze",
  "duration_ms": 7234.56,
  "threshold_ms": 5000
}
```

### Headers Customizados em Toda Resposta

```
X-Request-ID: abc-123-def-456
X-Response-Time: 234.56ms
```

---

## 🏥 Health Checks

### 1. Health Check Básico

**Endpoint:** `GET /api/health`

**Uso:** Load balancers, uptime monitoring

**Resposta:**
```json
{
  "status": "ok",
  "timestamp": "2025-10-18T10:30:00Z"
}
```

### 2. Health Check Detalhado

**Endpoint:** `GET /api/health/detailed`

**Uso:** Monitoramento completo, dashboards

**Resposta:**
```json
{
  "status": "healthy",
  "timestamp": "2025-10-18T10:30:00Z",
  "uptime_seconds": 86400.52,
  "uptime_human": "1d 0h 0m 0s",
  "environment": "production",
  "version": "2.0.0",
  "dependencies": {
    "api_cnpj": {
      "status": "healthy",
      "url": "https://open.cnpja.com",
      "response_time_ms": 234.56
    },
    "sentry": {
      "status": "healthy",
      "configured": true
    },
    "llm": {
      "status": "healthy",
      "configured": {
        "anthropic": true,
        "openai": true
      }
    }
  },
  "system": {
    "cpu": {
      "percent": 34.5,
      "count": 8
    },
    "memory": {
      "total_mb": 16384.0,
      "available_mb": 6144.0,
      "percent": 62.5
    },
    "disk": {
      "total_gb": 500.0,
      "free_gb": 250.0,
      "percent": 50.0
    }
  }
}
```

### Status Possíveis

| Status | Significado |
|--------|-------------|
| **healthy** | Tudo OK |
| **degraded** | Algumas dependências com problema |
| **unhealthy** | Serviço não operacional |

---

## 🚨 Alertas e Notificações

### Configurar Alertas no Sentry

1. **Acessar Sentry:** https://sentry.io/your-org/cnpj-analyzer/
2. **Settings → Alerts**
3. **Criar Alert:**

**Exemplo 1: Taxa de Erro Alta**
```
Condição: error_rate > 1% em 5 minutos
Ação: Email + Slack #alerts
```

**Exemplo 2: Requisições Lentas**
```
Condição: p95(duration) > 3000ms em 10 minutos
Ação: Email para eng-team@
```

**Exemplo 3: Dependência Fora**
```
Condição: health check degraded
Ação: PagerDuty
```

### Integração com Slack

```yaml
# Sentry Slack Integration
webhook: https://hooks.slack.com/services/YOUR/WEBHOOK/HERE
channel: #production-alerts
mentions: @oncall
```

**Mensagem Exemplo:**
```
🚨 [CNPJ Analyzer - Production]
Error Rate: 2.5% (threshold: 1%)
Last 5min: 15 errors out of 600 requests
View in Sentry: [Link]
```

---

## 🐛 Debugging em Produção

### 1. Encontrar Erro por Request ID

**Cenário:** Usuário reportou erro

**Passo 1:** Pegar Request ID da resposta
```bash
curl -i https://api.example.com/api/analyze
# Headers:
# X-Request-ID: abc-123-def-456
```

**Passo 2:** Buscar nos logs
```bash
# Se logs em arquivo
grep "abc-123-def-456" logs/app.log

# Se logs no CloudWatch/ELK
query: request_id:"abc-123-def-456"
```

**Passo 3:** Ver no Sentry
```
Buscar por: request_id:abc-123-def-456
```

### 2. Investigar CNPJ Específico

```bash
# Buscar todos os eventos relacionados a um CNPJ
grep "12345678" logs/app.log | jq '.'

# Filtrar apenas erros
grep "12345678" logs/app.log | jq 'select(.level=="error")'
```

### 3. Analisar Performance de Endpoint

```bash
# Todos os requests para /api/analyze
grep "/api/analyze" logs/app.log | jq '.duration_ms' | awk '{sum+=$1; count++} END {print "Avg:", sum/count, "ms"}'

# Percentil 95
grep "/api/analyze" logs/app.log | jq '.duration_ms' | sort -n | awk '{arr[NR]=$1} END {print "P95:", arr[int(NR*0.95)]}'
```

### 4. Rastrear Fluxo Completo de Uma Análise

```bash
# 1. Request inicial
{"event": "request_started", "analysis_id": "xyz-789", ...}

# 2. Validação
{"event": "cnpj_validated", "analysis_id": "xyz-789", ...}

# 3. Coleta de dados
{"event": "data_collection_started", "analysis_id": "xyz-789", ...}
{"event": "api_cnpj_request", "analysis_id": "xyz-789", ...}
{"event": "api_cnpj_success", "analysis_id": "xyz-789", ...}

# 4. Análise
{"event": "risk_analysis_started", "analysis_id": "xyz-789", ...}

# 5. Conclusão
{"event": "request_completed", "analysis_id": "xyz-789", "duration_ms": 2345.67}
```

---

## 📈 Dashboard e Visualização

### Opção 1: Grafana + Loki

**1. Configurar Loki para ingerir logs:**
```yaml
# promtail-config.yaml
clients:
  - url: http://loki:3100/loki/api/v1/push

scrape_configs:
  - job_name: cnpj-analyzer
    static_configs:
      - targets:
          - localhost
        labels:
          job: cnpj-analyzer
          __path__: /var/log/app.log
```

**2. Queries Úteis no Grafana:**

**Taxa de Erro:**
```logql
sum(rate({job="cnpj-analyzer"} |= "error" [5m])) /
sum(rate({job="cnpj-analyzer"} |= "request_completed" [5m])) * 100
```

**Latência P95:**
```logql
quantile_over_time(0.95,
  {job="cnpj-analyzer"} |= "request_completed"
  | json | unwrap duration_ms [5m]
)
```

**Top Endpoints:**
```logql
topk(10,
  sum by (path) (
    rate({job="cnpj-analyzer"} |= "request_completed" | json [5m])
  )
)
```

### Opção 2: Sentry Performance Monitoring

**Dashboards Automáticos:**
- Throughput (requests/second)
- Response time (p50, p75, p95, p99)
- Error rate
- Apdex score
- User misery

**Custom Transactions:**
```python
import sentry_sdk

with sentry_sdk.start_transaction(op="analysis", name="CNPJ Analysis"):
    with sentry_sdk.start_span(op="http", description="Fetch CNPJ data"):
        data = await fetch_cnpj_data(cnpj)

    with sentry_sdk.start_span(op="process", description="Risk analysis"):
        result = analyze_risk(data)
```

### Opção 3: Kibana (ELK Stack)

**1. Enviar logs para Elasticsearch:**
```python
# Configure structlog to send to ES
import logging_elasticsearch

handler = logging_elasticsearch.ElasticsearchHandler(
    es_host="localhost:9200",
    index_name="cnpj-analyzer"
)
```

**2. Visualizações no Kibana:**
- Line chart: Requests over time
- Pie chart: Requests by status code
- Data table: Top errors
- Heatmap: Performance by hour
- Gauge: Current error rate

---

## 🔒 Privacidade e Segurança

### Anonimização de IPs (LGPD/GDPR)

```python
# 192.168.1.100 → 192.168.1.0
client_ip = anonymize_ip(request.client.host)
```

### Mascaramento de CNPJs

```python
# 12345678000195 → 12345678****
cnpj_masked = cnpj[:8] + "****"
```

### Dados NÃO Logados

- ❌ Senhas
- ❌ Tokens JWT completos
- ❌ API keys
- ❌ Dados pessoais completos (CPF, RG)
- ❌ Informações financeiras sensíveis

---

## 📚 Exemplos Práticos

### Exemplo 1: Adicionar Log em Nova Feature

```python
import structlog

logger = structlog.get_logger()

async def new_feature(cnpj: str):
    logger.info("new_feature_started", cnpj=cnpj[:8] + "****")

    try:
        result = await process(cnpj)
        logger.info("new_feature_success", cnpj=cnpj[:8] + "****", result_id=result.id)
        return result

    except Exception as e:
        logger.error(
            "new_feature_failed",
            cnpj=cnpj[:8] + "****",
            error_type=type(e).__name__,
            error_message=str(e),
            exc_info=True
        )
        raise
```

### Exemplo 2: Monitorar Chamada API Externa

```python
import time
from app.observability import add_breadcrumb, capture_exception_with_context

async def call_external_api(endpoint: str):
    add_breadcrumb(
        message=f"Calling {endpoint}",
        category="api",
        level="info"
    )

    start = time.time()

    try:
        response = await httpx.get(endpoint)
        duration = (time.time() - start) * 1000

        logger.info(
            "external_api_call",
            endpoint=endpoint,
            status_code=response.status_code,
            duration_ms=round(duration, 2)
        )

        return response

    except Exception as e:
        capture_exception_with_context(
            e,
            endpoint=endpoint,
            duration_ms=round((time.time() - start) * 1000, 2)
        )
        raise
```

---

## 📋 Checklist de Observabilidade

### Para Novos Endpoints

- [ ] Adicionar logs estruturados nos pontos principais
- [ ] Capturar exceções com contexto
- [ ] Adicionar breadcrumbs para ações importantes
- [ ] Testar cenários de erro
- [ ] Verificar se dados sensíveis estão mascarados

### Para Deploy em Produção

- [ ] Configurar SENTRY_DSN
- [ ] Configurar alertas no Sentry
- [ ] Testar health check detalhado
- [ ] Configurar dashboard no Grafana/Kibana
- [ ] Documentar novos eventos de log
- [ ] Testar rastreamento de erros end-to-end

---

## 🎯 Próximos Passos

1. **Metrics Export** - Prometheus/StatsD para alertas
2. **Distributed Tracing** - OpenTelemetry para microservices
3. **Log Aggregation** - Centralizar logs de múltiplas instâncias
4. **Anomaly Detection** - ML para detectar padrões anormais
5. **User Session Replay** - Replay de sessões com erros

---

**Pronto para produção com observabilidade completa! 🚀**

**Última Atualização:** 2025-10-18 | **Versão:** 2.0
