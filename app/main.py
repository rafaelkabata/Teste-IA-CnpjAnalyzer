"""
CNPJ Analyzer IES - FastAPI Application
Main entry point for the backend API
"""
# Force reload after metric fixes
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import structlog

from app.config import settings
from app.exceptions import (
    InvalidCNPJError,
    ExternalAPIError,
    RateLimitError,
    CircuitBreakerOpenError,
    CNPJAnalyzerError
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Create FastAPI app with enhanced OpenAPI configuration
app = FastAPI(
    title="CNPJ Analyzer IES API",
    description="""
## CNPJ Analyzer for Educational Institutions (IES)

Automated analysis system that evaluates Brazilian company registrations (CNPJs) for educational institutions using multi-agent AI architecture.

### Key Features
- **Asynchronous Analysis**: Submit CNPJ and poll for results (~30 seconds)
- **8 Risk Metrics**: Comprehensive evaluation (cadastral status, registration time, share capital, legal nature, CNAE match, e-MEC credentials, contact quality, special situations)
- **4 Classification Levels**: APROVADO (85-100), APROVADO COM RESSALVAS (70-84), ATENÇÃO (50-69), REPROVADO (0-49)
- **AI-Powered Decisions**: LLM-generated justifications using Claude Haiku / GPT-4-mini
- **PDF Reports**: Auto-generated reports with 24h retention
- **External APIs**: Integrates with API CNPJ (open.cnpja.com) and e-MEC web scraping

### Authentication
All endpoints (except `/health`) require JWT Bearer token authentication.

```bash
Authorization: Bearer <access_token>
```

### Rate Limits
- `/api/analyze`: 10 requests/minute
- Other endpoints: 60 requests/minute

### Quick Start
1. Login: `POST /api/auth/login` → get `access_token`
2. Analyze: `POST /api/analyze` → get `analysis_id`
3. Poll: `GET /api/analyze/{analysis_id}/status` → check progress
4. Results: `GET /api/analyses/{analysis_id}` → get full analysis
5. Download: `GET /api/reports/{report_id}` → download PDF

### Documentation
- **Swagger UI**: [/docs](/docs)
- **ReDoc**: [/redoc](/redoc)
- **Full API Spec**: See `docs/api-specification.md` in repository

### Support
- **GitHub**: [github.com/rafaelkabata/Teste-IA-CnpjAnalyzer](https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer)
- **Email**: rafael.kabata@example.com
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {
            "name": "analyze",
            "description": "Initiate and poll CNPJ analysis operations",
        },
        {
            "name": "analyses",
            "description": "Retrieve analysis results and history",
        },
        {
            "name": "reports",
            "description": "Download PDF reports for completed analyses",
        },
        {
            "name": "auth",
            "description": "User authentication and token management",
        },
        {
            "name": "health",
            "description": "Service health and status checks",
        },
    ],
    contact={
        "name": "Principia Dev Team",
        "email": "dev@principia.com.br",
    },
    license_info={
        "name": "Proprietary",
        "url": "https://principia.com.br/license",
    },
)

# Initialize Sentry (Error Tracking)
from app.observability import init_sentry, MetricsMiddleware

init_sentry()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add Metrics Middleware
app.add_middleware(MetricsMiddleware)


# Global Exception Handlers
@app.exception_handler(InvalidCNPJError)
async def invalid_cnpj_exception_handler(request: Request, exc: InvalidCNPJError):
    """Handle CNPJ validation errors"""
    logger.warning("invalid_cnpj_error", path=request.url.path, error=str(exc))
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": "INVALID_CNPJ",
                "message": str(exc),
                "details": {
                    "expected_format": "14 dígitos numéricos (ex: 12.345.678/0001-95 ou 12345678000195)"
                },
            }
        },
    )


@app.exception_handler(ExternalAPIError)
async def external_api_exception_handler(request: Request, exc: ExternalAPIError):
    """Handle external API errors"""
    logger.error(
        "external_api_error",
        path=request.url.path,
        api_name=exc.api_name,
        status_code=exc.status_code,
        error=str(exc)
    )

    # CNPJ not found (404)
    if exc.status_code == 404:
        return JSONResponse(
            status_code=404,
            content={
                "error": {
                    "code": "CNPJ_NOT_FOUND",
                    "message": str(exc),
                    "details": {
                        "api_name": exc.api_name,
                        "suggestion": "Verifique se o CNPJ está correto e se a empresa está ativa na Receita Federal."
                    },
                }
            },
        )

    # Generic API error
    return JSONResponse(
        status_code=502,
        content={
            "error": {
                "code": "EXTERNAL_API_ERROR",
                "message": f"Erro ao consultar API externa: {str(exc)}",
                "details": {
                    "api_name": exc.api_name,
                    "status_code": exc.status_code,
                    "suggestion": "Tente novamente em alguns instantes. Se o problema persistir, entre em contato com o suporte."
                },
            }
        },
    )


@app.exception_handler(RateLimitError)
async def rate_limit_exception_handler(request: Request, exc: RateLimitError):
    """Handle rate limit errors"""
    logger.warning("rate_limit_error", path=request.url.path, retry_after=exc.retry_after)
    return JSONResponse(
        status_code=429,
        content={
            "error": {
                "code": "RATE_LIMIT_EXCEEDED",
                "message": "Limite de requisições excedido.",
                "details": {
                    "retry_after_seconds": exc.retry_after,
                    "suggestion": f"Aguarde {exc.retry_after} segundos antes de tentar novamente."
                },
            }
        },
    )


@app.exception_handler(CircuitBreakerOpenError)
async def circuit_breaker_exception_handler(request: Request, exc: CircuitBreakerOpenError):
    """Handle circuit breaker open errors"""
    logger.warning("circuit_breaker_open", path=request.url.path, reset_timeout=exc.reset_timeout)
    return JSONResponse(
        status_code=503,
        content={
            "error": {
                "code": "SERVICE_UNAVAILABLE",
                "message": "Serviço temporariamente indisponível devido a falhas repetidas.",
                "details": {
                    "reset_timeout_seconds": exc.reset_timeout,
                    "suggestion": f"O serviço será reativado automaticamente em {exc.reset_timeout} segundos. Tente novamente depois."
                },
            }
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors (Pydantic)"""
    logger.warning("validation_error", path=request.url.path, errors=exc.errors())

    # Format validation errors in a user-friendly way
    errors_detail = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        errors_detail.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Erro de validação nos dados enviados.",
                "details": {
                    "errors": errors_detail,
                    "suggestion": "Verifique se todos os campos obrigatórios estão preenchidos corretamente."
                },
            }
        },
    )


@app.exception_handler(CNPJAnalyzerError)
async def cnpj_analyzer_exception_handler(request: Request, exc: CNPJAnalyzerError):
    """Handle generic CNPJ Analyzer errors"""
    logger.error("cnpj_analyzer_error", path=request.url.path, error=str(exc))
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": str(exc),
                "details": {
                    "suggestion": "Entre em contato com o suporte técnico se o problema persistir."
                },
            }
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle all uncaught exceptions"""
    logger.error(
        "unhandled_exception",
        path=request.url.path,
        error_type=type(exc).__name__,
        error=str(exc),
        exc_info=True
    )
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Erro interno do servidor.",
                "details": {
                    "error_type": type(exc).__name__,
                    "suggestion": "Entre em contato com o suporte técnico."
                },
            }
        },
    )


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("application_startup", environment=settings.ENVIRONMENT)


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("application_shutdown")


@app.get(
    "/health",
    tags=["health"],
    summary="Health Check",
    description="Returns the health status of the API and all external dependencies",
    responses={
        200: {
            "description": "Service is healthy",
            "content": {
                "application/json": {
                    "example": {
                        "status": "ok",
                        "version": "1.0.0",
                        "environment": "development",
                    }
                }
            }
        },
        503: {
            "description": "Service is degraded or unavailable",
            "content": {
                "application/json": {
                    "example": {
                        "status": "degraded",
                        "version": "1.0.0",
                        "environment": "production",
                    }
                }
            }
        }
    }
)
async def health_check():
    """
    Health check endpoint - does not require authentication.

    Returns:
    - **status**: "ok" if all services are operational
    - **version**: API version
    - **environment**: Current environment (development/production)
    """
    return JSONResponse(
        status_code=200,
        content={
            "status": "ok",
            "version": "1.0.0",
            "environment": settings.ENVIRONMENT,
        }
    )


@app.get(
    "/",
    tags=["health"],
    summary="API Root",
    description="Returns API information and links to documentation"
)
async def root():
    """
    Root endpoint - provides API information and navigation links.

    Returns links to:
    - **docs**: Swagger UI documentation
    - **redoc**: ReDoc alternative documentation
    - **health**: Health check endpoint
    """
    return {
        "message": "CNPJ Analyzer IES API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
        "repository": "https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer",
    }


# Import and include routers
from app.api.routes import analyze, analyses, health

app.include_router(analyze.router, prefix="/api")
app.include_router(analyses.router, prefix="/api")
app.include_router(health.router, prefix="/api")

# TODO: Add auth and reports routers
# from app.api.routes import auth, reports
# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
# app.include_router(reports.router, prefix="/api/reports", tags=["reports"])
