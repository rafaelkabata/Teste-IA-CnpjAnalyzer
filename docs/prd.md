# CNPJ Analyzer IES - Product Requirements Document (PRD)

**Version:** 1.1
**Last Updated:** 2025-10-17
**Document Owner:** Product Management

---

## Change Log

| Date | Version | Description | Author |
|------|---------|-------------|--------|
| 2025-10-17 | 1.1 | Added 4 stories to Epic 1 based on PO validation report (Stories 1.3-1.6: Fixtures, API docs, OpenAPI, Coding Standards) | PM Team (John) |
| 2025-10-17 | 1.0 | Initial PRD creation for CNPJ Analyzer IES MVP | PM Team |

---

## 1. Goals and Background Context

### 1.1 Goals

- Reduce CNPJ analysis time from 30 minutes per institution to under 30 seconds through automation
- Enable Principia to process 100+ IES analyses per day (currently limited to ~16 due to manual process)
- Provide consistent, data-driven risk assessment using 8 weighted metrics across all IES evaluations
- Generate professional PDF reports with automated risk scores and AI-generated justifications for stakeholder communication
- Establish scalable foundation for growing to 500+ analyses/day as Principia expands operations

### 1.2 Background Context

Principia is a fintech specializing in educational credit, working with private Educational Institutions (IES) across Brazil through receivables financing. Currently, their risk analysts spend 30 minutes manually analyzing each CNPJ, resulting in 50 hours of daily work for 100 institutions - an unsustainable process that creates a bottleneck for business growth.

The CNPJ Analyzer IES system will automate this analysis by consuming public CNPJ data (API CNPJ), validating educational credentials (e-MEC), and applying a standardized 8-metric risk framework. The system uses a multi-agent AI architecture to collect data, analyze risk, and generate classification decisions with LLM-powered justifications, all delivered in a professional PDF report featuring Principia's branding.

---

## 2. Requirements

### 2.1 Functional Requirements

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

### 2.2 Non-Functional Requirements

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

## 3. User Interface Design Goals

### 3.1 Overall UX Vision

The CNPJ Analyzer interface should feel fast, professional, and trustworthy - reflecting Principia's brand as a modern fintech. The analysis workflow must be dead simple: paste CNPJ → click analyze → view results. Real-time progress indicators build confidence during the 10-30 second processing time. Results are presented with clear visual hierarchy: classification badge (color-coded), risk score (large number), metric breakdown (collapsible table), and justification text (readable paragraph). The PDF download is prominently featured as the primary output artifact.

**Key Assumption**: Users are internal Principia analysts who understand risk metrics - interface prioritizes efficiency over explanatory content.

### 3.2 Key Interaction Paradigms

- **Single-page workflow**: No navigation required for core analysis task
- **Optimistic progress**: Show incremental progress (Data collection → Risk analysis → Report generation) rather than generic spinner
- **Immediate feedback**: Form validation on CNPJ input (format check, duplicate detection)
- **Download-first**: PDF download button is primary CTA after analysis completes
- **History sidebar**: Collapsible recent analyses list for quick re-access

### 3.3 Core Screens and Views

1. **Analysis Input Screen** (Home)
   - CNPJ input field (auto-formats as user types: XX.XXX.XXX/XXXX-XX)
   - "Analisar CNPJ" primary button
   - Recent analyses sidebar (collapsed by default on mobile)

2. **Analysis Progress Screen**
   - Animated progress indicator with stage labels
   - Current stage highlighted (Coletando dados → Analisando riscos → Gerando relatório)
   - Estimated time remaining

3. **Results Display Screen**
   - Classification badge (APROVADO/APROVADO COM RESSALVAS/ATENÇÃO/REPROVADO) with color
   - Risk score (large, centered number out of 100)
   - "Baixar PDF Completo" download button (primary CTA)
   - Collapsible metric breakdown table (8 metrics with scores)
   - Justification text section
   - CNPJ data summary (razão social, situação cadastral, capital social)
   - "Nova Análise" button to reset

4. **Recent Analyses History** (Sidebar/Modal)
   - List of last 50 analyses with CNPJ, date, classification
   - Click to re-view results or re-download PDF

### 3.4 Accessibility

**WCAG AA compliance required** for web interface:
- Keyboard navigation support for all interactive elements
- Screen reader labels for all form inputs and buttons
- Sufficient color contrast (4.5:1 minimum) for classification badges
- Focus indicators on all focusable elements
- Alt text for Principia logo

**Assumption**: Internal tool usage justifies AA (not AAA) standard.

### 3.5 Branding

- **Principia Educação logo**: Provided as PNG/SVG asset, displayed in header of both web interface and PDF reports
- **Color palette**: Primary brand colors used for classification badges (green/yellow/orange/red) and CTAs - exact hex values to be provided by design team
- **Typography**: Modern sans-serif (Inter or similar) for web, professional serif (Georgia or similar) for PDF body text
- **Tone**: Professional, confident, data-driven - no playful elements

**Assumption**: Principia brand assets will be provided before UI development begins.

### 3.6 Target Device and Platforms

**Web Responsive** (desktop-first with mobile optimization):
- **Primary**: Desktop browsers (Chrome, Firefox, Edge) at 1920x1080 and 1366x768
- **Secondary**: Tablet (iPad) in landscape mode
- **Tertiary**: Mobile (iOS/Android) in portrait mode with simplified layout

**Rationale**: Internal analysts primarily use desktop workstations, but mobile support enables field analysis scenarios.

---

## 4. Technical Assumptions

### 4.1 Repository Structure

**Multi-repo approach** with two independent repositories:

1. **cnpj-analyzer-backend**: Python FastAPI backend with AI agents, API integration, and PDF generation
2. **cnpj-analyzer-frontend**: Next.js 14+ frontend with TypeScript

**Rationale**: Separation enables independent deployment cycles (backend may need hotfixes for API changes without frontend redeployment), different tech stacks (Python vs JavaScript), and clearer team ownership if Principia scales engineering team.

### 4.2 Service Architecture

**Monolith modular architecture** (NOT microservices):

- **Backend monolith**: Single FastAPI application with internal modules (data_collector, risk_analyzer, decision_engine, pdf_generator)
- **Multi-agent pattern**: LangGraph orchestrates 3 agents within the monolith (Data Collector → Risk Analyzer → Decision Engine)
- **Rationale**: MVP scope doesn't justify microservices complexity. Modular monolith provides clean separation of concerns with simpler deployment, debugging, and development. Can refactor to microservices later if scaling requires it.

**Technology Stack**:

- **Backend**: Python 3.11+, FastAPI, LangGraph, LangChain, ReportLab (PDF), Playwright (scraping), httpx (HTTP client)
- **Frontend**: Next.js 14+ (App Router), TypeScript, Shadcn/ui, TailwindCSS, React Query
- **LLM**: Claude Haiku or GPT-4-mini via LangChain (for justification generation)
- **Database**: PostgreSQL for analysis metadata and history (Supabase free tier)
- **Storage**: Cloud storage for temporary PDF files (S3-compatible, 24h retention)
- **Hosting**: Vercel (frontend), Railway or Render (backend) - free tiers for MVP

### 4.3 Testing Requirements

**Testing pyramid with pragmatic coverage**:

1. **Unit tests** (70%+ backend coverage required):
   - All 8 metric calculation functions (data_in → score_out)
   - CNPJ validation logic
   - PDF generation (snapshot testing for layout)
   - Pytest with pytest-cov

2. **Integration tests** (critical paths):
   - Full analysis workflow with mocked API responses (API CNPJ + e-MEC)
   - JSON fixtures for 10 representative scenarios (APROVADO, REPROVADO, edge cases)
   - End-to-end API endpoint tests (POST /analyze with mocked external dependencies)

3. **Manual testing** (before production):
   - Real API CNPJ integration with 10 known IES CNPJs
   - e-MEC scraper with 5 credentialed + 5 non-credentialed institutions
   - PDF generation with Principia logo and brand colors
   - Frontend user flows on desktop and mobile

**Rationale**: High backend unit test coverage ensures metric calculation accuracy (critical business logic). Integration tests with mocks enable fast offline development. Manual testing validates real-world API behavior before production.

**Testing Tools**: Pytest, pytest-mock, pytest-httpx, Playwright (for e-MEC scraper testing)

### 4.4 Additional Technical Assumptions and Requests

**API Dependencies & Fallback**:
- API CNPJ (https://open.cnpja.com) is primary data source - no fallback planned for MVP (acceptable risk given API stability)
- e-MEC scraping is secondary validation - failure should NOT block analysis (continue with 0 points for e-MEC metric)
- Implement circuit breaker pattern for e-MEC scraper (fail fast after 3 consecutive failures)

**LLM Configuration**:
- Default to Claude Haiku (lower cost, sufficient quality for justifications)
- Fallback to GPT-4-mini if Haiku unavailable
- Max 150 tokens for justification generation (2-3 sentences)
- Temperature 0.7 for balanced creativity and consistency
- Prompt template stored in codebase (not hardcoded)

**PDF Generation**:
- Principia logo file path configurable via environment variable
- PDF template designed for A4 portrait layout
- Support for Portuguese characters (UTF-8 encoding)
- Include watermark "CONFIDENCIAL - PRINCIPIA EDUCAÇÃO" in footer

**Deployment & CI/CD**:
- GitHub Actions for automated testing on PRs
- Automatic deployment to staging on merge to `main`
- Manual approval required for production deployment
- Environment variables managed via hosting platform (Vercel/Railway)
- Sentry integration for error tracking (free tier)

**Security & Compliance**:
- No storage of PII beyond 24 hours (LGPD compliance consideration)
- JWT authentication for API endpoints
- Rate limiting (10 requests/minute per user for MVP)
- CNPJ masking in logs (XX.XXX.XXX/XXXX-XX → XX.XXX.XXX/****-**)

**Budget Constraints**:
- Target $0 infrastructure costs for MVP (free tiers: Vercel, Railway/Render, Supabase)
- LLM API budget: $100/month (sufficient for ~10,000 justifications at Claude Haiku pricing)
- Monitoring: Sentry free tier (5k events/month)

---

## 5. Epic List

### Epic 1: Foundation & Core Data Collection
**Goal**: Establish project infrastructure, repository structure, CI/CD pipeline, API specifications, testing fixtures, and coding standards. Implement the Data Collector agent to reliably fetch CNPJ data from public APIs, ensuring a solid foundation for risk analysis with clear contracts and development guidelines.

### Epic 2: Risk Analysis Engine & Scoring
**Goal**: Implement the 8-metric risk framework with accurate score calculation, classification logic, and LLM-powered justification generation to deliver the core business value of automated risk assessment.

### Epic 3: PDF Report Generation with Branding
**Goal**: Build professional PDF report generation with Principia branding (logo, colors, layout) that presents risk scores, metric breakdowns, and justifications in a stakeholder-ready format for download and distribution.

### Epic 4: Web Interface & User Experience
**Goal**: Deliver a responsive web interface with real-time progress tracking, results display, PDF download, and analysis history to enable Principia analysts to efficiently perform CNPJ analyses at scale.

---

## 6. Epic 1: Foundation & Core Data Collection

**Epic Goal**: Establish the technical foundation by setting up backend/frontend repositories, CI/CD pipelines, core dependencies, API endpoint specifications, comprehensive testing fixtures, and development guidelines. Implement the Data Collector agent to reliably fetch and structure CNPJ data from API CNPJ. This epic delivers a working health check endpoint, fully documented API contracts, offline development capabilities via fixtures, and basic CNPJ data retrieval functionality, validating infrastructure and external API integration.

**Stories Added from PO Validation:**
- Story 1.3 (CRITICAL): JSON Fixtures for offline development
- Story 1.4 (CRITICAL): REST API Endpoint documentation
- Story 1.5 (RECOMMENDED): OpenAPI/Swagger documentation
- Story 1.6 (RECOMMENDED): Coding standards document

### Story 1.1: Initialize Backend Repository with FastAPI and Core Dependencies

**As a** developer,
**I want** a properly configured Python backend repository with FastAPI, LangGraph, and testing frameworks,
**so that** I can start building the CNPJ analysis API on a solid foundation with CI/CD.

#### Acceptance Criteria

1. Backend repository (`cnpj-analyzer-backend`) created with Python 3.11+ configuration (pyproject.toml with Poetry or requirements.txt)
2. FastAPI application initialized with health check endpoint (`GET /health`) returning `{"status": "ok", "version": "1.0.0"}`
3. Project structure follows modular architecture: `/app/agents`, `/app/api`, `/app/models`, `/app/utils`, `/tests`
4. Core dependencies installed: FastAPI, LangGraph, LangChain, httpx, pydantic, pytest, pytest-cov
5. GitHub Actions CI pipeline configured to run `pytest` on every PR with minimum 70% coverage requirement
6. Environment variable management set up (`.env.example` file with API_CNPJ_URL, LLM_API_KEY placeholders)
7. README.md includes setup instructions (install dependencies, run locally, run tests)
8. Health check endpoint passes in local development (`uvicorn app.main:app --reload`)

### Story 1.2: Initialize Frontend Repository with Next.js and UI Framework

**As a** developer,
**I want** a Next.js 14+ frontend repository with TypeScript, Shadcn/ui, and responsive layout,
**so that** I can build the user interface for CNPJ analysis with modern React patterns.

#### Acceptance Criteria

1. Frontend repository (`cnpj-analyzer-frontend`) created with Next.js 14+ using App Router and TypeScript
2. Shadcn/ui and TailwindCSS configured for component library and styling
3. Basic layout component created with Principia logo placeholder in header and responsive navigation
4. Environment variable management set up (`.env.local.example` with NEXT_PUBLIC_API_URL placeholder)
5. ESLint and Prettier configured for code quality and formatting
6. GitHub Actions CI pipeline configured to run `npm run lint` and `npm run build` on every PR
7. Homepage route (`/`) renders with placeholder text "CNPJ Analyzer - Coming Soon" and Principia logo
8. Application runs locally (`npm run dev`) and builds successfully (`npm run build`)

### Story 1.3: Create API CNPJ JSON Fixtures for Offline Development

**As a** developer,
**I want** comprehensive JSON fixtures representing various API CNPJ response scenarios,
**so that** I can develop and test the system offline without depending on external API availability.

#### Acceptance Criteria

1. Create `tests/fixtures/` directory in backend repository with 10 JSON fixture files representing different CNPJ scenarios
2. **Fixture 1:** `cnpj_aprovado_completo.json` - IES with perfect score (ATIVA, 5+ years, high capital, S.A., primary educational CNAE, complete data, no special situations, e-MEC credentialed)
3. **Fixture 2:** `cnpj_aprovado_ressalvas.json` - IES with good score but minor issues (ATIVA, 3 years, medium capital, LTDA, secondary educational CNAE)
4. **Fixture 3:** `cnpj_atencao.json` - IES requiring attention (ATIVA, 1 year, low capital, incomplete data)
5. **Fixture 4:** `cnpj_reprovado.json` - IES failing score (INAPTA, low capital, no educational CNAE)
6. **Fixture 5:** `cnpj_suspensa.json` - CNPJ with SUSPENSA status
7. **Fixture 6:** `cnpj_recuperacao_judicial.json` - CNPJ in judicial recovery
8. **Fixture 7:** `cnpj_falencia.json` - CNPJ in bankruptcy
9. **Fixture 8:** `cnpj_sem_cnae_educacional.json` - Valid CNPJ without educational CNAEs
10. **Fixture 9:** `cnpj_dados_incompletos.json` - CNPJ missing critical fields (email, phone, address)
11. **Fixture 10:** `cnpj_curso_livre.json` - Non-formal education institution (curso livre CNAE, exempt from e-MEC)
12. Each fixture follows exact API CNPJ response structure from https://open.cnpja.com/office/{cnpj}
13. Fixtures include realistic Brazilian company names, addresses, and CNPJs (can use fake but valid format)
14. README.md in `tests/fixtures/` documents each fixture's purpose and expected risk score
15. All fixtures validated against Pydantic `CNPJData` model (can be parsed without errors)

#### Priority

**CRITICAL** - Blocker identified in PO validation report. Must be completed before Epic 1 development begins.

### Story 1.4: Design and Document REST API Endpoints

**As a** frontend developer,
**I want** clear specifications for all backend API endpoints,
**so that** I can integrate the frontend with confidence and without ambiguity.

#### Acceptance Criteria

1. Create `docs/api-specification.md` documenting all 7 API endpoints with request/response schemas
2. **Endpoint 1:** `POST /api/analyze` - Initiate CNPJ analysis
   - Request: `{"cnpj": "12345678000195"}`
   - Response: `{"analysis_id": "uuid", "status": "queued"}`
   - Status codes: 200 (success), 400 (invalid CNPJ), 429 (rate limit), 500 (server error)
3. **Endpoint 2:** `GET /api/analyze/{analysis_id}/status` - Poll analysis progress
   - Response: `{"stage": "data_collection|risk_analysis|report_generation", "status": "in_progress|completed|failed", "progress_percentage": 0-100, "error": null}`
   - Status codes: 200 (success), 404 (analysis not found)
4. **Endpoint 3:** `GET /api/analyses/{analysis_id}` - Retrieve complete analysis results
   - Response: Full `FinalDecision` object with CNPJData, RiskAnalysisResult, classification, justification
   - Status codes: 200 (success), 404 (not found), 401 (unauthorized)
5. **Endpoint 4:** `GET /api/analyses/history` - Fetch last 50 analyses for authenticated user
   - Query params: `?limit=50&offset=0`
   - Response: `{"analyses": [{"analysis_id": "uuid", "cnpj": "XX.XXX.XXX/****-**", "timestamp": "ISO8601", "classification": "APROVADO", "score": 85}]}`
   - Status codes: 200 (success), 401 (unauthorized)
6. **Endpoint 5:** `GET /api/reports/{report_id}` - Download PDF report
   - Headers: `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="analise-{cnpj}-{YYYYMMDD}.pdf"`
   - Status codes: 200 (success), 404 (report expired or not found), 401 (unauthorized)
7. **Endpoint 6:** `POST /api/auth/login` - Authenticate user
   - Request: `{"email": "analyst@principia.com.br", "password": "********"}`
   - Response: `{"access_token": "jwt_token", "expires_in": 3600, "refresh_token": "refresh_jwt"}`
   - Status codes: 200 (success), 401 (invalid credentials), 400 (validation error)
8. **Endpoint 7:** `POST /api/auth/refresh` - Refresh expired JWT token
   - Request: `{"refresh_token": "refresh_jwt"}`
   - Response: `{"access_token": "new_jwt_token", "expires_in": 3600}`
   - Status codes: 200 (success), 401 (invalid refresh token)
9. **Endpoint 8 (Bonus):** `GET /health` - Health check (already defined in Story 1.1)
10. All endpoints include authentication requirements (JWT in Authorization header, except /health and /auth/login)
11. Rate limiting rules documented: 10 requests/minute per user for `/api/analyze`, no limit for other endpoints (MVP)
12. Error response format standardized: `{"error": {"code": "INVALID_CNPJ", "message": "CNPJ format is invalid", "details": {}}}`

#### Priority

**CRITICAL** - Blocker identified in PO validation report. Required before Epic 4 (frontend) development.

### Story 1.5: Add OpenAPI/Swagger Documentation Generation

**As a** developer or API consumer,
**I want** interactive API documentation automatically generated from code,
**so that** I can explore and test endpoints without reading static docs.

#### Acceptance Criteria

1. Install and configure `fastapi.openapi` (built-in) or `fastapi-swagger-ui` library
2. OpenAPI schema automatically generated from FastAPI route definitions and Pydantic models
3. Swagger UI accessible at `/docs` endpoint showing all API endpoints
4. ReDoc alternative documentation accessible at `/redoc` endpoint
5. All endpoints include descriptions, request/response schemas, and example payloads
6. Authentication scheme documented in OpenAPI spec (JWT Bearer token)
7. Example requests/responses populated for all 7 main endpoints
8. OpenAPI spec exportable as JSON at `/openapi.json` for external tools
9. README.md updated with link to Swagger UI documentation

#### Priority

**RECOMMENDED** - Quality improvement identified in PO validation report. Should be completed during Epic 1.

### Story 1.6: Create Coding Standards and Development Guidelines

**As a** developer,
**I want** clear coding standards and development guidelines documented,
**so that** the codebase remains consistent and maintainable as the project grows.

#### Acceptance Criteria

1. Create `docs/architecture/coding-standards.md` with comprehensive development guidelines
2. **Python Style Guide:**
   - Code formatting: Black (line length 100) + isort for import sorting
   - Linting: Ruff or Flake8 with specific rules enabled
   - Type hints: Required for all function signatures (enforced by mypy)
   - Docstrings: Google-style docstrings for all public functions and classes
3. **TypeScript/React Style Guide:**
   - Code formatting: Prettier (integrated with ESLint)
   - Linting: ESLint with Airbnb or Standard config
   - Component patterns: Functional components with hooks (no class components)
   - File naming: kebab-case for files, PascalCase for components
4. **Commit Conventions:**
   - Format: `<type>(<scope>): <subject>` (Conventional Commits)
   - Types: feat, fix, docs, style, refactor, test, chore
   - Examples: `feat(metrics): add Capital Social metric`, `fix(api): handle CNPJ validation edge case`
5. **Testing Patterns:**
   - Test file naming: `test_*.py` for Python, `*.test.ts` for TypeScript
   - Test structure: AAA pattern (Arrange, Act, Assert)
   - Mocking strategy: Use pytest-mock for backend, MSW for frontend API mocking
   - Minimum coverage: 70% for backend, 60% for frontend
6. **Git Workflow:**
   - Branch naming: `feature/`, `fix/`, `chore/` prefixes
   - PR requirements: Passing CI, code review approval, no merge conflicts
   - Main branch protection: Direct commits blocked, require PR + CI pass
7. **Code Review Guidelines:**
   - Checklist: Tests added, docs updated, no hardcoded secrets, performance considered
   - Response time: Reviewers respond within 24 hours
8. Pre-commit hooks configured (optional): Black, isort, Ruff for Python; Prettier, ESLint for TypeScript
9. Guidelines integrated into CI/CD: Linting and formatting checks run on every PR

#### Priority

**RECOMMENDED** - Quality improvement identified in PO validation report. Should be completed during Epic 1.

### Story 1.7: Implement Data Collector Agent for API CNPJ Integration

**As a** backend developer,
**I want** a Data Collector agent that fetches complete CNPJ data from API CNPJ,
**so that** the system has structured input data for risk analysis.

#### Acceptance Criteria

1. `DataCollectorAgent` class created in `/app/agents/data_collector.py` using LangGraph node pattern
2. HTTP client module (`/app/utils/api_client.py`) implements GET request to `https://open.cnpja.com/office/{cnpj}` with timeout (10s) and retry logic (3 attempts with exponential backoff)
3. CNPJ validation function rejects invalid formats (must be exactly 14 digits, optionally formatted with dots/slashes/dashes)
4. API response parsed into Pydantic model (`CNPJData`) with fields: razao_social, cnpj, situacao_cadastral, capital_social, data_inicio_atividade, cnae_fiscal_principal, cnae_fiscal_secundaria (list), email, telefone, logradouro, numero, municipio, uf, cep, situacao_especial
5. Error handling for API failures (404 = CNPJ not found, 429 = rate limited, 500 = server error) returns structured error response
6. Unit tests cover: valid CNPJ parsing, invalid CNPJ rejection, successful API response parsing, API error scenarios (mocked responses)
7. Integration test uses JSON fixture (`tests/fixtures/cnpj_valid_response.json`) to validate full data flow
8. Agent execution completes in <5 seconds for successful API response

### Story 1.8: Implement e-MEC Scraper for Educational Validation

**As a** backend developer,
**I want** a web scraper that searches e-MEC by CNPJ and extracts credentialing status,
**so that** the risk analyzer can validate educational institution credentials.

#### Acceptance Criteria

1. `EMecScraperAgent` class created in `/app/agents/emec_scraper.py` using Playwright for headless browser automation
2. Scraper navigates to `https://emec.mec.gov.br` and performs CNPJ search in institution lookup form
3. Result page parsed to extract: institution name, credentialing status ("Credenciada" / "Descredenciada" / "Not Found"), and e-MEC link (if found)
4. Scraper returns structured data model (`EMecData`) with fields: credentialed (bool), status_text (str), url (str or None)
5. Error handling includes: timeout after 15 seconds, retry logic (2 attempts), graceful fallback to "Not Found" status if scraping fails
6. Circuit breaker pattern implemented: after 3 consecutive failures, scraper returns cached "Not Found" for 5 minutes before retrying
7. Unit tests use HTML fixtures (`tests/fixtures/emec_credenciada.html`, `emec_descredenciada.html`, `emec_not_found.html`) to validate parsing logic
8. Integration test runs against real e-MEC with known CNPJ (configurable via environment variable for CI skip)

---

## 7. Epic 2: Risk Analysis Engine & Scoring

**Epic Goal**: Build the core business logic by implementing all 8 risk metrics with precise calculation rules, score aggregation, classification decision logic, and LLM-powered justification generation. This epic delivers the Risk Analyzer and Decision Engine agents, producing complete risk assessments ready for PDF output.

### Story 2.1: Implement Regularidade Cadastral Metric (30 points)

**As a** risk analyst,
**I want** the system to score CNPJs based on their cadastral status,
**so that** inactive or problematic registrations are flagged with reduced scores.

#### Acceptance Criteria

1. `RegularidadeMetric` class created in `/app/metrics/regularidade.py` implementing metric interface (`calculate(cnpj_data) -> MetricResult`)
2. Scoring logic: ATIVA = 30 points, SUSPENSA = 10 points, INAPTA = 5 points, BAIXADA/NULA = 0 points
3. `MetricResult` model includes: metric_name, score, max_score, weight, details (dict with situacao_cadastral value)
4. Any status other than ATIVA sets `requires_manual_review=True` flag in result
5. Unit tests cover all 4 status scenarios with expected scores
6. Edge case handling: null/empty situacao_cadastral defaults to 0 points and requires manual review
7. Metric execution completes in <100ms

### Story 2.2: Implement Maturidade, Capital Social, and Natureza Jurídica Metrics

**As a** risk analyst,
**I want** the system to evaluate company maturity, capital, and legal structure,
**so that** established, well-capitalized institutions receive higher risk scores.

#### Acceptance Criteria

1. `MaturidadeMetric` class calculates company age from `data_inicio_atividade` and applies scoring: ≥5 years = 20pts, 3-5y = 15pts, 2-3y = 10pts, 1-2y = 5pts, <1y = 0pts
2. `CapitalSocialMetric` class parses `capital_social` as float and applies scoring: ≥R$ 500k = 15pts, R$ 100-499k = 10pts, R$ 50-99k = 5pts, <R$ 50k = 0pts
3. `NaturezaJuridicaMetric` class scores: S.A. = 10pts, LTDA (capital ≥R$ 100k) = 8pts, LTDA (capital <R$ 100k) = 5pts, EIRELI = 2pts, Other = 0pts
4. All metrics return `MetricResult` with score, max_score, weight, and details (dict with input values)
5. Unit tests cover: typical scenarios for each metric, edge cases (null dates, zero capital, unknown natureza jurídica)
6. Date parsing handles Brazilian format (DD/MM/YYYY) and ISO format (YYYY-MM-DD)
7. All 3 metrics execute in <200ms combined

### Story 2.3: Implement CNAE Educacional and Integridade Cadastral Metrics

**As a** risk analyst,
**I want** the system to verify educational activity classification and data completeness,
**so that** institutions with proper educational CNAEs and complete registrations score higher.

#### Acceptance Criteria

1. `CNAEEducacionalMetric` class checks if `cnae_fiscal_principal` or any `cnae_fiscal_secundaria` entry starts with "85" (educational sector)
2. Scoring logic: Primary CNAE educational = 15pts, Secondary CNAE educational = 10pts, No educational CNAE = 0pts
3. CNPJs with no educational CNAEs set `requires_manual_review=True` flag
4. `IntegridadeCadastralMetric` class checks presence of: razao_social, capital_social, data_inicio_atividade, email, telefone, logradouro, numero, municipio, uf, cep
5. Scoring logic: All 10 fields present = 10pts, 1-2 missing = 5pts, 3+ missing = 0pts
6. Metric results include list of missing fields in details dict
7. Unit tests cover: primary/secondary/no educational CNAE, complete/partial/incomplete data scenarios
8. Both metrics execute in <150ms combined

### Story 2.4: Implement Situações Especiais and e-MEC Validation Metrics

**As a** risk analyst,
**I want** the system to penalize CNPJs in financial distress and reward e-MEC credentialed institutions,
**so that** the risk score reflects legal and regulatory status.

#### Acceptance Criteria

1. `SituacoesEspeciaisMetric` class checks `situacao_especial` field for: "RECUPERACAO JUDICIAL", "RECUPERACAO EXTRAJUDICIAL", "FALENCIA"
2. Scoring logic: Normal (null/empty) = 0pts, Recuperação = -30pts, Falência = -50pts
3. `EMecValidationMetric` class receives `EMecData` from scraper and scores: Credenciada = +10pts, Descredenciada = -20pts, Not Found = 0pts
4. Cursos livres exemption: if CNAE indicates "curso livre" (specific CNAE codes TBD), e-MEC score forced to 0pts (neutral)
5. Metric results include situacao_especial value and e-MEC status in details dict
6. Unit tests cover: normal/recuperação/falência scenarios, credenciada/descredenciada/not found e-MEC statuses, curso livre exemption
7. Both metrics execute in <100ms combined

### Story 2.5: Implement Risk Analyzer Agent with Score Aggregation

**As a** backend developer,
**I want** a Risk Analyzer agent that orchestrates all 8 metrics and calculates total risk score,
**so that** the system produces a single consolidated risk assessment.

#### Acceptance Criteria

1. `RiskAnalyzerAgent` class created in `/app/agents/risk_analyzer.py` using LangGraph node pattern
2. Agent receives `CNPJData` and `EMecData` as input and executes all 8 metric calculations in sequence
3. Total score calculated by summing all metric scores (range: -70 to 100)
4. `RiskAnalysisResult` model includes: total_score, max_possible_score (100), metric_results (list of 8 `MetricResult` objects), requires_manual_review (bool)
5. Manual review flag set to True if any metric sets it OR if total_score < 50
6. Agent execution completes in <1 second for all 8 metrics
7. Unit tests use complete `CNPJData` fixtures to validate score aggregation logic
8. Integration test validates full data flow: CNPJData → 8 metrics → aggregated score

### Story 2.6: Implement Decision Engine with LLM Justification Generation

**As a** risk analyst,
**I want** the system to classify risk scores into decision categories and generate human-readable justifications,
**so that** I can quickly understand and communicate the analysis results.

#### Acceptance Criteria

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

## 8. Epic 3: PDF Report Generation with Branding

**Epic Goal**: Develop professional PDF report generation that transforms risk analysis results into stakeholder-ready documents featuring Principia's branding (logo, colors, typography), complete metric breakdowns, CNPJ data summaries, and LLM justifications, with temporary cloud storage for 24-hour re-download capability.

### Story 3.1: Set Up PDF Generation Framework with ReportLab

**As a** developer,
**I want** a PDF generation module configured with ReportLab and Principia brand assets,
**so that** I can create consistently formatted reports with proper styling.

#### Acceptance Criteria

1. `/app/utils/pdf_generator.py` module created with `PDFReportGenerator` class
2. ReportLab library installed and configured for A4 portrait layout (210mm × 297mm)
3. Principia logo image file loaded from configurable path (environment variable `PRINCIPIA_LOGO_PATH`)
4. Brand color constants defined: PRIMARY_GREEN, WARNING_YELLOW, ATTENTION_ORANGE, DANGER_RED (hex values TBD by design team)
5. Typography configured: Sans-serif (Helvetica) for headers/metrics, serif (Times) for body text
6. PDF metadata set: title, author ("Principia Educação"), creator, subject ("Análise de Risco CNPJ")
7. Unit tests verify: logo image loading, color constant access, basic PDF creation (empty document)
8. Generated PDFs open successfully in Adobe Reader and browser PDF viewers

### Story 3.2: Implement PDF Header and Footer with Branding

**As a** stakeholder,
**I want** every PDF report to display Principia's logo and confidentiality watermark,
**so that** the documents are properly branded and protected.

#### Acceptance Criteria

1. PDF header includes: Principia logo (scaled to 40mm width, left-aligned), document title "Análise de Risco CNPJ" (right-aligned, 18pt bold)
2. Header separated from body by horizontal line (1pt, PRIMARY_GREEN color)
3. PDF footer includes: "CONFIDENCIAL - PRINCIPIA EDUCAÇÃO" watermark (centered, 8pt gray), page number (right-aligned), analysis timestamp (left-aligned, format: "DD/MM/YYYY HH:MM BRT")
4. Footer separated from body by horizontal line (0.5pt, light gray)
5. Header and footer appear on every page with consistent positioning
6. Unit tests verify header/footer presence in multi-page PDFs
7. Visual regression test compares generated PDF against reference screenshot (snapshot testing)

### Story 3.3: Implement Risk Score Summary Section in PDF

**As a** risk analyst,
**I want** the PDF to prominently display the classification result and total risk score,
**so that** I can immediately see the decision outcome.

#### Acceptance Criteria

1. Summary section displays classification badge with color-coded background: "APROVADO" (green), "APROVADO COM RESSALVAS" (yellow), "ATENÇÃO" (orange), "REPROVADO" (red)
2. Badge styling: 50mm width, 15mm height, centered, rounded corners (3mm radius), white text (bold, 14pt)
3. Total risk score displayed below badge: "{score}/100" in large font (36pt bold), centered
4. If `requires_manual_review=True`, display warning icon (⚠) and text: "Requer revisão manual por analista" (red, 10pt)
5. Summary section positioned immediately below header (10mm margin)
6. Unit tests verify badge color matches classification (APROVADO → green, REPROVADO → red)
7. PDF layout tested with all 4 classification levels

### Story 3.4: Implement Metric Breakdown Table in PDF

**As a** risk analyst,
**I want** the PDF to show all 8 metrics with individual scores and weights,
**so that** I can understand how the total score was calculated.

#### Acceptance Criteria

1. Metric table displays 8 rows (one per metric) with columns: Metric Name, Score, Max Score, Weight
2. Table styling: alternating row colors (white, light gray), borders (0.5pt gray), header row (dark gray background, white text, bold)
3. Metrics displayed in order: Regularidade, Maturidade, Capital Social, Natureza Jurídica, CNAE, Integridade, Situações Especiais, e-MEC
4. Negative scores displayed in red text (Situações Especiais, e-MEC if descredenciada)
5. Bonus scores displayed in green text with "+" prefix (e-MEC if credenciada)
6. Table positioned below summary section with 10mm spacing
7. Unit tests verify: correct metric order, score/max score/weight values match `MetricResult` inputs, color formatting for negative/positive scores
8. Table fits on single page without overflow (font size adjusted if necessary)

### Story 3.5: Implement CNPJ Data Summary Section in PDF

**As a** risk analyst,
**I want** the PDF to include complete CNPJ registration data,
**so that** I have all relevant information for decision-making and record-keeping.

#### Acceptance Criteria

1. Data summary section displays: Razão Social, CNPJ (formatted: XX.XXX.XXX/XXXX-XX), Situação Cadastral, Capital Social (formatted: R$ X.XXX.XXX,XX), Data de Início de Atividade (formatted: DD/MM/YYYY), Natureza Jurídica
2. Address displayed: Logradouro, Número, Município, UF, CEP (formatted: XXXXX-XXX)
3. Contact information displayed: Email, Telefone (formatted if available)
4. CNAE information: CNAE Principal (code + description), CNAEs Secundários (list of codes)
5. Situação Especial displayed (if present) with warning formatting (red text, bold)
6. Section positioned below metric table with 10mm spacing
7. Unit tests verify: field formatting (CNPJ, Capital Social, dates), handling of missing fields (display "N/A"), UTF-8 encoding for Portuguese characters (razão social)
8. Long text fields (razão social, logradouro) wrap correctly within margins

### Story 3.6: Implement Justification and e-MEC Validation Sections in PDF

**As a** risk analyst,
**I want** the PDF to include the LLM-generated justification and e-MEC validation details,
**so that** I can communicate the analysis rationale to stakeholders.

#### Acceptance Criteria

1. Justification section displays: Section header "Justificativa da Análise" (12pt bold), justification text (10pt, justified alignment, 1.5 line spacing)
2. Justification text limited to 5 lines maximum (truncate with "..." if longer)
3. e-MEC validation section displays: Section header "Validação e-MEC" (12pt bold), status ("Credenciada" / "Descredenciada" / "Não encontrada"), e-MEC link (if available, blue underlined hyperlink)
4. If curso livre exemption applied, display note: "Instituição isenta de validação e-MEC (curso livre)"
5. Sections positioned below CNPJ data summary with 10mm spacing between sections
6. Unit tests verify: justification text rendering with Portuguese characters, e-MEC status display, hyperlink functionality, curso livre note display
7. Disclaimer text included at bottom: "Esta análise é automatizada e serve como ferramenta de apoio. Decisões finais devem considerar avaliação humana." (8pt italic, gray)

### Story 3.7: Implement PDF Storage, Download, and Cleanup

**As a** risk analyst,
**I want** generated PDFs stored temporarily for 24 hours,
**so that** I can re-download reports without re-running analyses.

#### Acceptance Criteria

1. PDF generator saves files to cloud storage (S3-compatible service) with filename pattern: `analise-{cnpj}-{YYYYMMDD-HHMMSS}.pdf`
2. Storage configuration uses environment variables: `S3_BUCKET_NAME`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_REGION`
3. API endpoint `GET /reports/{report_id}` returns PDF file with appropriate headers: `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="{filename}"`
4. Database record created in `analysis_reports` table: report_id (UUID), cnpj (masked in DB), s3_key, created_at, expires_at (created_at + 24h)
5. Background job (scheduled task) deletes expired PDFs from S3 daily at midnight BRT
6. Error handling: if S3 upload fails, return generated PDF directly in HTTP response (no storage)
7. Unit tests verify: filename pattern generation, S3 upload with mocked boto3 client, expiration date calculation
8. Integration test: upload PDF to S3, download via API endpoint, verify file integrity

---

## 9. Epic 4: Web Interface & User Experience

**Epic Goal**: Deliver a responsive web interface that enables Principia analysts to efficiently perform CNPJ analyses by providing a simple input form, real-time progress tracking, comprehensive results display with PDF download, and a history of recent analyses for quick re-access.

### Story 4.1: Create CNPJ Input Form with Validation

**As a** risk analyst,
**I want** a web form to enter CNPJs with automatic formatting and validation,
**so that** I can quickly initiate analyses without errors.

#### Acceptance Criteria

1. Homepage (`/`) displays centered form with: CNPJ input field (text input, large font), "Analisar CNPJ" primary button (green background, white text)
2. Input field auto-formats CNPJ as user types: XX.XXX.XXX/XXXX-XX (adds dots, slashes, dashes)
3. Client-side validation: input must be exactly 14 digits (ignoring formatting), displays error message "CNPJ inválido" below field if invalid
4. Submit button disabled until valid CNPJ entered (gray background when disabled)
5. Form submission triggers API call to `POST /api/analyze` with CNPJ in request body: `{"cnpj": "12345678000195"}`
6. Loading state: button shows spinner and text "Analisando..." while API call in progress
7. Error handling: if API returns 404 (CNPJ not found), display error message "CNPJ não encontrado na base de dados"
8. Keyboard accessibility: Enter key submits form, Tab key navigates between input and button

### Story 4.2: Implement Real-Time Progress Tracking UI

**As a** risk analyst,
**I want** to see real-time progress during analysis,
**so that** I know the system is working and can estimate completion time.

#### Acceptance Criteria

1. Progress component displays 3 stages with icons: "Coletando dados" (📡), "Analisando riscos" (🔍), "Gerando relatório" (📄)
2. Current stage highlighted with PRIMARY_GREEN color and animated pulse effect
3. Completed stages show checkmark icon (✓) in green
4. Pending stages show grayed-out icons
5. Progress component positioned below form during analysis
6. Backend API endpoint `GET /api/analyze/{analysis_id}/status` returns: `{"stage": "data_collection|risk_analysis|report_generation", "status": "in_progress|completed", "progress_percentage": 0-100}`
7. Frontend polls status endpoint every 2 seconds until status="completed"
8. Estimated time remaining displayed: "Tempo estimado: ~15 segundos" (calculated from average completion times)

### Story 4.3: Create Results Display Screen with Classification and Metrics

**As a** risk analyst,
**I want** to see comprehensive analysis results on screen,
**so that** I can review the decision and supporting metrics before downloading PDF.

#### Acceptance Criteria

1. Results screen displays: Classification badge (large, centered, color-coded), total risk score ("{score}/100" in 36pt), "Baixar PDF Completo" button (primary CTA)
2. If `requires_manual_review=True`, display warning banner: "⚠ Esta análise requer revisão manual por analista" (orange background)
3. Collapsible metric breakdown table (initially collapsed): 8 metrics with columns (Metric Name, Score, Weight), expand/collapse button ("Ver detalhes dos critérios")
4. Justification section: "Justificativa" header, justification text (readable font, 1.5 line spacing)
5. CNPJ data summary: Razão Social, CNPJ (formatted), Situação Cadastral, Capital Social (formatted)
6. "Nova Análise" button at bottom (secondary button, resets to input form)
7. Results screen responsive: desktop (2-column layout for metrics/data), mobile (single column, stacked sections)
8. Animations: fade-in for classification badge, slide-up for metric table on expand

### Story 4.4: Implement PDF Download Functionality

**As a** risk analyst,
**I want** to download the complete PDF report,
**so that** I can share it with stakeholders and maintain records.

#### Acceptance Criteria

1. "Baixar PDF Completo" button triggers download of PDF file from `GET /api/reports/{report_id}`
2. Downloaded filename: `analise-{cnpj}-{YYYYMMDD}.pdf` (e.g., `analise-12345678000195-20251017.pdf`)
3. Button shows loading state during download: spinner + "Baixando..." text
4. Success feedback: browser initiates file download, button shows checkmark (✓) for 2 seconds
5. Error handling: if download fails (network error, expired report), display error toast: "Erro ao baixar PDF. Tente novamente."
6. Download button remains accessible after initial download (allows re-download)
7. Mobile optimization: download button full-width on mobile devices
8. Accessibility: button includes aria-label="Baixar relatório PDF completo"

### Story 4.5: Implement Recent Analyses History Sidebar

**As a** risk analyst,
**I want** to view my recent CNPJ analyses,
**so that** I can quickly re-access previous results without re-running analyses.

#### Acceptance Criteria

1. History sidebar positioned on right side of screen (collapsed by default on mobile)
2. Toggle button (hamburger icon) opens/closes sidebar with slide-in animation
3. Sidebar displays last 50 analyses: CNPJ (formatted, partially masked: XX.XXX.XXX/****-**), timestamp (relative: "5 min atrás", "2 horas atrás"), classification badge (small, color-coded)
4. Click on history item navigates to results screen for that analysis (loads from backend: `GET /api/analyses/{analysis_id}`)
5. History persists across page refreshes (fetched from backend: `GET /api/analyses/history`)
6. If no history, display: "Nenhuma análise recente" placeholder
7. History items sorted by timestamp (most recent first)
8. Keyboard accessibility: arrow keys navigate history list, Enter key selects item

### Story 4.6: Implement Authentication and User Session Management

**As a** Principia administrator,
**I want** the web interface to require authentication,
**so that** only authorized analysts can access CNPJ analysis functionality.

#### Acceptance Criteria

1. Login page (`/login`) displays: Email input, Password input, "Entrar" button, Principia logo
2. Authentication uses JWT tokens: `POST /api/auth/login` returns `{"access_token": "...", "expires_in": 3600}`
3. JWT token stored in httpOnly cookie for security
4. Protected routes (`/`, `/analysis/*`) redirect to `/login` if no valid token present
5. Logout button in header: clears JWT cookie and redirects to login page
6. Token refresh: if token expires during session, automatically refresh using `POST /api/auth/refresh` (returns new token)
7. Error handling: invalid credentials display "Email ou senha incorretos" message
8. Password field uses type="password" with show/hide toggle button

### Story 4.7: Add Error Handling and User Feedback Throughout Interface

**As a** risk analyst,
**I want** clear error messages and loading states throughout the interface,
**so that** I understand what's happening and can recover from errors.

#### Acceptance Criteria

1. Toast notification component implemented for error/success messages (auto-dismiss after 5 seconds, dismissible with X button)
2. API error handling: 400 (invalid CNPJ) → "CNPJ inválido", 404 (not found) → "CNPJ não encontrado", 429 (rate limit) → "Limite de requisições atingido. Aguarde 1 minuto.", 500 (server error) → "Erro no servidor. Tente novamente."
3. Network error handling: offline/timeout → "Sem conexão com o servidor. Verifique sua internet."
4. Loading skeletons displayed while fetching data (results screen, history sidebar)
5. Empty states: no history → placeholder message, no results → "Nenhum resultado disponível"
6. Form validation errors displayed inline below input fields (red text, small font)
7. Retry button for failed operations: "Tentar novamente" (appears after error toast)
8. Accessibility: error messages announced by screen readers (aria-live="polite")

### Story 4.8: Optimize Frontend Performance and Mobile Responsiveness

**As a** mobile user,
**I want** the web interface to load quickly and work smoothly on my phone,
**so that** I can perform analyses on the go.

#### Acceptance Criteria

1. Initial page load (homepage) completes in <2 seconds on 3G connection (Lighthouse Performance score ≥90)
2. React Query (TanStack Query) implemented for API calls with caching (5-minute cache for analysis results)
3. Images optimized: Principia logo served as WebP format with PNG fallback, lazy loading for non-critical images
4. Mobile responsive breakpoints: 320px (small mobile), 768px (tablet), 1024px (desktop)
5. Mobile optimizations: sidebar converts to full-screen modal, buttons full-width, font sizes adjusted (minimum 16px for inputs to prevent zoom on iOS)
6. Touch targets minimum 44×44px for all interactive elements (WCAG 2.1 guideline)
7. PWA capabilities: service worker caches static assets, app installable on mobile home screen, offline fallback page
8. Performance monitoring: Web Vitals tracked (LCP <2.5s, FID <100ms, CLS <0.1)

---

## 10. Checklist Results Report

**Validation Date:** 2025-10-17
**Validated By:** Sarah (Product Owner)
**Validation Status:** ✅ **APROVAÇÃO CONDICIONAL** (88% de prontidão)

### Resumo Executivo

O PRD foi validado usando o PO Master Checklist e atingiu **88% de aprovação** com **0 problemas bloqueadores críticos**. O documento está **APROVADO PARA DESENVOLVIMENTO** após a conclusão de 2 ações obrigatórias.

**Resultado:** 85 de 96 itens avaliados foram aprovados (24 itens pulados por serem específicos de projetos brownfield)

### Status por Categoria

| Categoria | Status | Taxa Aprovação | Notas |
|-----------|--------|----------------|-------|
| 1. Project Setup & Initialization | ✅ PASS | 100% (5/5) | Excelente setup de fundação |
| 2. Infrastructure & Deployment | ✅ PASS | 95% (19/20) | Muito bom |
| 3. External Dependencies | ⚠️ PARCIAL | 75% (9/12) | Precisa mocks da API CNPJ |
| 4. UI/UX Considerations | ✅ PASS | 100% (15/15) | Specs UI excepcionais |
| 5. User/Agent Responsibility | ✅ PASS | 100% (8/8) | Ownership claro |
| 6. Feature Sequencing | ✅ PASS | 90% (14/16) | Pequeno ajuste em endpoints |
| 7. Risk Management (Brownfield) | N/A | - | Pulado (greenfield) |
| 8. MVP Scope Alignment | ✅ PASS | 100% (9/9) | Alinhamento perfeito com Brief |
| 9. Documentation & Handoff | ⚠️ PARCIAL | 60% (6/10) | Docs de integração necessários |
| 10. Post-MVP Considerations | ✅ PASS | 100% (8/8) | Bem planejado |

### Ações Obrigatórias (Completadas)

✅ **Story 1.3 adicionada:** Criar 10 fixtures JSON da API CNPJ para desenvolvimento offline (CRÍTICO)
✅ **Story 1.4 adicionada:** Documentar especificações dos 7 endpoints REST de API (CRÍTICO)

### Recomendações de Qualidade (Completadas)

✅ **Story 1.5 adicionada:** Adicionar documentação OpenAPI/Swagger automática
✅ **Story 1.6 adicionada:** Criar documento de coding standards

### Principais Riscos Identificados

1. **🔴 MITIGADO:** Dependência da API CNPJ sem fallback → Story 1.3 resolve com fixtures JSON
2. **🟡 MITIGADO:** Endpoints de API implícitos → Story 1.4 resolve com documentação explícita
3. **🟢 BAIXO:** Thresholds de Capital Social não validados → Pode rodar em paralelo ao desenvolvimento

### Mudanças Realizadas no PRD v1.1

- ➕ Adicionadas 4 novas stories ao Epic 1 (Stories 1.3-1.6)
- 📝 Epic 1 Goal atualizado para refletir novas responsabilidades
- 📊 Total de stories no Epic 1: 8 (anteriormente 4)
- ⏱️ Impacto no timeline: +3 dias no planejamento do Epic 1

### Decisão Final

**✅ APROVADO PARA DESENVOLVIMENTO**

Com as correções implementadas (Stories 1.3-1.6), o PRD está pronto para a fase de arquitetura. Nível de confiança: **ALTO (92%)**

---

## 11. Next Steps

### 11.1 UX Expert Prompt

"Please review this PRD (docs/prd.md) and create detailed UI/UX specifications including wireframes, user flows, and design system guidelines for the CNPJ Analyzer web interface, focusing on the analysis workflow and PDF report layout with Principia branding."

### 11.2 Architect Prompt

"Please review this PRD (docs/prd.md) and the Project Brief (docs/brief.md) to create a comprehensive technical architecture document covering: system architecture diagram, API specifications, database schema, AI agent workflow (LangGraph implementation), PDF generation pipeline, deployment architecture, and testing strategy for the CNPJ Analyzer IES MVP."

---

**End of PRD**