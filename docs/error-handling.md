# Tratamento de Erros - CNPJ Analyzer

**Versão**: 2.0.0
**Data**: 2025-10-19

## Visão Geral

O sistema agora possui tratamento de erros robusto e amigável, com mensagens específicas para cada tipo de erro.

## Tipos de Erros Tratados

### 1. CNPJ Inválido (400 - Bad Request)

**Código**: `INVALID_CNPJ`

**Cenários**:
- CNPJ vazio ou nulo
- CNPJ muito curto (menos de 14 dígitos)
- CNPJ muito longo (mais de 14 dígitos)
- Todos os dígitos iguais (ex: 11111111111111)
- Dígito verificador incorreto

**Exemplo de resposta**:
```json
{
  "error": {
    "code": "INVALID_CNPJ",
    "message": "CNPJ muito curto. Esperado 14 dígitos, fornecido 3 dígito(s).",
    "details": {
      "provided_cnpj": "123",
      "expected_format": "14 dígitos numéricos (ex: 12.345.678/0001-95 ou 12345678000195)"
    }
  }
}
```

---

### 2. CNPJ Não Encontrado (404 - Not Found)

**Código**: `CNPJ_NOT_FOUND`

**Quando ocorre**: CNPJ não existe na base de dados da Receita Federal

**Exemplo de resposta**:
```json
{
  "error": {
    "code": "CNPJ_NOT_FOUND",
    "message": "CNPJ 12345678000195 não encontrado na base de dados da Receita Federal.",
    "details": {
      "cnpj": "12345678000195",
      "suggestion": "Verifique se o CNPJ está correto e se a empresa está ativa na Receita Federal."
    }
  }
}
```

---

### 3. Erro de Validação (422 - Unprocessable Entity)

**Código**: `VALIDATION_ERROR`

**Quando ocorre**: Dados enviados não correspondem ao schema esperado (Pydantic)

**Exemplo de resposta**:
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Erro de validação nos dados enviados.",
    "details": {
      "errors": [
        {
          "field": "body -> cnpj",
          "message": "field required",
          "type": "value_error.missing"
        }
      ],
      "suggestion": "Verifique se todos os campos obrigatórios estão preenchidos corretamente."
    }
  }
}
```

---

### 4. Limite de Taxa Excedido (429 - Too Many Requests)

**Código**: `RATE_LIMIT_EXCEEDED`

**Quando ocorre**: Muitas requisições em curto período de tempo

**Exemplo de resposta**:
```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Limite de requisições excedido.",
    "details": {
      "retry_after_seconds": 60,
      "suggestion": "Aguarde 60 segundos antes de tentar novamente."
    }
  }
}
```

---

### 5. Erro de API Externa (502 - Bad Gateway)

**Código**: `EXTERNAL_API_ERROR`

**Quando ocorre**: Erro ao comunicar com APIs externas (API CNPJ, e-MEC)

**Exemplo de resposta**:
```json
{
  "error": {
    "code": "EXTERNAL_API_ERROR",
    "message": "Erro ao consultar API externa: API CNPJ network error - service may be unavailable",
    "details": {
      "api_name": "API_CNPJ",
      "status_code": null,
      "suggestion": "Tente novamente em alguns instantes. Se o problema persistir, entre em contato com o suporte."
    }
  }
}
```

---

### 6. Serviço Indisponível (503 - Service Unavailable)

**Código**: `SERVICE_UNAVAILABLE`

**Quando ocorre**: Circuit Breaker aberto devido a falhas repetidas

**Exemplo de resposta**:
```json
{
  "error": {
    "code": "SERVICE_UNAVAILABLE",
    "message": "Serviço temporariamente indisponível devido a falhas repetidas.",
    "details": {
      "reset_timeout_seconds": 300,
      "suggestion": "O serviço será reativado automaticamente em 300 segundos. Tente novamente depois."
    }
  }
}
```

---

### 7. Erro Interno (500 - Internal Server Error)

**Código**: `INTERNAL_ERROR`

**Quando ocorre**: Erro inesperado no servidor

**Exemplo de resposta**:
```json
{
  "error": {
    "code": "INTERNAL_ERROR",
    "message": "Erro interno do servidor.",
    "details": {
      "error_type": "AttributeError",
      "suggestion": "Entre em contato com o suporte técnico."
    }
  }
}
```

---

## Exemplos de Uso

### Testando Validação de CNPJ

Execute o script de teste:
```bash
python scripts/test_error_messages.py
```

### Testando via API

**CNPJ muito curto**:
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "123"}'
```

**CNPJ com dígito verificador inválido**:
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "12345678000100"}'
```

**CNPJ não encontrado** (válido mas não existe):
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "12345678000195"}'
```

---

## Validação de CNPJ - Regras

### Formato Esperado
- 14 dígitos numéricos
- Aceita formatação: `12.345.678/0001-95`
- Aceita sem formatação: `12345678000195`

### Validações Aplicadas
1. **Comprimento**: Exatamente 14 dígitos
2. **Caracteres**: Apenas números (formatação é removida)
3. **Dígitos iguais**: Rejeita CNPJs com todos os dígitos iguais
4. **Dígitos verificadores**: Valida os 2 últimos dígitos usando algoritmo oficial

### Algoritmo de Validação

O algoritmo calcula dois dígitos verificadores:

**Primeiro dígito** (posição 13):
- Pesos: [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
- Aplica nos primeiros 12 dígitos
- Resto da divisão por 11
- Se resto < 2, dígito = 0; senão dígito = 11 - resto

**Segundo dígito** (posição 14):
- Pesos: [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
- Aplica nos primeiros 13 dígitos
- Mesma regra do primeiro dígito

---

## Logging

Todos os erros são registrados com contexto detalhado:

```python
logger.warning("invalid_cnpj_error", path=request.url.path, error=str(exc))
logger.error("external_api_error", api_name=exc.api_name, status_code=exc.status_code)
logger.error("unhandled_exception", error_type=type(exc).__name__, exc_info=True)
```

---

## Tratamento no Frontend

### Exemplo React

```typescript
async function analyzeCNPJ(cnpj: string) {
  try {
    const response = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ cnpj })
    });

    if (!response.ok) {
      const errorData = await response.json();
      const { code, message, details } = errorData.error;

      // Mostrar mensagem específica ao usuário
      switch (code) {
        case 'INVALID_CNPJ':
          toast.error(message);
          setFieldError('cnpj', message);
          break;

        case 'CNPJ_NOT_FOUND':
          toast.error(message);
          setSuggestion(details.suggestion);
          break;

        case 'RATE_LIMIT_EXCEEDED':
          toast.warning(`${message} ${details.suggestion}`);
          break;

        default:
          toast.error('Erro ao processar análise');
      }
      return;
    }

    const data = await response.json();
    // Processar sucesso
  } catch (error) {
    toast.error('Erro de conexão com o servidor');
  }
}
```

---

## Melhorias Implementadas

1. **Mensagens Detalhadas**: Cada erro tem mensagem específica e clara
2. **Sugestões de Ação**: Campo `suggestion` orienta o usuário
3. **Códigos Padronizados**: Códigos de erro consistentes para tratamento programático
4. **Contexto Rico**: Detalhes adicionais ajudam no debug
5. **Logging Estruturado**: Todos os erros são logados com contexto
6. **Exception Handlers Globais**: Captura todos os erros não tratados
7. **Validação Robusta**: Múltiplas camadas de validação de CNPJ

---

## Testando Localmente

### 1. Iniciar o servidor
```bash
python -m uvicorn app.main:app --reload
```

### 2. Testar validação
```bash
python scripts/test_error_messages.py
```

### 3. Testar via cURL
```bash
# CNPJ inválido
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "123"}'

# CNPJ válido
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "11.222.333/0001-81"}'
```
