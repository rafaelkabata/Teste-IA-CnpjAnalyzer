"""
/api/analyses endpoints
Retrieve analysis results and history
"""
from fastapi import APIRouter, HTTPException
from app.models.schemas import AnalysisResultResponse
from app.api.routes.analyze import _analyses

router = APIRouter()


@router.get(
    "/analyses/{analysis_id}",
    response_model=AnalysisResultResponse,
    tags=["analyses"],
    summary="Get Analysis Result",
    description="Retrieve complete analysis result with metrics and decision",
)
async def get_analysis_result(analysis_id: str):
    """
    Get complete analysis result.

    Returns all metrics, classification, and LLM-generated decision.
    """
    if analysis_id not in _analyses:
        raise HTTPException(
            status_code=404,
            detail={
                "error": {
                    "code": "NOT_FOUND",
                    "message": f"Analysis {analysis_id} not found",
                    "details": {},
                }
            },
        )

    analysis = _analyses[analysis_id]

    if analysis["status"] != "COMPLETED":
        raise HTTPException(
            status_code=409,
            detail={
                "error": {
                    "code": "ANALYSIS_IN_PROGRESS",
                    "message": "Analysis still in progress. Use /status endpoint to poll.",
                    "details": {
                        "status_url": f"/api/analyze/{analysis_id}/status"
                    },
                }
            },
        )

    return AnalysisResultResponse(**analysis)


@router.get(
    "/analyses/history",
    tags=["analyses"],
    summary="List Recent Analyses",
    description="Get list of recent analyses (last 50)",
)
async def list_analyses(limit: int = 50, offset: int = 0):
    """
    List recent analyses.

    Returns paginated list of analysis summaries.
    """
    all_analyses = list(_analyses.values())

    # Sort by created_at descending
    all_analyses.sort(key=lambda x: x.get("created_at", ""), reverse=True)

    # Paginate
    paginated = all_analyses[offset : offset + limit]

    results = [
        {
            "analysis_id": a["analysis_id"],
            "cnpj": a["cnpj"],
            "razao_social": a["company_data"].get("razao_social"),
            "status": a["status"],
            "classification": a["classification"]["level"],
            "score": a["total_score"],
            "created_at": a["created_at"],
            "completed_at": a.get("completed_at"),
            "duration_seconds": a.get("duration_seconds"),
        }
        for a in paginated
    ]

    return {
        "total": len(all_analyses),
        "limit": limit,
        "offset": offset,
        "results": results,
    }
