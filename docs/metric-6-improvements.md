# Melhorias na Métrica 6 - e-MEC Credentials

**Versão**: 2.0.0
**Data**: 2025-10-19

---

## Problema Identificado

A Métrica 6 (e-MEC Credentials) estava retornando **score 0** para quase todas as empresas, causando impacto negativo injusto na pontuação final.

### Causa Raiz

A métrica original tinha uma lógica problemática:
- **Para empresas NÃO educacionais**: Retornava 0 pontos (neutro, mas desperdiçava 15 pontos de peso)
- **Para IES sem dados e-MEC**: Também retornava 0 pontos (deveria penalizar)
- **Resultado**: ~95% das análises recebiam 0 pontos nesta métrica

### Impacto

Com peso de 15 pontos, a métrica era **completamente inútil** para a maioria dos casos:
- Empresas de tecnologia, comércio, serviços: 0 pontos
- Consultorias, fintechs, startups: 0 pontos
- Apenas IES com dados válidos do e-MEC recebiam pontuação

---

## Solução Implementada

### Nova Lógica (Inteligente e Justa)

```python
class EmecCredentialsMetric(BaseMetric):
    """
    Avalia credenciamento e-MEC apenas para instituições educacionais.
    Para empresas não educacionais, atribui pontuação neutra positiva.
    """
```

### Estratégia em 3 Etapas

#### **1. Identificar se é Instituição Educacional (CNAE)**

```python
EDUCATIONAL_CNAES = [
    "8532",  # Educação superior - graduação
    "8533",  # Educação superior - pós-graduação
    "8541",  # Educação profissional técnico
    "8542",  # Educação profissional tecnológico
    "8599",  # Outras atividades de ensino
    "8513",  # Ensino fundamental
    "8520",  # Ensino médio
]
```

#### **2. Para Empresas NÃO Educacionais**

**Score: +10 pontos** (neutro positivo)

```json
{
  "score": 10,
  "justification": "Empresa não educacional - métrica e-MEC não se aplica (pontuação neutra)"
}
```

**Razão**: Não faz sentido penalizar uma empresa de tecnologia por não ter credenciamento e-MEC.

#### **3. Para Instituições Educacionais (IES)**

##### **3.1. IES SEM dados e-MEC**

**Score: -10 pontos** (suspeito)

```json
{
  "score": -10,
  "justification": "IES sem dados no e-MEC - situação irregular suspeita"
}
```

**Razão**: Uma IES legítima DEVE estar no e-MEC. Ausência é sinal de alerta.

##### **3.2. IES credenciada e ativa**

**Score: +15 pontos** (máximo)

```json
{
  "score": 15,
  "justification": "IES credenciada no e-MEC em atividade regular com 15 curso(s) ativo(s)"
}
```

##### **3.3. IES credenciada mas irregular**

**Score: +5 pontos** (parcial)

```json
{
  "score": 5,
  "justification": "IES credenciada no e-MEC mas situação irregular: EM_SUPERVISAO"
}
```

##### **3.4. IES descredenciada**

**Score: -15 pontos** (alto risco)

```json
{
  "score": -15,
  "justification": "IES descredenciada ou extinta no e-MEC - alto risco"
}
```

---

## Comparação Antes vs Depois

### Cenário 1: Startup de Tecnologia (CNAE 6201-5)

| Versão | Score | Justificativa |
|--------|-------|---------------|
| **Antes** | 0 | "Dados do e-MEC não disponíveis..." |
| **Depois** | +10 | "Empresa não educacional - métrica não se aplica" |

**Impacto**: +10 pontos na nota final

---

### Cenário 2: IES sem dados e-MEC (CNAE 8532-5)

| Versão | Score | Justificativa |
|--------|-------|---------------|
| **Antes** | 0 | "Dados do e-MEC não disponíveis..." |
| **Depois** | -10 | "IES sem dados no e-MEC - situação irregular" |

**Impacto**: -10 pontos (penalização justa)

---

### Cenário 3: IES Credenciada (CNAE 8532-5 + dados e-MEC)

| Versão | Score | Justificativa |
|--------|-------|---------------|
| **Antes** | +15 | "IES credenciada com X cursos ativos" |
| **Depois** | +15 | "IES credenciada em atividade regular com X curso(s)" |

**Impacto**: Sem mudança

---

## Distribuição de Scores (Estimativa)

### Antes

| Score | % de Casos | Tipo de Empresa |
|-------|------------|-----------------|
| 0 | ~95% | Não educacionais + IES sem dados |
| +5 a +15 | ~3% | IES com dados válidos |
| -15 | ~2% | IES descredenciadas |

**Problema**: 95% das análises desperdiçavam esta métrica!

### Depois

| Score | % de Casos | Tipo de Empresa |
|-------|------------|-----------------|
| +10 | ~90% | Não educacionais (pontuação justa) |
| -10 | ~3% | IES sem dados (penalização) |
| +5 a +15 | ~5% | IES com dados válidos |
| -15 | ~2% | IES descredenciadas |

**Benefício**: 100% das análises usam efetivamente a métrica!

---

## Código de Exemplo

### Detecção de IES

```python
def _is_educational_institution(self, cnpj_data: dict[str, Any]) -> bool:
    """Verifica se a empresa tem CNAE educacional"""
    cnae_principal = cnpj_data.get("cnae_fiscal_principal") or ""
    cnae_secundarias = cnpj_data.get("cnae_fiscal_secundaria") or []

    all_cnaes = [cnae_principal] + cnae_secundarias

    for cnae in all_cnaes:
        if cnae and any(cnae.startswith(edu_cnae) for edu_cnae in self.EDUCATIONAL_CNAES):
            return True

    return False
```

### Lógica de Pontuação

```python
def calculate(self, cnpj_data, emec_data=None):
    is_educational = self._is_educational_institution(cnpj_data)

    # Caso 1: NÃO educacional → score neutro positivo
    if not is_educational:
        return {"score": 10, "justification": "..."}

    # Caso 2: IES SEM dados e-MEC → penalizar
    if not emec_data:
        return {"score": -10, "justification": "..."}

    # Caso 3: IES COM dados e-MEC → avaliar
    # ... lógica de avaliação detalhada
```

---

## Testes Automatizados

Criamos suite completa de testes em [scripts/test_metric_6.py](../scripts/test_metric_6.py):

```bash
python scripts/test_metric_6.py
```

### Cobertura de Testes

- **Teste 1**: Empresa não educacional (comércio) → +10 pontos
- **Teste 2**: Empresa não educacional (tecnologia) → +10 pontos
- **Teste 3**: IES (CNAE 8532) sem dados e-MEC → -10 pontos
- **Teste 4**: IES (CNAE 8533 secundário) sem dados → -10 pontos
- **Teste 5**: IES credenciada e ativa → +15 pontos
- **Teste 6**: IES credenciada mas irregular → +5 pontos
- **Teste 7**: IES descredenciada → -15 pontos

**Resultado**: 7/7 testes passando!

---

## Melhorias Adicionais

### 1. CNAEs Educacionais Completos

Adicionamos todos os CNAEs relevantes de educação:
- 8513: Ensino fundamental
- 8520: Ensino médio
- 8532: Graduação
- 8533: Pós-graduação
- 8541: Técnico
- 8542: Tecnológico
- 8599: Outros ensinos

### 2. Detecção em CNAE Secundária

```python
all_cnaes = [cnae_principal] + cnae_secundarias
```

Agora detecta IES mesmo quando educação é atividade secundária.

### 3. Tratamento de "EXTINTA"

```python
if "DESCREDENCIADA" in credenciamento or "EXTINTA" in credenciamento:
    raw_score = -15
```

Penaliza também instituições extintas.

### 4. Ordem de Verificação Corrigida

```python
# Verifica DESCREDENCIADA primeiro (antes de CREDENCIADA genérico)
if "DESCREDENCIADA" in credenciamento:
    # -15 pontos
elif "CREDENCIADA" in credenciamento:
    # +5 ou +15 pontos
```

Evita que "DESCREDENCIADA" seja tratada como "CREDENCIADA".

---

## Impacto no Score Final

### Exemplo: E-commerce (não educacional)

| Métrica | Antes | Depois | Δ |
|---------|-------|--------|---|
| M1: Cadastral Status | +10 | +10 | 0 |
| M2: Registration Time | +10 | +10 | 0 |
| M3: Share Capital | +10 | +10 | 0 |
| M4: Legal Nature | +10 | +10 | 0 |
| M5: CNAE Match | +15 | +15 | 0 |
| **M6: e-MEC** | **0** | **+10** | **+10** |
| M7: Contact Quality | +10 | +10 | 0 |
| M8: Special Situation | +10 | +10 | 0 |
| **TOTAL** | **75** | **85** | **+10** |

**Classificação**: REGULAR → **EMPRESA SÓLIDA**

---

## Benefícios

- **Justiça**: Empresas não educacionais não são mais penalizadas
- **Precisão**: IES são avaliadas corretamente
- **Utilidade**: Métrica agora é efetiva em 100% dos casos
- **Transparência**: Justificativas claras e específicas
- **Testabilidade**: Suite completa de testes automatizados

---

## Como Testar

### 1. Rodar os Testes Automatizados

```bash
python scripts/test_metric_6.py
```

### 2. Testar com CNPJ Real

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "11.222.333/0001-81"}'
```

Verifique no resultado:
```json
{
  "risk_metrics": {
    "metric_6_emec_credentials": {
      "score": 10,
      "weight": 15,
      "weighted_score": 10,
      "justification": "Empresa não educacional - métrica e-MEC não se aplica (pontuação neutra)"
    }
  }
}
```

---

## Conclusão

A Métrica 6 foi **completamente reimplementada** com lógica inteligente que:

1. **Detecta automaticamente** o tipo de empresa (CNAE)
2. **Pontua de forma justa** empresas não educacionais
3. **Penaliza apropriadamente** IES sem credenciamento
4. **Avalia corretamente** IES credenciadas

**Antes**: Métrica inutilizada em 95% dos casos
**Agora**: Métrica efetiva e justa em 100% dos casos!

---

## Arquivos Modificados

- [app/metrics/metric_6_emec_credentials.py](../app/metrics/metric_6_emec_credentials.py) - Implementação melhorada
- [scripts/test_metric_6.py](../scripts/test_metric_6.py) - Testes automatizados (novo)
- [docs/metric-6-improvements.md](metric-6-improvements.md) - Esta documentação (novo)

---

**Documento gerado em**: 2025-10-19
**Versão**: 2.0.0
