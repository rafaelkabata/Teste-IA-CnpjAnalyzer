# 7. Epic 2: Risk Analysis Engine & Scoring

**Epic Goal**: Build the core business logic by implementing all 8 risk metrics with precise calculation rules, score aggregation, classification decision logic, and LLM-powered justification generation. This epic delivers the Risk Analyzer and Decision Engine agents, producing complete risk assessments ready for PDF output.

## Story 2.1: Implement Regularidade Cadastral Metric (30 points)

**As a** risk analyst,
**I want** the system to score CNPJs based on their cadastral status,
**so that** inactive or problematic registrations are flagged with reduced scores.

### Acceptance Criteria

1. `RegularidadeMetric` class created in `/app/metrics/regularidade.py` implementing metric interface (`calculate(cnpj_data) -> MetricResult`)
2. Scoring logic: ATIVA = 30 points, SUSPENSA = 10 points, INAPTA = 5 points, BAIXADA/NULA = 0 points
3. `MetricResult` model includes: metric_name, score, max_score, weight, details (dict with situacao_cadastral value)
4. Any status other than ATIVA sets `requires_manual_review=True` flag in result
5. Unit tests cover all 4 status scenarios with expected scores
6. Edge case handling: null/empty situacao_cadastral defaults to 0 points and requires manual review
7. Metric execution completes in <100ms

## Story 2.2: Implement Maturidade, Capital Social, and Natureza Jurídica Metrics

**As a** risk analyst,
**I want** the system to evaluate company maturity, capital, and legal structure,
**so that** established, well-capitalized institutions receive higher risk scores.

### Acceptance Criteria

1. `MaturidadeMetric` class calculates company age from `data_inicio_atividade` and applies scoring: ≥5 years = 20pts, 3-5y = 15pts, 2-3y = 10pts, 1-2y = 5pts, <1y = 0pts
2. `CapitalSocialMetric` class parses `capital_social` as float and applies scoring: ≥R$ 500k = 15pts, R$ 100-499k = 10pts, R$ 50-99k = 5pts, <R$ 50k = 0pts
3. `NaturezaJuridicaMetric` class scores: S.A. = 10pts, LTDA (capital ≥R$ 100k) = 8pts, LTDA (capital <R$ 100k) = 5pts, EIRELI = 2pts, Other = 0pts
4. All metrics return `MetricResult` with score, max_score, weight, and details (dict with input values)
5. Unit tests cover: typical scenarios for each metric, edge cases (null dates, zero capital, unknown natureza jurídica)
6. Date parsing handles Brazilian format (DD/MM/YYYY) and ISO format (YYYY-MM-DD)
7. All 3 metrics execute in <200ms combined

## Story 2.3: Implement CNAE Educacional and Integridade Cadastral Metrics

**As a** risk analyst,
**I want** the system to verify educational activity classification and data completeness,
**so that** institutions with proper educational CNAEs and complete registrations score higher.

### Acceptance Criteria

1. `CNAEEducacionalMetric` class checks if `cnae_fiscal_principal` or any `cnae_fiscal_secundaria` entry starts with "85" (educational sector)
2. Scoring logic: Primary CNAE educational = 15pts, Secondary CNAE educational = 10pts, No educational CNAE = 0pts
3. CNPJs with no educational CNAEs set `requires_manual_review=True` flag
4. `IntegridadeCadastralMetric` class checks presence of: razao_social, capital_social, data_inicio_atividade, email, telefone, logradouro, numero, municipio, uf, cep
5. Scoring logic: All 10 fields present = 10pts, 1-2 missing = 5pts, 3+ missing = 0pts
6. Metric results include list of missing fields in details dict
7. Unit tests cover: primary/secondary/no educational CNAE, complete/partial/incomplete data scenarios
8. Both metrics execute in <150ms combined

## Story 2.4: Implement Situações Especiais and e-MEC Validation Metrics

**As a** risk analyst,
**I want** the system to penalize CNPJs in financial distress and reward e-MEC credentialed institutions,
**so that** the risk score reflects legal and regulatory status.

### Acceptance Criteria

1. `SituacoesEspeciaisMetric` class checks `situacao_especial` field for: "RECUPERACAO JUDICIAL", "RECUPERACAO EXTRAJUDICIAL", "FALENCIA", "LIQUIDACAO", "INTERVENCAO"
2. **Text normalization**: Removes accents and converts to uppercase before matching (handles variations like "Recuperação Judicial" or "RECUPERACAO JUDICIAL")
3. Scoring logic: Normal (null/empty) = +2pts, Recuperação Judicial = -10pts, Falência = -20pts, Liquidação = -5pts, Intervenção = -5pts
4. **CRITICAL - Blocking Rules**: The following situations trigger automatic rejection (score = 0) regardless of other metrics:
   - Situação especial: Falência, Liquidação, Intervenção, **Recuperação Judicial**
   - Situação cadastral: BAIXADA, NULA, INAPTA
   - CNAE: Sem atividade educacional
5. `EMecValidationMetric` class receives `EMecData` from scraper and scores: Credenciada = +10pts, Descredenciada = -20pts, Not Found = 0pts
6. Cursos livres exemption: if CNAE indicates "curso livre" (specific CNAE codes TBD), e-MEC score forced to 0pts (neutral)
7. Metric results include situacao_especial value and e-MEC status in details dict
8. Unit tests cover: normal/recuperação judicial/falência scenarios, credenciada/descredenciada/not found e-MEC statuses, curso livre exemption, text normalization
9. Both metrics execute in <100ms combined

## Story 2.5: Implement Risk Analyzer Agent with Score Aggregation

**As a** backend developer,
**I want** a Risk Analyzer agent that orchestrates all 8 metrics and calculates total risk score,
**so that** the system produces a single consolidated risk assessment.

### Acceptance Criteria

1. `RiskAnalyzerAgent` class created in `/app/agents/risk_analyzer.py` using LangGraph node pattern
2. Agent receives `CNPJData` and `EMecData` as input and executes all 8 metric calculations in sequence
3. Total score calculated by summing all metric scores (range: -70 to 100)
4. `RiskAnalysisResult` model includes: total_score, max_possible_score (100), metric_results (list of 8 `MetricResult` objects), requires_manual_review (bool)
5. Manual review flag set to True if any metric sets it OR if total_score < 50
6. Agent execution completes in <1 second for all 8 metrics
7. Unit tests use complete `CNPJData` fixtures to validate score aggregation logic
8. Integration test validates full data flow: CNPJData → 8 metrics → aggregated score

## Story 2.6: Implement Decision Engine with LLM Justification Generation

**As a** risk analyst,
**I want** the system to classify risk scores into decision categories and generate human-readable justifications,
**so that** I can quickly understand and communicate the analysis results.

### Acceptance Criteria

1. `DecisionEngineAgent` class created in `/app/agents/decision_engine.py` using LangGraph node pattern
2. Classification logic: 85-100 = "APROVADO" (green), 70-84 = "APROVADO COM RESSALVAS" (yellow), 50-69 = "ATENÇÃO" (orange), 0-49 = "REPROVADO" (red)
3. LLM integration via LangChain: Claude Haiku (primary) or GPT-4-mini (fallback) generates 2-3 sentence justification in Portuguese
4. Justification prompt template stored in `/app/prompts/decision_justification.txt` and includes: total_score, classification, top 3 contributing metrics (highest/lowest scores), requires_manual_review flag
5. LLM configuration: max 150 tokens, temperature 0.7, timeout 10 seconds
6. `FinalDecision` model includes: classification (str), classification_color (str), justification (str), total_score (int), requires_manual_review (bool), timestamp (datetime)
7. Error handling: if LLM call fails after 2 retries, fallback to template-based justification: "Classificação {classification} baseada em pontuação total de {score}/100."
8. Unit tests use mocked LLM responses to validate classification logic and justification formatting
9. Integration test with real LLM call (skippable in CI via environment variable)

---
