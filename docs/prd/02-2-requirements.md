# 2. Requirements

## 2.1 Functional Requirements

**Data Collection & Integration**

- **FR1**: The system shall consume the public API CNPJ (https://open.cnpja.com/office/{cnpj}) to retrieve complete CNPJ data for any valid Brazilian CNPJ number.
- **FR2**: The system shall scrape e-MEC (https://emec.mec.gov.br) to validate IES credentialing status using the CNPJ as search parameter.
- **FR3**: The system shall handle API rate limits and implement exponential backoff retry logic for failed requests.
- **FR4**: The system shall validate CNPJ format (14 digits) and return appropriate error messages for invalid inputs.
- **FR5**: The system shall extract and structure all fields required for the 8 risk metrics from API responses.

**Metric 1: Regularidade Cadastral (30 points)**

- **FR6**: The system shall score Regularidade as 30 points if situacao_cadastral is "ATIVA", 10 points if "SUSPENSA", 5 points if "INAPTA", and 0 points if "BAIXADA" or "NULA".
- **FR7**: The system shall automatically classify any CNPJ with situacao_cadastral other than "ATIVA" as high-risk requiring manual review.

**Metric 2: Maturidade (20 points)**

- **FR8**: The system shall calculate company age by subtracting data_inicio_atividade from current date.
- **FR9**: The system shall score Maturidade as: ≥5 years = 20 points, 3-5 years = 15 points, 2-3 years = 10 points, 1-2 years = 5 points, <1 year = 0 points.

**Metric 3: Capital Social (15 points)**

- **FR10**: The system shall parse capital_social as numeric value in Brazilian Reais (BRL).
- **FR11**: The system shall score Capital Social as: ≥R$ 500,000 = 15 points, R$ 100,000-499,999 = 10 points, R$ 50,000-99,999 = 5 points, <R$ 50,000 = 0 points.

**Metric 4: Natureza Jurídica (10 points)**

- **FR12**: The system shall score Natureza Jurídica as: S.A. (Sociedade Anônima) = 10 points, LTDA (medium/large) = 8 points, LTDA (small) = 5 points, EIRELI = 2 points, Other = 0 points.
- **FR13**: The system shall determine LTDA size by capital_social thresholds (≥R$ 100k = medium/large, <R$ 100k = small).

**Metric 5: CNAE Educacional (15 points)**

- **FR14**: The system shall check if cnae_fiscal_principal matches any educational CNAE code (85.XX series).
- **FR15**: The system shall check if any cnae_fiscal_secundaria entries match educational CNAE codes.
- **FR16**: The system shall score CNAE as: Primary educational CNAE = 15 points, Secondary educational CNAE = 10 points, No educational CNAE = 0 points.
- **FR17**: The system shall flag CNPJs with no educational CNAEs as requiring manual review.

**Metric 6: Integridade Cadastral (10 points)**

- **FR18**: The system shall verify presence of critical fields: razao_social, capital_social, data_inicio_atividade, email, telefone, and complete address (logradouro, numero, municipio, uf, cep).
- **FR19**: The system shall score Integridade as: All fields present = 10 points, 1-2 missing = 5 points, 3+ missing = 0 points.

**Metric 7: Situações Especiais (-50 points)**

- **FR20**: The system shall check situacao_especial field for values "RECUPERACAO JUDICIAL", "RECUPERACAO EXTRAJUDICIAL", or "FALENCIA".
- **FR21**: The system shall apply penalties: Normal (null/empty) = 0 points, Recuperação = -30 points, Falência = -50 points.

**Metric 8: Validação e-MEC (+10 points)**

- **FR22**: The system shall search e-MEC database using CNPJ to determine credentialing status.
- **FR23**: The system shall score e-MEC as: Credenciada = +10 points, Descredenciada = -20 points, Not Found = 0 points.
- **FR24**: The system shall exempt "cursos livres" (non-formal education) from e-MEC validation requirement and apply 0 points (neutral) instead of penalty.

**Risk Score Calculation & Classification**

- **FR25**: The system shall sum all 8 metric scores to generate a total risk score (range: -70 to 100).
- **FR26**: The system shall classify results as: 85-100 = "APROVADO" (green), 70-84 = "APROVADO COM RESSALVAS" (yellow), 50-69 = "ATENÇÃO" (orange), 0-49 = "REPROVADO" (red).
- **FR27**: The system shall use an LLM (Claude Haiku or GPT-4-mini) to generate a 2-3 sentence justification in Portuguese explaining the classification decision and key risk factors.

**PDF Report Generation**

- **FR28**: The system shall generate a professional PDF report for each CNPJ analysis using ReportLab library.
- **FR29**: The PDF shall include Principia Educação logo in the header (configurable file path).
- **FR30**: The PDF shall display all 8 metrics with individual scores, weights, and total risk score prominently.
- **FR31**: The PDF shall show classification result (APROVADO/APROVADO COM RESSALVAS/ATENÇÃO/REPROVADO) with color-coded badge.
- **FR32**: The PDF shall include the LLM-generated justification text in a dedicated section.
- **FR33**: The PDF shall display complete CNPJ data including razao_social, CNPJ number, situacao_cadastral, capital_social, data_inicio_atividade, and address.
- **FR34**: The PDF shall include e-MEC validation status with link to e-MEC record if found.
- **FR35**: The PDF shall show analysis timestamp and system version number in footer.
- **FR36**: The PDF shall be downloadable from the web interface with filename pattern: `analise-{cnpj}-{YYYYMMDD}.pdf`.
- **FR37**: The system shall store generated PDFs temporarily (24 hours) in cloud storage for re-download.
- **FR38**: The PDF shall include a disclaimer: "Esta análise é automatizada e serve como ferramenta de apoio. Decisões finais devem considerar avaliação humana."
- **FR39**: The PDF layout shall follow Principia's brand guidelines (colors, fonts, spacing) as specified in design assets.

**Web Interface**

- **FR40**: The system shall provide a web form accepting CNPJ input (14 digits with or without formatting).
- **FR41**: The system shall display real-time analysis progress (data collection → risk analysis → report generation).
- **FR42**: The system shall show the complete analysis results on-screen with download button for PDF.
- **FR43**: The system shall maintain a history of recent analyses (last 50) visible to authenticated users only.

## 2.2 Non-Functional Requirements

**Performance**

- **NFR1**: The system shall complete full CNPJ analysis (including PDF generation) in under 30 seconds for 95% of requests.
- **NFR2**: The system shall support concurrent analysis of up to 10 CNPJs simultaneously without performance degradation.
- **NFR3**: The API endpoints shall respond to health checks within 200ms.

**Reliability & Availability**

- **NFR4**: The system shall implement fallback mechanisms when e-MEC scraping fails (retry with exponential backoff, then continue with 0 points for e-MEC metric).
- **NFR5**: The system shall log all API failures and retry attempts for debugging.
- **NFR6**: The system shall achieve 99% uptime during business hours (8am-8pm BRT).

**Security**

- **NFR7**: The system shall require authentication for all web interface access using JWT tokens.
- **NFR8**: The system shall not store CNPJ data beyond 24 hours except for analysis metadata (timestamp, score, classification).
- **NFR9**: The system shall validate all inputs to prevent injection attacks (CNPJ format validation, sanitization).

**Scalability**

- **NFR10**: The backend architecture shall support horizontal scaling to handle up to 500 analyses/day.
- **NFR11**: The system shall implement request queuing for burst traffic scenarios.

**Testing & Quality**

- **NFR12**: Backend code shall achieve minimum 70% test coverage measured by pytest-cov.
- **NFR13**: The system shall include integration tests with mocked API responses for offline development.
- **NFR14**: The system shall provide JSON fixtures for at least 10 representative CNPJ scenarios (APROVADO, REPROVADO, edge cases).

**Monitoring & Observability**

- **NFR15**: The system shall integrate with Sentry for error tracking and performance monitoring.
- **NFR16**: The system shall log all analysis requests with CNPJ (masked), timestamp, score, classification, and execution time.

---
