# 8. Epic 3: PDF Report Generation with Branding

**Epic Goal**: Develop professional PDF report generation that transforms risk analysis results into stakeholder-ready documents featuring Principia's branding (logo, colors, typography), complete metric breakdowns, CNPJ data summaries, and LLM justifications, with temporary cloud storage for 24-hour re-download capability.

## Story 3.1: Set Up PDF Generation Framework with ReportLab

**As a** developer,
**I want** a PDF generation module configured with ReportLab and Principia brand assets,
**so that** I can create consistently formatted reports with proper styling.

### Acceptance Criteria

1. `/app/utils/pdf_generator.py` module created with `PDFReportGenerator` class
2. ReportLab library installed and configured for A4 portrait layout (210mm × 297mm)
3. Principia logo image file loaded from configurable path (environment variable `PRINCIPIA_LOGO_PATH`)
4. Brand color constants defined: PRIMARY_GREEN, WARNING_YELLOW, ATTENTION_ORANGE, DANGER_RED (hex values TBD by design team)
5. Typography configured: Sans-serif (Helvetica) for headers/metrics, serif (Times) for body text
6. PDF metadata set: title, author ("Principia Educação"), creator, subject ("Análise de Risco CNPJ")
7. Unit tests verify: logo image loading, color constant access, basic PDF creation (empty document)
8. Generated PDFs open successfully in Adobe Reader and browser PDF viewers

## Story 3.2: Implement PDF Header and Footer with Branding

**As a** stakeholder,
**I want** every PDF report to display Principia's logo and confidentiality watermark,
**so that** the documents are properly branded and protected.

### Acceptance Criteria

1. PDF header includes: Principia logo (scaled to 40mm width, left-aligned), document title "Análise de Risco CNPJ" (right-aligned, 18pt bold)
2. Header separated from body by horizontal line (1pt, PRIMARY_GREEN color)
3. PDF footer includes: "CONFIDENCIAL - PRINCIPIA EDUCAÇÃO" watermark (centered, 8pt gray), page number (right-aligned), analysis timestamp (left-aligned, format: "DD/MM/YYYY HH:MM BRT")
4. Footer separated from body by horizontal line (0.5pt, light gray)
5. Header and footer appear on every page with consistent positioning
6. Unit tests verify header/footer presence in multi-page PDFs
7. Visual regression test compares generated PDF against reference screenshot (snapshot testing)

## Story 3.3: Implement Risk Score Summary Section in PDF

**As a** risk analyst,
**I want** the PDF to prominently display the classification result and total risk score,
**so that** I can immediately see the decision outcome.

### Acceptance Criteria

1. Summary section displays classification badge with color-coded background: "APROVADO" (green), "APROVADO COM RESSALVAS" (yellow), "ATENÇÃO" (orange), "REPROVADO" (red)
2. Badge styling: 50mm width, 15mm height, centered, rounded corners (3mm radius), white text (bold, 14pt)
3. Total risk score displayed below badge: "{score}/100" in large font (36pt bold), centered
4. If `requires_manual_review=True`, display warning icon (⚠) and text: "Requer revisão manual por analista" (red, 10pt)
5. Summary section positioned immediately below header (10mm margin)
6. Unit tests verify badge color matches classification (APROVADO → green, REPROVADO → red)
7. PDF layout tested with all 4 classification levels

## Story 3.4: Implement Metric Breakdown Table in PDF

**As a** risk analyst,
**I want** the PDF to show all 8 metrics with individual scores and weights,
**so that** I can understand how the total score was calculated.

### Acceptance Criteria

1. Metric table displays 8 rows (one per metric) with columns: Metric Name, Score, Max Score, Weight
2. Table styling: alternating row colors (white, light gray), borders (0.5pt gray), header row (dark gray background, white text, bold)
3. Metrics displayed in order: Regularidade, Maturidade, Capital Social, Natureza Jurídica, CNAE, Integridade, Situações Especiais, e-MEC
4. Negative scores displayed in red text (Situações Especiais, e-MEC if descredenciada)
5. Bonus scores displayed in green text with "+" prefix (e-MEC if credenciada)
6. Table positioned below summary section with 10mm spacing
7. Unit tests verify: correct metric order, score/max score/weight values match `MetricResult` inputs, color formatting for negative/positive scores
8. Table fits on single page without overflow (font size adjusted if necessary)

## Story 3.5: Implement CNPJ Data Summary Section in PDF

**As a** risk analyst,
**I want** the PDF to include complete CNPJ registration data,
**so that** I have all relevant information for decision-making and record-keeping.

### Acceptance Criteria

1. Data summary section displays: Razão Social, CNPJ (formatted: XX.XXX.XXX/XXXX-XX), Situação Cadastral, Capital Social (formatted: R$ X.XXX.XXX,XX), Data de Início de Atividade (formatted: DD/MM/YYYY), Natureza Jurídica
2. Address displayed: Logradouro, Número, Município, UF, CEP (formatted: XXXXX-XXX)
3. Contact information displayed: Email, Telefone (formatted if available)
4. CNAE information: CNAE Principal (code + description), CNAEs Secundários (list of codes)
5. Situação Especial displayed (if present) with warning formatting (red text, bold)
6. Section positioned below metric table with 10mm spacing
7. Unit tests verify: field formatting (CNPJ, Capital Social, dates), handling of missing fields (display "N/A"), UTF-8 encoding for Portuguese characters (razão social)
8. Long text fields (razão social, logradouro) wrap correctly within margins

## Story 3.6: Implement Justification and e-MEC Validation Sections in PDF

**As a** risk analyst,
**I want** the PDF to include the LLM-generated justification and e-MEC validation details,
**so that** I can communicate the analysis rationale to stakeholders.

### Acceptance Criteria

1. Justification section displays: Section header "Justificativa da Análise" (12pt bold), justification text (10pt, justified alignment, 1.5 line spacing)
2. Justification text limited to 5 lines maximum (truncate with "..." if longer)
3. e-MEC validation section displays: Section header "Validação e-MEC" (12pt bold), status ("Credenciada" / "Descredenciada" / "Não encontrada"), e-MEC link (if available, blue underlined hyperlink)
4. If curso livre exemption applied, display note: "Instituição isenta de validação e-MEC (curso livre)"
5. Sections positioned below CNPJ data summary with 10mm spacing between sections
6. Unit tests verify: justification text rendering with Portuguese characters, e-MEC status display, hyperlink functionality, curso livre note display
7. Disclaimer text included at bottom: "Esta análise é automatizada e serve como ferramenta de apoio. Decisões finais devem considerar avaliação humana." (8pt italic, gray)

## Story 3.7: Implement PDF Storage, Download, and Cleanup

**As a** risk analyst,
**I want** generated PDFs stored temporarily for 24 hours,
**so that** I can re-download reports without re-running analyses.

### Acceptance Criteria

1. PDF generator saves files to cloud storage (S3-compatible service) with filename pattern: `analise-{cnpj}-{YYYYMMDD-HHMMSS}.pdf`
2. Storage configuration uses environment variables: `S3_BUCKET_NAME`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_REGION`
3. API endpoint `GET /reports/{report_id}` returns PDF file with appropriate headers: `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="{filename}"`
4. Database record created in `analysis_reports` table: report_id (UUID), cnpj (masked in DB), s3_key, created_at, expires_at (created_at + 24h)
5. Background job (scheduled task) deletes expired PDFs from S3 daily at midnight BRT
6. Error handling: if S3 upload fails, return generated PDF directly in HTTP response (no storage)
7. Unit tests verify: filename pattern generation, S3 upload with mocked boto3 client, expiration date calculation
8. Integration test: upload PDF to S3, download via API endpoint, verify file integrity

---
