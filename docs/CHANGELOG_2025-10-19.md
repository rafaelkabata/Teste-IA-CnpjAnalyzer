# Changelog - 2025-10-19

## Correções e Melhorias Críticas

### 🐛 Correção 1: Erro ao processar CNPJs com Situação Especial

**Problema Identificado:**
- CNPJ 63.063.689/0001-13 (FMU) falhava com erro "Erro interno ao processar a análise"
- Causa: Campos `situacao_especial` e `data_situacao_especial` estavam sendo buscados em localização incorreta na resposta da API CNPJ

**Solução Implementada:**
- Atualizado `app/clients/api_cnpj.py` (linhas 236-237)
- Corrigida a extração de dados para buscar `special` e `specialDate` no nível raiz da resposta
- Antes: `company.get("special_situation")` ❌
- Depois: `data.get("special", {}).get("text")` ✅

**Arquivos Modificados:**
- `app/clients/api_cnpj.py`

---

### 🐛 Correção 2: Erro ao processar Capital Social nulo ou inválido

**Problema Identificado:**
- CNPJ 58.415.092/0001-50 (FAT - Fundação de Apoio à Tecnologia) mostrava erro "could not convert string to float: 'None'"
- Score de capital social estava incorreto (mostrando valores multiplicados por 100)

**Causas:**
1. **Capital Social Nulo**: Quando a API retorna `equity: null`, o código convertia para string `"None"` em vez de `"0"`
2. **Parsing Incorreto de Decimais**: O código removia TODOS os pontos, interpretando `750000.00` como `75000000` (75 milhões em vez de 750 mil)

**Soluções Implementadas:**

#### 1. Tratamento de Valores Nulos (api_cnpj.py, linha 222)
```python
# Antes:
"capital_social": str(company.get("equity", 0))  # ❌ Retorna "None" se equity for null

# Depois:
"capital_social": str(company.get("equity") or 0)  # ✅ Retorna "0" se equity for null
```

#### 2. Parsing Inteligente de Formato (metric_3_share_capital.py, linhas 49-54)
```python
# Antes:
capital_str = capital_str.replace(".", "").replace(",", ".")  # ❌ Remove TODOS os pontos

# Depois:
if ',' in capital_str:
    # Formato brasileiro (1.000.000,00): remove pontos, troca vírgula por ponto
    capital_str = capital_str.replace(".", "").replace(",", ".")
# Formato US (1000000.00): já tem ponto como decimal, usa direto ✅
```

**Testes Validados:**
- ✅ Capital nulo (`equity: null`) → score = 0
- ✅ Capital zero (`0`) → score = 0
- ✅ Capital formato US (`1500000.00`) → score = 10 (>= 1M)
- ✅ Capital formato BR (`1.500.000,00`) → score = 10 (>= 1M)
- ✅ Capital médio (`750000.00`) → score = 7 (500k-1M)
- ✅ Capital baixo (`250000.00`) → score = 5 (100k-500k)
- ✅ Capital muito baixo (`50000.00`) → score = 0 (< 100k)

**Arquivos Modificados:**
- `app/clients/api_cnpj.py` (linha 222)
- `app/metrics/metric_3_share_capital.py` (linhas 49-54)

---

### 🐛 Correção 3: Sistema de Pesos Permitindo Score 100 com Deficiências

**Problema Identificado:**
- CNPJ 58.415.092/0001-50 (e outros) apresentavam score total de **100 pontos** mesmo com **Capital Social = 0**
- Empresas com deficiências podiam alcançar classificação "EMPRESA SÓLIDA" incorretamente

**Causa Raiz:**
- Soma total dos pesos: **115 pontos** (excedia o máximo de 100)
- Margem de "folga": **15 pontos**
- Uma empresa podia perder até 15 pontos e ainda atingir score 100 após limitação

**Distribuição Antiga (INCORRETA):**
```
Métrica 1 - Situação Cadastral:  25 pontos
Métrica 2 - Tempo de Registro:   15 pontos
Métrica 3 - Capital Social:      10 pontos
Métrica 4 - Natureza Jurídica:   10 pontos
Métrica 5 - CNAE Match:          35 pontos
Métrica 6 - e-MEC:               15 pontos
Métrica 7 - Qualidade Contato:    3 pontos
Métrica 8 - Situação Especial:    2 pontos
────────────────────────────────────────
TOTAL:                          115 pontos ❌
```

**Exemplo do Problema:**
```
Capital Social = 0 (perde 10 pontos)
Outras métricas perfeitas = 105 pontos
Score final = min(105, 100) = 100 ✅ EMPRESA SÓLIDA
❌ INCORRETO: Empresa com capital zero classificada como SÓLIDA!
```

**Solução Implementada:**
Ajustados os pesos para soma exata de 100, mantendo proporções relativas:

**Nova Distribuição (CORRETA):**
```
Métrica 1 - Situação Cadastral:  22 pontos  (-3)
Métrica 2 - Tempo de Registro:   13 pontos  (-2)
Métrica 3 - Capital Social:       9 pontos  (-1)
Métrica 4 - Natureza Jurídica:    9 pontos  (-1)
Métrica 5 - CNAE Match:          30 pontos  (-5)
Métrica 6 - e-MEC:               13 pontos  (-2)
Métrica 7 - Qualidade Contato:    3 pontos  (mantido)
Métrica 8 - Situação Especial:    1 ponto   (-1)
────────────────────────────────────────
TOTAL:                          100 pontos ✅
```

**Impacto:**
- ✅ Score 100 agora significa **empresa perfeita** em TODAS as métricas
- ✅ Qualquer deficiência reduz proporcionalmente o score final
- ✅ Empresa com capital zero nunca terá score 100
- ⚠️ **Breaking Change**: Scores históricos serão ligeiramente menores (diferença de até 15%)

**Exemplo Após Correção:**
```
Capital Social = 0 (perde 9 pontos)
Outras métricas perfeitas = 91 pontos
Score final = 91 ✅ EMPRESA SÓLIDA (80-100)
✅ CORRETO: Ainda é sólida, mas o score reflete a deficiência
```

**Arquivos Modificados:**
- `app/metrics/metric_1_cadastral_status.py` (peso: 25 → 22)
- `app/metrics/metric_2_registration_time.py` (peso: 15 → 13)
- `app/metrics/metric_3_share_capital.py` (peso: 10 → 9)
- `app/metrics/metric_4_legal_nature.py` (peso: 10 → 9)
- `app/metrics/metric_5_cnae_match.py` (peso: 35 → 30)
- `app/metrics/metric_6_emec_credentials.py` (peso: 15 → 13)
- `app/metrics/metric_7_contact_quality.py` (peso: 3 → 3, mantido)
- `app/metrics/metric_8_special_situation.py` (peso: 2 → 1)

**Validação:**
✅ Soma dos pesos = 100 pontos (validado com script automático)

---

### 🚨 Nova Funcionalidade: Bloqueio Automático para Recuperação Judicial

**Justificativa:**
Empresas em recuperação judicial representam risco crítico para negócios, especialmente no setor educacional. Anteriormente, essas empresas apenas perdiam 10 pontos na análise, mas não eram bloqueadas automaticamente.

**Mudanças Implementadas:**

#### 1. Adicionada Regra de Bloqueio
- Recuperação Judicial agora aciona **reprovação automática** (score = 0)
- Implementado em `app/agents/risk_analyzer.py` (linhas 180-187)

**Situações que agora bloqueiam automaticamente:**
- ❌ Falência
- ❌ Liquidação
- ❌ Intervenção
- ❌ **Recuperação Judicial** (NOVO)

#### 2. Normalização de Texto
- Implementada função `_normalize_text()` para remover acentos e converter para maiúsculas
- Garante detecção consistente de variações como:
  - "Recuperação Judicial"
  - "RECUPERACAO JUDICIAL"
  - "Início de Recuperação Judicial"

**Implementação:**
```python
def _normalize_text(self, text: str) -> str:
    """Remove accents and convert to uppercase"""
    nfd = unicodedata.normalize('NFD', text)
    without_accents = ''.join(char for char in nfd if unicodedata.category(char) != 'Mn')
    return without_accents.upper()
```

#### 3. Arquivos Modificados:
- `app/agents/risk_analyzer.py`:
  - Adicionado import `unicodedata`
  - Adicionada função `_normalize_text()`
  - Atualizada lista `critical_special` para incluir "RECUPERACAO JUDICIAL"
  - Atualizada docstring do método `_check_blocking_rules()`

- `app/metrics/metric_8_special_situation.py`:
  - Adicionado import `unicodedata`
  - Atualizada documentação do módulo
  - Adicionada função `_normalize_text()`
  - Expandida lógica de cálculo para incluir Liquidação e Intervenção
  - Melhoradas justificativas com emojis e detalhes da situação
  - Atualizada docstring do método `calculate()`

---

### 📚 Documentação Atualizada

#### README.md
**Seções Atualizadas:**
- **Métricas Implementadas** (linhas 106-113):
  - Clarificado que BLOQUEIO é aplicado em situações críticas
  - Adicionada nota sobre normalização de texto

- **Critérios de Classificação** (linhas 231-240):
  - Tabela atualizada com indicação de **BLOQUEIO** em métricas críticas
  - Adicionada Recuperação Judicial à lista de situações bloqueantes

- **Regras de Bloqueio** (linhas 247-255):
  - Lista expandida com todas as 4 situações especiais bloqueantes
  - Adicionada nota sobre normalização de texto
  - Score explicitamente definido como 0 para casos bloqueados

#### docs/prd/07-7-epic-2-risk-analysis-engine-scoring.md
**Story 2.4 Atualizada:**
- Adicionadas situações: Liquidação e Intervenção
- Documentada normalização de texto (critério #2)
- Atualizada lógica de scoring (critério #3)
- Adicionada seção crítica sobre Blocking Rules (critério #4)
- Atualizada lista de testes (critério #8)

---

### 🧪 Testes Realizados

**Teste de Validação:**
- Criado script de teste `test_blocking_simple.py`
- Validados 4 cenários:
  1. ✅ FMU em Recuperação Judicial → BLOQUEADO
  2. ✅ Empresa em Falência → BLOQUEADO
  3. ✅ Empresa Normal → NÃO BLOQUEADO
  4. ✅ Empresa sem situação especial → NÃO BLOQUEADO

**Resultado:** Todos os testes passaram ✅

---

### 📊 Impacto na Análise

#### Exemplo: CNPJ 63.063.689/0001-13 (FMU)

**Dados da Empresa:**
- Razão Social: FACULDADES METROPOLITANAS UNIDAS EDUCACIONAIS LTDA
- Situação Cadastral: ATIVA
- Situação Especial: "Início de Recuperação Judicial" (desde 14/03/2025)
- CNAE Principal: 8531-7/00 (Educação superior - graduação)

**Antes das Mudanças:**
- ❌ Erro: "Erro interno ao processar a análise"

**Depois das Mudanças:**
- ✅ Análise processada com sucesso
- ⛔ **BLOQUEIO AUTOMÁTICO**
- Score Final: 0 (forçado)
- Classificação: "RISCO ELEVADO"
- Mensagem: "🚫 BLOQUEIO: Situação especial crítica - Início de Recuperação Judicial"

---

### 🔄 Compatibilidade

**Quebras de Compatibilidade:**
- ⚠️ CNPJs em Recuperação Judicial que anteriormente poderiam ser aprovados (se tivessem score > 80) agora serão **sempre reprovados**

**Migração:**
- Nenhuma ação necessária
- Sistema detecta automaticamente situações especiais existentes
- Análises antigas não são afetadas (mantêm classificação original)

---

### 🎯 Regras de Bloqueio Consolidadas

**Situações que resultam em REPROVAÇÃO AUTOMÁTICA (score = 0):**

1. **Situação Cadastral Crítica:**
   - BAIXADA
   - NULA
   - INAPTA

2. **Situação Especial Crítica:**
   - Falência
   - Liquidação
   - Intervenção
   - **Recuperação Judicial** ⬅️ NOVO

3. **CNAE Incompatível:**
   - Sem atividade educacional (CNAE não inicia com "85")

**Nota Importante:** Todas as regras de bloqueio utilizam normalização de texto (remoção de acentos + uppercase) para garantir detecção consistente independente da formatação da API externa.

---

### 👥 Autores

- Rafael Kabata (@rafaelkabata)

### 📅 Data

- 2025-10-19
