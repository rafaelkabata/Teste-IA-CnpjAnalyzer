# 6. Epic 1: Foundation & Core Data Collection

**Epic Goal**: Establish the technical foundation by setting up backend/frontend repositories, CI/CD pipelines, core dependencies, API endpoint specifications, comprehensive testing fixtures, and development guidelines. Implement the Data Collector agent to reliably fetch and structure CNPJ data from API CNPJ. This epic delivers a working health check endpoint, fully documented API contracts, offline development capabilities via fixtures, and basic CNPJ data retrieval functionality, validating infrastructure and external API integration.

**Stories Added from PO Validation:**
- Story 1.3 (CRITICAL): JSON Fixtures for offline development
- Story 1.4 (CRITICAL): REST API Endpoint documentation
- Story 1.5 (RECOMMENDED): OpenAPI/Swagger documentation
- Story 1.6 (RECOMMENDED): Coding standards document

## Story 1.1: Initialize Backend Repository with FastAPI and Core Dependencies

**As a** developer,
**I want** a properly configured Python backend repository with FastAPI, LangGraph, and testing frameworks,
**so that** I can start building the CNPJ analysis API on a solid foundation with CI/CD.

### Acceptance Criteria

1. Backend repository (`cnpj-analyzer-backend`) created with Python 3.11+ configuration (pyproject.toml with Poetry or requirements.txt)
2. FastAPI application initialized with health check endpoint (`GET /health`) returning `{"status": "ok", "version": "1.0.0"}`
3. Project structure follows modular architecture: `/app/agents`, `/app/api`, `/app/models`, `/app/utils`, `/tests`
4. Core dependencies installed: FastAPI, LangGraph, LangChain, httpx, pydantic, pytest, pytest-cov
5. GitHub Actions CI pipeline configured to run `pytest` on every PR with minimum 70% coverage requirement
6. Environment variable management set up (`.env.example` file with API_CNPJ_URL, LLM_API_KEY placeholders)
7. README.md includes setup instructions (install dependencies, run locally, run tests)
8. Health check endpoint passes in local development (`uvicorn app.main:app --reload`)

## Story 1.2: Initialize Frontend Repository with Next.js and UI Framework

**As a** developer,
**I want** a Next.js 14+ frontend repository with TypeScript, Shadcn/ui, and responsive layout,
**so that** I can build the user interface for CNPJ analysis with modern React patterns.

### Acceptance Criteria

1. Frontend repository (`cnpj-analyzer-frontend`) created with Next.js 14+ using App Router and TypeScript
2. Shadcn/ui and TailwindCSS configured for component library and styling
3. Basic layout component created with Principia logo placeholder in header and responsive navigation
4. Environment variable management set up (`.env.local.example` with NEXT_PUBLIC_API_URL placeholder)
5. ESLint and Prettier configured for code quality and formatting
6. GitHub Actions CI pipeline configured to run `npm run lint` and `npm run build` on every PR
7. Homepage route (`/`) renders with placeholder text "CNPJ Analyzer - Coming Soon" and Principia logo
8. Application runs locally (`npm run dev`) and builds successfully (`npm run build`)

## Story 1.3: Create API CNPJ JSON Fixtures for Offline Development

**As a** developer,
**I want** comprehensive JSON fixtures representing various API CNPJ response scenarios,
**so that** I can develop and test the system offline without depending on external API availability.

### Acceptance Criteria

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

### Priority

**CRITICAL** - Blocker identified in PO validation report. Must be completed before Epic 1 development begins.

## Story 1.4: Design and Document REST API Endpoints

**As a** frontend developer,
**I want** clear specifications for all backend API endpoints,
**so that** I can integrate the frontend with confidence and without ambiguity.

### Acceptance Criteria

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

### Priority

**CRITICAL** - Blocker identified in PO validation report. Required before Epic 4 (frontend) development.

## Story 1.5: Add OpenAPI/Swagger Documentation Generation

**As a** developer or API consumer,
**I want** interactive API documentation automatically generated from code,
**so that** I can explore and test endpoints without reading static docs.

### Acceptance Criteria

1. Install and configure `fastapi.openapi` (built-in) or `fastapi-swagger-ui` library
2. OpenAPI schema automatically generated from FastAPI route definitions and Pydantic models
3. Swagger UI accessible at `/docs` endpoint showing all API endpoints
4. ReDoc alternative documentation accessible at `/redoc` endpoint
5. All endpoints include descriptions, request/response schemas, and example payloads
6. Authentication scheme documented in OpenAPI spec (JWT Bearer token)
7. Example requests/responses populated for all 7 main endpoints
8. OpenAPI spec exportable as JSON at `/openapi.json` for external tools
9. README.md updated with link to Swagger UI documentation

### Priority

**RECOMMENDED** - Quality improvement identified in PO validation report. Should be completed during Epic 1.

## Story 1.6: Create Coding Standards and Development Guidelines

**As a** developer,
**I want** clear coding standards and development guidelines documented,
**so that** the codebase remains consistent and maintainable as the project grows.

### Acceptance Criteria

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

### Priority

**RECOMMENDED** - Quality improvement identified in PO validation report. Should be completed during Epic 1.

## Story 1.7: Implement Data Collector Agent for API CNPJ Integration

**As a** backend developer,
**I want** a Data Collector agent that fetches complete CNPJ data from API CNPJ,
**so that** the system has structured input data for risk analysis.

### Acceptance Criteria

1. `DataCollectorAgent` class created in `/app/agents/data_collector.py` using LangGraph node pattern
2. HTTP client module (`/app/utils/api_client.py`) implements GET request to `https://open.cnpja.com/office/{cnpj}` with timeout (10s) and retry logic (3 attempts with exponential backoff)
3. CNPJ validation function rejects invalid formats (must be exactly 14 digits, optionally formatted with dots/slashes/dashes)
4. API response parsed into Pydantic model (`CNPJData`) with fields: razao_social, cnpj, situacao_cadastral, capital_social, data_inicio_atividade, cnae_fiscal_principal, cnae_fiscal_secundaria (list), email, telefone, logradouro, numero, municipio, uf, cep, situacao_especial
5. Error handling for API failures (404 = CNPJ not found, 429 = rate limited, 500 = server error) returns structured error response
6. Unit tests cover: valid CNPJ parsing, invalid CNPJ rejection, successful API response parsing, API error scenarios (mocked responses)
7. Integration test uses JSON fixture (`tests/fixtures/cnpj_valid_response.json`) to validate full data flow
8. Agent execution completes in <5 seconds for successful API response

## Story 1.8: Implement e-MEC Scraper for Educational Validation

**As a** backend developer,
**I want** a web scraper that searches e-MEC by CNPJ and extracts credentialing status,
**so that** the risk analyzer can validate educational institution credentials.

### Acceptance Criteria

1. `EMecScraperAgent` class created in `/app/agents/emec_scraper.py` using Playwright for headless browser automation
2. Scraper navigates to `https://emec.mec.gov.br` and performs CNPJ search in institution lookup form
3. Result page parsed to extract: institution name, credentialing status ("Credenciada" / "Descredenciada" / "Not Found"), and e-MEC link (if found)
4. Scraper returns structured data model (`EMecData`) with fields: credentialed (bool), status_text (str), url (str or None)
5. Error handling includes: timeout after 15 seconds, retry logic (2 attempts), graceful fallback to "Not Found" status if scraping fails
6. Circuit breaker pattern implemented: after 3 consecutive failures, scraper returns cached "Not Found" for 5 minutes before retrying
7. Unit tests use HTML fixtures (`tests/fixtures/emec_credenciada.html`, `emec_descredenciada.html`, `emec_not_found.html`) to validate parsing logic
8. Integration test runs against real e-MEC with known CNPJ (configurable via environment variable for CI skip)

---
