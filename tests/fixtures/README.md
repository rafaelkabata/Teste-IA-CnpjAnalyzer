# CNPJ API Fixtures - Test Data

Este diretório contém 10 fixtures JSON que simulam respostas da API CNPJ (https://open.cnpja.com) para diferentes cenários de análise de risco de Instituições de Ensino Superior (IES).

**Propósito:** Habilitar desenvolvimento offline e testes automatizados sem dependência da API CNPJ externa (conforme Story 1.3 do PRD).

---

## Fixtures e Cenários

### 1. `cnpj_aprovado_completo.json` ✅
**CNPJ:** 12.345.678/0001-95
**Cenário:** IES com pontuação perfeita (~100 pontos)
**Características:**
- Situação: ATIVA (30 pts)
- Maturidade: 9 anos - desde 2015 (20 pts)
- Capital Social: R$ 850.000 (15 pts)
- Natureza Jurídica: S.A. (10 pts)
- CNAE: Educação superior como principal (15 pts)
- Integridade: Todos os campos preenchidos (10 pts)
- Situação Especial: Normal (0 pts)
- e-MEC: Credenciada (+10 pts - mock)

**Score Esperado:** 100 pontos → **APROVADO** (verde)

---

### 2. `cnpj_aprovado_ressalvas.json` ⚠️
**CNPJ:** 23.456.789/0001-87
**Cenário:** IES com boa pontuação mas alguns pontos de atenção
**Características:**
- Situação: ATIVA (30 pts)
- Maturidade: 3 anos - desde 2021 (15 pts)
- Capital Social: R$ 180.000 (10 pts)
- Natureza Jurídica: LTDA médio porte (8 pts)
- CNAE: Educação como secundário (10 pts)
- Integridade: Completo (10 pts)
- Situação Especial: Normal (0 pts)
- e-MEC: Credenciada (+10 pts - mock)

**Score Esperado:** 83 pontos → **APROVADO COM RESSALVAS** (amarelo)

---

### 3. `cnpj_atencao.json` 🟠
**CNPJ:** 34.567.890/0001-79
**Cenário:** IES jovem com dados incompletos
**Características:**
- Situação: ATIVA (30 pts)
- Maturidade: 1 ano - desde 2023 (5 pts)
- Capital Social: R$ 65.000 (5 pts)
- Natureza Jurídica: LTDA pequeno porte (5 pts)
- CNAE: Educação superior como principal (15 pts)
- Integridade: Email e telefone faltando (5 pts)
- Situação Especial: Normal (0 pts)
- e-MEC: Não encontrada (0 pts - mock)

**Score Esperado:** 65 pontos → **ATENÇÃO** (laranja)
**Flag:** Requer revisão manual (dados incompletos)

---

### 4. `cnpj_reprovado.json` ❌
**CNPJ:** 45.678.901/0001-61
**Cenário:** IES com múltiplos problemas graves
**Características:**
- Situação: INAPTA (5 pts) ⚠️
- Maturidade: 1 ano - desde 2023 (5 pts)
- Capital Social: R$ 25.000 (0 pts)
- Natureza Jurídica: EIRELI (2 pts)
- CNAE: Sem CNAE educacional (0 pts) ⚠️
- Integridade: Dados muito incompletos (0 pts)
- Situação Especial: Normal (0 pts)
- e-MEC: Não encontrada (0 pts)

**Score Esperado:** 12 pontos → **REPROVADO** (vermelho)
**Flags:** Requer revisão manual (INAPTA + sem CNAE educacional)

---

### 5. `cnpj_suspensa.json` ⚠️
**CNPJ:** 56.789.012/0001-53
**Cenário:** IES com cadastro suspenso
**Características:**
- Situação: SUSPENSA (10 pts) ⚠️
- Maturidade: 6 anos - desde 2018 (20 pts)
- Capital Social: R$ 120.000 (10 pts)
- Natureza Jurídica: LTDA médio porte (8 pts)
- CNAE: Educação técnica como principal (15 pts)
- Integridade: Completo (10 pts)
- Situação Especial: Normal (0 pts)
- e-MEC: Credenciada (+10 pts - mock)

**Score Esperado:** 73 pontos → **APROVADO COM RESSALVAS** (amarelo)
**Flag:** Requer revisão manual (situação SUSPENSA)

---

### 6. `cnpj_recuperacao_judicial.json` 🔴
**CNPJ:** 67.890.123/0001-45
**Cenário:** IES em recuperação judicial
**Características:**
- Situação: ATIVA (30 pts)
- Maturidade: 14 anos - desde 2010 (20 pts)
- Capital Social: R$ 650.000 (15 pts)
- Natureza Jurídica: S.A. (10 pts)
- CNAE: Educação superior como principal (15 pts)
- Integridade: Completo (10 pts)
- Situação Especial: RECUPERACAO JUDICIAL (-30 pts) 🚨
- e-MEC: Credenciada (+10 pts - mock)

**Score Esperado:** 80 pontos → **APROVADO COM RESSALVAS** (amarelo)
**Nota:** Penalidade de -30 pontos reduz score significativamente

---

### 7. `cnpj_falencia.json` 🚨
**CNPJ:** 78.901.234/0001-37
**Cenário:** IES em processo de falência
**Características:**
- Situação: ATIVA (30 pts)
- Maturidade: 16 anos - desde 2008 (20 pts)
- Capital Social: R$ 300.000 (10 pts)
- Natureza Jurídica: LTDA médio porte (8 pts)
- CNAE: Educação superior como principal (15 pts)
- Integridade: Completo (10 pts)
- Situação Especial: FALENCIA (-50 pts) 🚨🚨
- e-MEC: Credenciada (+10 pts - mock)

**Score Esperado:** 53 pontos → **ATENÇÃO** (laranja)
**Nota:** Penalidade máxima de -50 pontos

---

### 8. `cnpj_sem_cnae_educacional.json` ❌
**CNPJ:** 89.012.345/0001-29
**Cenário:** Empresa não-educacional (consultoria)
**Características:**
- Situação: ATIVA (30 pts)
- Maturidade: 5 anos - desde 2019 (20 pts)
- Capital Social: R$ 200.000 (10 pts)
- Natureza Jurídica: LTDA médio porte (8 pts)
- CNAE: Consultoria empresarial (0 pts) ⚠️
- Integridade: Completo (10 pts)
- Situação Especial: Normal (0 pts)
- e-MEC: Não encontrada (0 pts)

**Score Esperado:** 78 pontos, mas **REPROVADO** por falta de CNAE educacional
**Flag:** Requer revisão manual (empresa não é IES)

---

### 9. `cnpj_dados_incompletos.json` 🟠
**CNPJ:** 90.123.456/0001-11
**Cenário:** Instituto de línguas com cadastro muito incompleto
**Características:**
- Situação: ATIVA (30 pts)
- Maturidade: 2 anos - desde 2022 (10 pts)
- Capital Social: R$ 45.000 (0 pts)
- Natureza Jurídica: LTDA pequeno porte (5 pts)
- CNAE: Ensino de idiomas (15 pts - curso livre)
- Integridade: 6+ campos faltando (0 pts) ⚠️
- Situação Especial: Normal (0 pts)
- e-MEC: Isento - curso livre (0 pts)

**Score Esperado:** 60 pontos → **ATENÇÃO** (laranja)
**Flags:** Requer revisão manual (integridade baixíssima)

---

### 10. `cnpj_curso_livre.json` ✅
**CNPJ:** 01.234.567/0001-03
**Cenário:** Escola de idiomas (curso livre - isento de e-MEC)
**Características:**
- Situação: ATIVA (30 pts)
- Maturidade: 8 anos - desde 2016 (20 pts)
- Capital Social: R$ 95.000 (5 pts)
- Natureza Jurídica: LTDA pequeno porte (5 pts)
- CNAE: 8593-7/00 - Ensino de idiomas (15 pts)
- Integridade: Completo (10 pts)
- Situação Especial: Normal (0 pts)
- e-MEC: **Isento** - curso livre (0 pts neutro)

**Score Esperado:** 85 pontos → **APROVADO** (verde)
**Nota:** CNAE 8593-7/00 aciona isenção de e-MEC (não penaliza)

---

## Uso nos Testes

### Testes Unitários
```python
import json
from pathlib import Path

def load_fixture(filename):
    fixture_path = Path(__file__).parent / "fixtures" / filename
    with open(fixture_path) as f:
        return json.load(f)

def test_aprovado_completo():
    cnpj_data = load_fixture("cnpj_aprovado_completo.json")
    result = analyze_cnpj(cnpj_data)
    assert result.total_score == 100
    assert result.classification == "APROVADO"
```

### Testes de Integração
```python
@pytest.mark.parametrize("fixture,expected_score,expected_classification", [
    ("cnpj_aprovado_completo.json", 100, "APROVADO"),
    ("cnpj_aprovado_ressalvas.json", 83, "APROVADO COM RESSALVAS"),
    ("cnpj_atencao.json", 65, "ATENÇÃO"),
    ("cnpj_reprovado.json", 12, "REPROVADO"),
])
def test_risk_classification(fixture, expected_score, expected_classification):
    cnpj_data = load_fixture(fixture)
    result = full_analysis_workflow(cnpj_data)
    assert result.total_score == expected_score
    assert result.classification == expected_classification
```

### Mock para API CNPJ
```python
@pytest.fixture
def mock_api_cnpj(monkeypatch):
    def mock_fetch(cnpj):
        # Map CNPJ to fixture
        fixture_map = {
            "12345678000195": "cnpj_aprovado_completo.json",
            "23456789000187": "cnpj_aprovado_ressalvas.json",
            # ... etc
        }
        return load_fixture(fixture_map.get(cnpj, "cnpj_reprovado.json"))

    monkeypatch.setattr("app.agents.data_collector.fetch_cnpj", mock_fetch)
```

---

## Notas Importantes

1. **CNPJs são fictícios** mas seguem o formato válido de 14 dígitos
2. **Datas são realistas** relativas a 2025 (ano do PRD)
3. **Valores de capital** refletem faixas definidas nas métricas do PRD
4. **CNAEs educacionais** série 85.XX conforme classificação IBGE
5. **e-MEC status** deve ser mockado nos testes (não está no JSON da API CNPJ real)

---

## Manutenção

Ao adicionar novos fixtures:
1. Seguir estrutura JSON da API CNPJ real
2. Garantir que o CNPJ seja único e válido (checksum correto)
3. Documentar cenário e score esperado neste README
4. Adicionar caso de teste correspondente

---

**Criado em:** 2025-10-17
**Versão:** 1.0
**Referência:** PRD v1.1 - Story 1.3 (Acceptance Criteria #1-15)
