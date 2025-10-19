# Especificação da API - CNPJ Analyzer IES

**Versão:** 2.0.0
**Base URL:** `http://localhost:8000` (desenvolvimento) | `https://api.cnpj-analyzer.com` (produção)
**Última Atualização:** 2025-10-19

---

## Índice

1. [Visão Geral](#visão-geral)
2. [Autenticação](#autenticação)
3. [Limitação de Taxa](#limitação-de-taxa)
4. [Tratamento de Erros](#tratamento-de-erros)
5. [Endpoints](#endpoints)
   - [Endpoints de Análise](#endpoints-de-análise)
   - [Endpoints de Relatório](#endpoints-de-relatório)
   - [Endpoints de Autenticação](#endpoints-de-autenticação)
   - [Health Check](#health-check)
6. [Modelos de Dados](#modelos-de-dados)

---

## Visão Geral

A API do CNPJ Analyzer fornece análise automatizada de registros de empresas brasileiras (CNPJs) para instituições de ensino. A API segue princípios REST e retorna respostas JSON.

**Funcionalidades Principais:**
- Análise assíncrona com polling
- Rastreamento de progresso em tempo real
- Geração de relatórios PDF
- Autenticação baseada em JWT
- Limitação de taxa por usuário

---

## Autenticação

Todos os endpoints (exceto `/health`, `/api/auth/login`, `/api/auth/refresh`) requerem autenticação JWT.

**Cabeçalho de Autorização:**
```http
Authorization: Bearer <access_token>
```

**Tempo de Vida dos Tokens:**
- Access Token: 60 minutos
- Refresh Token: 7 dias

**Exemplo:**
```bash
curl -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
     http://localhost:8000/api/analyses/history
```

---

## Limitação de Taxa

**Limites Globais:**
- `/api/analyze`: 10 requisições/minuto por usuário
- Outros endpoints: 60 requisições/minuto por usuário

**Cabeçalhos de Limitação:**
```http
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 7
X-RateLimit-Reset: 1634567890
Retry-After: 45
```

**Resposta 429 (Limite de Taxa Excedido):**
```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Limite de requisições excedido. Tente novamente em 45 segundos.",
    "details": {
      "limit": 10,
      "reset_at": "2025-10-19T14:32:15Z"
    }
  }
}
```

---

## Tratamento de Erros

Todos os erros seguem um formato JSON padronizado:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Mensagem de erro legível",
    "details": {}
  }
}
```

**Códigos de Erro Comuns:**

| Status HTTP | Código de Erro | Descrição |
|-------------|----------------|-----------|
| 400 | `INVALID_CNPJ` | Formato de CNPJ inválido (deve ter 14 dígitos) |
| 400 | `VALIDATION_ERROR` | Falha na validação da requisição |
| 401 | `UNAUTHORIZED` | Token de autenticação ausente ou inválido |
| 403 | `FORBIDDEN` | Permissões insuficientes |
| 404 | `NOT_FOUND` | Recurso não encontrado |
| 409 | `ANALYSIS_IN_PROGRESS` | Análise já em andamento para este CNPJ |
| 422 | `UNPROCESSABLE_ENTITY` | Payload de requisição inválido |
| 429 | `RATE_LIMIT_EXCEEDED` | Limite de taxa excedido |
| 500 | `INTERNAL_SERVER_ERROR` | Erro inesperado do servidor |
| 502 | `EXTERNAL_API_ERROR` | API externa (CNPJ/e-MEC) indisponível |
| 503 | `SERVICE_UNAVAILABLE` | Serviço temporariamente indisponível |
| 504 | `GATEWAY_TIMEOUT` | Timeout na resposta da API externa |

**Exemplo de Resposta de Erro:**
```json
{
  "error": {
    "code": "INVALID_CNPJ",
    "message": "CNPJ deve conter exatamente 14 dígitos",
    "details": {
      "field": "cnpj",
      "provided_value": "123456",
      "expected_format": "14 dígitos (ex: 12345678000195)"
    }
  }
}
```

---

## Endpoints

### Endpoints de Análise

#### 1. Iniciar Análise de CNPJ

**POST** `/api/analyze`

Inicia uma nova análise assíncrona de CNPJ. Retorna imediatamente com um `analysis_id` para polling.

**Requisição:**
```json
{
  "cnpj": "12345678000195"
}
```

**Validação da Requisição:**
- `cnpj` (string, obrigatório): Deve ter exatamente 14 dígitos
- Remove caracteres não numéricos automaticamente (ex: "12.345.678/0001-95" → "12345678000195")

**Resposta (202 Accepted):**
```json
{
  "analysis_id": "550e8400-e29b-41d4-a716-446655440000",
  "cnpj": "12345678000195",
  "status": "PENDING",
  "created_at": "2025-10-19T14:23:15Z",
  "estimated_completion_seconds": 25,
  "status_url": "/api/analyze/550e8400-e29b-41d4-a716-446655440000/status"
}
```

**Respostas de Erro:**
- `400 INVALID_CNPJ` - Formato de CNPJ inválido
- `409 ANALYSIS_IN_PROGRESS` - Análise já em andamento para este CNPJ (deduplicação em 5 minutos)
- `429 RATE_LIMIT_EXCEEDED` - Excedido limite de 10 req/min
- `502 EXTERNAL_API_ERROR` - API CNPJ indisponível

**Limite de Taxa:** 10 requisições/minuto

**Exemplo:**
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "12345678000195"}'
```

---

#### 2. Consultar Status da Análise

**GET** `/api/analyze/{analysis_id}/status`

Consulta o status atual de uma análise em andamento. Suporta long-polling.

**Parâmetros de Path:**
- `analysis_id` (UUID, obrigatório): Identificador da análise retornado por POST /api/analyze

**Parâmetros de Query:**
- `timeout` (integer, opcional): Timeout de long-polling em segundos (padrão: 0, máx: 30)

**Resposta (200 OK):**
```json
{
  "analysis_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "IN_PROGRESS",
  "progress_percentage": 65,
  "current_step": "RISK_ANALYSIS",
  "steps_completed": ["DATA_COLLECTION"],
  "steps_remaining": ["RISK_ANALYSIS", "DECISION_ENGINE", "REPORT_GENERATION"],
  "estimated_seconds_remaining": 10,
  "created_at": "2025-10-19T14:23:15Z",
  "updated_at": "2025-10-19T14:23:28Z"
}
```

**Valores de Status:**
- `PENDING` - Análise enfileirada, não iniciada
- `IN_PROGRESS` - Análise em execução
- `COMPLETED` - Análise finalizada com sucesso
- `FAILED` - Análise falhou com erros
- `CANCELLED` - Análise cancelada pelo usuário

**Resposta Quando Completa (200 OK):**
```json
{
  "analysis_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "COMPLETED",
  "progress_percentage": 100,
  "current_step": "COMPLETED",
  "completed_at": "2025-10-19T14:23:42Z",
  "result_url": "/api/analyses/550e8400-e29b-41d4-a716-446655440000"
}
```

**Respostas de Erro:**
- `404 NOT_FOUND` - ID de análise não existe
- `401 UNAUTHORIZED` - Token ausente/inválido

**Exemplo (Polling Básico):**
```bash
curl http://localhost:8000/api/analyze/550e8400-e29b-41d4-a716-446655440000/status \
  -H "Authorization: Bearer <token>"
```

**Exemplo (Long-Polling):**
```bash
curl "http://localhost:8000/api/analyze/550e8400-e29b-41d4-a716-446655440000/status?timeout=30" \
  -H "Authorization: Bearer <token>"
```

---

#### 3. Obter Resultados da Análise

**GET** `/api/analyses/{analysis_id}`

Recupera os resultados completos da análise incluindo métricas, classificação e justificativa.

**Parâmetros de Path:**
- `analysis_id` (UUID, obrigatório): Identificador da análise

**Resposta (200 OK):**
```json
{
  "analysis_id": "550e8400-e29b-41d4-a716-446655440000",
  "cnpj": "12345678000195",
  "status": "COMPLETED",
  "created_at": "2025-10-19T14:23:15Z",
  "completed_at": "2025-10-19T14:23:42Z",
  "duration_seconds": 27,
  "company_data": {
    "razao_social": "UNIVERSIDADE EXEMPLO S.A.",
    "situacao_cadastral": "ATIVA",
    "cnae_fiscal_principal": "8532-5/00",
    "capital_social": "850000.00",
    "municipio": "São Paulo",
    "uf": "SP",
    "email": "contato@uniexemplo.edu.br",
    "telefone": "(11) 3456-7890"
  },
  "emec_data": {
    "credenciamento": "CREDENCIADA",
    "situacao": "EM_ATIVIDADE",
    "cursos_ativos": 12,
    "numero_protocolo": "e-MEC 202501234"
  },
  "risk_metrics": {
    "metric_1_cadastral_status": {
      "score": 25,
      "weight": 25,
      "weighted_score": 25,
      "justification": "CNPJ com situação cadastral ATIVA"
    },
    "metric_2_registration_time": {
      "score": 15,
      "weight": 15,
      "weighted_score": 15,
      "justification": "Empresa registrada há 9.8 anos"
    },
    "metric_3_share_capital": {
      "score": 8,
      "weight": 10,
      "weighted_score": 8,
      "justification": "Capital social de R$ 850.000,00"
    },
    "metric_4_legal_nature": {
      "score": 10,
      "weight": 10,
      "weighted_score": 10,
      "justification": "Natureza jurídica adequada para IES"
    },
    "metric_5_cnae_match": {
      "score": 20,
      "weight": 20,
      "weighted_score": 20,
      "justification": "CNAE principal 8532-5/00 compatível com educação superior"
    },
    "metric_6_emec_credentials": {
      "score": 15,
      "weight": 15,
      "weighted_score": 15,
      "justification": "IES credenciada no e-MEC com 12 cursos ativos"
    },
    "metric_7_contact_quality": {
      "score": 3,
      "weight": 3,
      "weighted_score": 3,
      "justification": "Email e telefone presentes"
    },
    "metric_8_special_situation": {
      "score": 2,
      "weight": 2,
      "weighted_score": 2,
      "justification": "Sem situações especiais cadastradas"
    },
    "total_score": 98,
    "score_range": {
      "min": -70,
      "max": 100
    }
  },
  "classification": {
    "level": "APROVADO",
    "score": 98,
    "threshold": {
      "min": 85,
      "max": 100
    },
    "description": "CNPJ aprovado sem ressalvas para parceria com a Principia"
  },
  "decision": {
    "approved": true,
    "confidence": "ALTA",
    "justification": "A UNIVERSIDADE EXEMPLO S.A. apresenta excelente perfil para parceria com a Principia. A instituição está regularmente credenciada no e-MEC, possui situação cadastral ativa há quase 10 anos, capital social adequado e CNAE compatível com educação superior. Não foram identificados riscos ou situações especiais que impeçam a parceria.",
    "recommendations": [
      "Proceder com análise jurídica detalhada dos contratos",
      "Validar documentação institucional junto ao MEC"
    ],
    "llm_model_used": "claude-haiku-20240307"
  },
  "report": {
    "report_id": "rep_550e8400-e29b-41d4-a716-446655440000",
    "pdf_url": "/api/reports/rep_550e8400-e29b-41d4-a716-446655440000",
    "generated_at": "2025-10-19T14:23:42Z",
    "expires_at": "2025-10-20T14:23:42Z"
  }
}
```

**Respostas de Erro:**
- `404 NOT_FOUND` - ID de análise não existe
- `409 ANALYSIS_IN_PROGRESS` - Análise ainda em execução (use o endpoint /status)
- `401 UNAUTHORIZED` - Token ausente/inválido

**Exemplo:**
```bash
curl http://localhost:8000/api/analyses/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer <token>"
```

---

#### 4. Listar Análises Recentes

**GET** `/api/analyses/history`

Retorna as últimas 50 análises do usuário autenticado.

**Parâmetros de Query:**
- `limit` (integer, opcional): Número de resultados (padrão: 50, máx: 100)
- `offset` (integer, opcional): Offset de paginação (padrão: 0)
- `status` (string, opcional): Filtrar por status (`COMPLETED`, `FAILED`, `IN_PROGRESS`)

**Resposta (200 OK):**
```json
{
  "total": 127,
  "limit": 50,
  "offset": 0,
  "results": [
    {
      "analysis_id": "550e8400-e29b-41d4-a716-446655440000",
      "cnpj": "12345678000195",
      "razao_social": "UNIVERSIDADE EXEMPLO S.A.",
      "status": "COMPLETED",
      "classification": "APROVADO",
      "score": 98,
      "created_at": "2025-10-19T14:23:15Z",
      "completed_at": "2025-10-19T14:23:42Z",
      "duration_seconds": 27,
      "report_url": "/api/reports/rep_550e8400-e29b-41d4-a716-446655440000"
    },
    {
      "analysis_id": "660e8400-e29b-41d4-a716-446655440001",
      "cnpj": "98765432000111",
      "razao_social": "FACULDADE TESTE LTDA",
      "status": "COMPLETED",
      "classification": "REPROVADO",
      "score": 22,
      "created_at": "2025-10-19T13:45:10Z",
      "completed_at": "2025-10-19T13:45:33Z",
      "duration_seconds": 23,
      "report_url": "/api/reports/rep_660e8400-e29b-41d4-a716-446655440001"
    }
  ]
}
```

**Respostas de Erro:**
- `401 UNAUTHORIZED` - Token ausente/inválido

**Exemplo:**
```bash
curl "http://localhost:8000/api/analyses/history?limit=20&status=COMPLETED" \
  -H "Authorization: Bearer <token>"
```

---

### Endpoints de Relatório

#### 5. Baixar Relatório PDF

**GET** `/api/reports/{report_id}`

Baixa o relatório PDF de uma análise completa.

**Parâmetros de Path:**
- `report_id` (string, obrigatório): Identificador do relatório (formato: `rep_<uuid>`)

**Resposta (200 OK):**
- **Content-Type:** `application/pdf`
- **Headers:**
  - `Content-Disposition: attachment; filename="CNPJ_12345678000195_Report.pdf"`
  - `X-Report-Expires-At: 2025-10-20T14:23:42Z`

**Respostas de Erro:**
- `404 NOT_FOUND` - ID de relatório não existe ou expirou (retenção de 24h)
- `401 UNAUTHORIZED` - Token ausente/inválido
- `403 FORBIDDEN` - Relatório pertence a outro usuário

**Exemplo:**
```bash
curl http://localhost:8000/api/reports/rep_550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer <token>" \
  -o report.pdf
```

**Nota:** Relatórios PDF são armazenados no S3 por 24 horas após a geração, sendo automaticamente deletados.

---

### Endpoints de Autenticação

#### 6. Login de Usuário

**POST** `/api/auth/login`

Autentica um usuário e retorna tokens JWT de acesso e renovação.

**Requisição:**
```json
{
  "email": "user@principia.com.br",
  "password": "secure_password_123"
}
```

**Resposta (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "user": {
    "user_id": "usr_123456",
    "email": "user@principia.com.br",
    "name": "João Silva",
    "role": "analyst"
  }
}
```

**Respostas de Erro:**
- `401 UNAUTHORIZED` - Email ou senha inválidos
- `422 VALIDATION_ERROR` - Payload de requisição inválido

**Exemplo:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@principia.com.br", "password": "secure_password_123"}'
```

---

#### 7. Renovar Token de Acesso

**POST** `/api/auth/refresh`

Renova um token de acesso expirado usando um refresh token válido.

**Requisição:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Resposta (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 3600
}
```

**Respostas de Erro:**
- `401 UNAUTHORIZED` - Refresh token inválido ou expirado

**Exemplo:**
```bash
curl -X POST http://localhost:8000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}'
```

---

### Health Check

#### 8. Health Check

**GET** `/health`

Retorna o status de saúde da API. Não requer autenticação.

**Resposta (200 OK):**
```json
{
  "status": "ok",
  "version": "2.0.0",
  "environment": "development",
  "timestamp": "2025-10-19T14:23:15Z",
  "dependencies": {
    "database": "connected",
    "api_cnpj": "available",
    "emec": "available",
    "claude_api": "available",
    "s3": "available"
  }
}
```

**Resposta (503 Service Unavailable):**
```json
{
  "status": "degraded",
  "version": "2.0.0",
  "environment": "production",
  "timestamp": "2025-10-19T14:23:15Z",
  "dependencies": {
    "database": "connected",
    "api_cnpj": "unavailable",
    "emec": "unavailable",
    "claude_api": "available",
    "s3": "available"
  }
}
```

**Exemplo:**
```bash
curl http://localhost:8000/health
```

---

## Modelos de Dados

### Requisição de Análise
```typescript
{
  cnpj: string; // 14 dígitos, obrigatório
}
```

### Resposta de Análise
```typescript
{
  analysis_id: string; // UUID
  cnpj: string;
  status: "PENDING" | "IN_PROGRESS" | "COMPLETED" | "FAILED" | "CANCELLED";
  created_at: string; // ISO 8601
  estimated_completion_seconds?: number;
  status_url: string;
}
```

### Status da Análise
```typescript
{
  analysis_id: string;
  status: "PENDING" | "IN_PROGRESS" | "COMPLETED" | "FAILED";
  progress_percentage: number; // 0-100
  current_step: string;
  steps_completed: string[];
  steps_remaining: string[];
  estimated_seconds_remaining?: number;
  created_at: string;
  updated_at: string;
  completed_at?: string;
  result_url?: string; // Apenas quando status = COMPLETED
}
```

### Resultado da Análise
```typescript
{
  analysis_id: string;
  cnpj: string;
  status: "COMPLETED";
  created_at: string;
  completed_at: string;
  duration_seconds: number;
  company_data: CompanyData;
  emec_data: EmecData;
  risk_metrics: RiskMetrics;
  classification: Classification;
  decision: Decision;
  report: Report;
}
```

### Métricas de Risco
```typescript
{
  metric_1_cadastral_status: MetricDetail;
  metric_2_registration_time: MetricDetail;
  metric_3_share_capital: MetricDetail;
  metric_4_legal_nature: MetricDetail;
  metric_5_cnae_match: MetricDetail;
  metric_6_emec_credentials: MetricDetail;
  metric_7_contact_quality: MetricDetail;
  metric_8_special_situation: MetricDetail;
  total_score: number; // -70 a 100
  score_range: { min: number; max: number };
}
```

### Detalhe da Métrica
```typescript
{
  score: number;
  weight: number;
  weighted_score: number;
  justification: string;
}
```

### Classificação
```typescript
{
  level: "APROVADO" | "APROVADO COM RESSALVAS" | "ATENÇÃO" | "REPROVADO";
  score: number;
  threshold: { min: number; max: number };
  description: string;
}
```

### Decisão
```typescript
{
  approved: boolean;
  confidence: "ALTA" | "MÉDIA" | "BAIXA";
  justification: string; // Gerado por LLM
  recommendations: string[];
  llm_model_used: string; // ex: "claude-haiku-20240307"
}
```

### Resposta de Erro
```typescript
{
  error: {
    code: string;
    message: string;
    details: Record<string, any>;
  }
}
```

---

## Changelog

**v2.0.0 (2025-10-19)**
- Melhorias de UX e tratamento de erros
- Sistema completo de observabilidade (Sentry, métricas, health checks)
- Cabeçalho Retry-After em respostas 429
- Cache de 5 minutos para resultados
- Timeout de 30 segundos em requisições
- Logs estruturados com structlog
- Acessibilidade WCAG 2.1 Level AA

**v1.0.0 (2025-10-17)**
- Especificação inicial da API
- 8 endpoints documentados (analyze, status, results, history, reports, login, refresh, health)
- Formato de erro padronizado
- Autenticação JWT
- Regras de limitação de taxa

---

## Notas

1. **Long-Polling:** O endpoint `/api/analyze/{id}/status` suporta long-polling via parâmetro de query `timeout` (máx 30s). O servidor manterá a conexão até que o status mude ou o timeout expire.

2. **Idempotência:** POST `/api/analyze` previne análises duplicadas para o mesmo CNPJ dentro de 5 minutos (retorna `analysis_id` existente).

3. **Retenção de PDF:** Relatórios PDF são automaticamente deletados do S3 após 24 horas.

4. **Suporte a Webhook (Futuro):** Planejado para v2.1 - permitir que clientes registrem URLs de webhook para notificações de conclusão ao invés de polling.

5. **Paginação:** Endpoint de histórico usa paginação baseada em offset. Paginação baseada em cursor planejada para v2.2.

---

**Fim da Especificação da API**
