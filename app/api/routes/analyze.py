"""
/api/analyze endpoints
Initiate and poll CNPJ analysis
"""
import uuid
import structlog
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.models.schemas import AnalyzeRequest, AnalyzeResponse, AnalysisStatusResponse
from app.orchestrator import AnalysisOrchestrator
from app.utils.validators import sanitize_cnpj, validate_cnpj, validate_cnpj_with_details
from app.exceptions import InvalidCNPJError, ExternalAPIError, RateLimitError, CircuitBreakerOpenError, AnalysisTimeoutError

logger = structlog.get_logger()

router = APIRouter()

# In-memory storage (replace with database in production)
_analyses = {}


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    status_code=202,
    tags=["analyze"],
    summary="Initiate CNPJ Analysis",
    description="Starts asynchronous CNPJ analysis and returns analysis ID for polling",
)
async def initiate_analysis(request: AnalyzeRequest):
    """
    Initiate asynchronous CNPJ analysis.

    Returns immediately with analysis_id.
    Use GET /api/analyze/{analysis_id}/status to poll progress.
    """
    # Validate CNPJ with detailed error messages
    is_valid, error_message = validate_cnpj_with_details(request.cnpj)

    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail={
                "error": {
                    "code": "INVALID_CNPJ",
                    "message": error_message,
                    "details": {
                        "provided_cnpj": request.cnpj,
                        "expected_format": "14 dígitos numéricos (ex: 12.345.678/0001-95 ou 12345678000195)"
                    },
                }
            },
        )

    # Sanitize after validation
    cnpj = sanitize_cnpj(request.cnpj)

    # Generate analysis ID
    analysis_id = str(uuid.uuid4())

    # Start analysis asynchronously (simplified - use background tasks in production)
    try:
        orchestrator = AnalysisOrchestrator()
        result = await orchestrator.analyze(cnpj)

        # Store result
        _analyses[analysis_id] = {
            **result,
            "analysis_id": analysis_id,
            "status": "COMPLETED",
        }

    except InvalidCNPJError as e:
        logger.warning(
            "invalid_cnpj_error",
            cnpj=request.cnpj,
            error=str(e),
            analysis_id=analysis_id
        )
        raise HTTPException(
            status_code=400,
            detail={
                "error": {
                    "code": "INVALID_CNPJ",
                    "message": str(e),
                    "details": {
                        "provided_cnpj": request.cnpj,
                        "expected_format": "14 dígitos numéricos"
                    },
                }
            },
        )
    except ExternalAPIError as e:
        # Check if it's a 404 (CNPJ not found)
        if e.status_code == 404:
            logger.info(
                "cnpj_not_found",
                cnpj=cnpj,
                analysis_id=analysis_id,
                api_name=e.api_name
            )
            raise HTTPException(
                status_code=404,
                detail={
                    "error": {
                        "code": "CNPJ_NOT_FOUND",
                        "message": f"CNPJ {cnpj} não encontrado na base de dados da Receita Federal.",
                        "details": {
                            "cnpj": cnpj,
                            "suggestion": "Verifique se o CNPJ está correto e se a empresa está ativa."
                        },
                    }
                },
            )
        # Generic API error
        logger.error(
            "external_api_error",
            cnpj=cnpj,
            analysis_id=analysis_id,
            api_name=e.api_name,
            status_code=e.status_code,
            error=str(e)
        )
        raise HTTPException(
            status_code=502,
            detail={
                "error": {
                    "code": "EXTERNAL_API_ERROR",
                    "message": f"Erro ao buscar dados: {str(e)}",
                    "details": {
                        "api_name": e.api_name,
                        "status_code": e.status_code,
                        "suggestion": "Tente novamente em alguns instantes. Se o erro persistir, entre em contato com o suporte."
                    },
                }
            },
        )
    except RateLimitError as e:
        from fastapi.responses import JSONResponse

        return JSONResponse(
            status_code=429,
            content={
                "error": {
                    "code": "RATE_LIMIT_EXCEEDED",
                    "message": "Limite de requisições excedido.",
                    "details": {
                        "retry_after_seconds": e.retry_after,
                        "suggestion": f"Aguarde {e.retry_after} segundos antes de tentar novamente."
                    },
                }
            },
            headers={
                "Retry-After": str(e.retry_after or 60)
            }
        )
    except CircuitBreakerOpenError as e:
        raise HTTPException(
            status_code=503,
            detail={
                "error": {
                    "code": "SERVICE_UNAVAILABLE",
                    "message": "Serviço temporariamente indisponível devido a problemas na API externa.",
                    "details": {
                        "reset_timeout_seconds": e.reset_timeout,
                        "suggestion": f"O serviço voltará automaticamente em {e.reset_timeout} segundos. Por favor, aguarde."
                    },
                }
            },
        )
    except AnalysisTimeoutError as e:
        raise HTTPException(
            status_code=504,
            detail={
                "error": {
                    "code": "TIMEOUT",
                    "message": "Tempo de análise excedido.",
                    "details": {
                        "suggestion": "A análise demorou mais tempo que o esperado. Por favor, tente novamente."
                    },
                }
            },
        )
    except Exception as e:
        # Catch-all for unexpected errors with detailed logging
        logger.error(
            "unexpected_error",
            cnpj=cnpj,
            analysis_id=analysis_id,
            error_type=type(e).__name__,
            error_message=str(e),
            exc_info=True  # Logs full stack trace
        )
        raise HTTPException(
            status_code=500,
            detail={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "Erro interno ao processar a análise.",
                    "details": {
                        "error_type": type(e).__name__,
                        "suggestion": "Entre em contato com o suporte técnico."
                    },
                }
            },
        )

    return AnalyzeResponse(
        analysis_id=analysis_id,
        cnpj=cnpj,
        status="COMPLETED",
        created_at=result["created_at"],
        estimated_completion_seconds=0,
        status_url=f"/api/analyze/{analysis_id}/status",
    )


@router.get(
    "/analyze/{analysis_id}/status",
    response_model=AnalysisStatusResponse,
    tags=["analyze"],
    summary="Poll Analysis Status",
    description="Get current status of ongoing analysis",
)
async def get_analysis_status(analysis_id: str):
    """
    Poll analysis status.

    Returns current progress and completion status.
    """
    if analysis_id not in _analyses:
        raise HTTPException(
            status_code=404,
            detail={
                "error": {
                    "code": "NOT_FOUND",
                    "message": f"Análise {analysis_id} não encontrada",
                    "details": {
                        "suggestion": "Verifique se o ID da análise está correto ou inicie uma nova análise."
                    },
                }
            },
        )

    analysis = _analyses[analysis_id]

    return AnalysisStatusResponse(
        analysis_id=analysis_id,
        status=analysis["status"],
        progress_percentage=100,
        current_step="COMPLETED",
        steps_completed=["DATA_COLLECTION", "RISK_ANALYSIS", "DECISION_ENGINE"],
        steps_remaining=[],
        estimated_seconds_remaining=0,
        created_at=analysis["created_at"],
        updated_at=analysis["completed_at"],
        completed_at=analysis["completed_at"],
        result_url=f"/api/analyses/{analysis_id}",
    )
