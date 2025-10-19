# 4. Technical Assumptions

## 4.1 Repository Structure

**Multi-repo approach** with two independent repositories:

1. **cnpj-analyzer-backend**: Python FastAPI backend with AI agents, API integration, and PDF generation
2. **cnpj-analyzer-frontend**: Next.js 14+ frontend with TypeScript

**Rationale**: Separation enables independent deployment cycles (backend may need hotfixes for API changes without frontend redeployment), different tech stacks (Python vs JavaScript), and clearer team ownership if Principia scales engineering team.

## 4.2 Service Architecture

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

## 4.3 Testing Requirements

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

## 4.4 Additional Technical Assumptions and Requests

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
