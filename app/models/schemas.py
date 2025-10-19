"""
Pydantic schemas for request/response validation
"""
from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    """Request to initiate CNPJ analysis"""

    cnpj: str = Field(..., min_length=14, max_length=18, description="14-digit CNPJ")


class AnalyzeResponse(BaseModel):
    """Response from POST /api/analyze"""

    analysis_id: str
    cnpj: str
    status: str
    created_at: str
    estimated_completion_seconds: int
    status_url: str


class AnalysisStatusResponse(BaseModel):
    """Response from GET /api/analyze/{id}/status"""

    analysis_id: str
    status: str
    progress_percentage: int
    current_step: str
    steps_completed: list[str]
    steps_remaining: list[str]
    estimated_seconds_remaining: int | None = None
    created_at: str
    updated_at: str
    completed_at: str | None = None
    result_url: str | None = None


class MetricDetail(BaseModel):
    """Detail for a single risk metric"""

    score: int
    weight: int
    weighted_score: int
    justification: str


class RiskMetrics(BaseModel):
    """All 8 risk metrics"""

    metric_1_cadastral_status: MetricDetail
    metric_2_registration_time: MetricDetail
    metric_3_share_capital: MetricDetail
    metric_4_legal_nature: MetricDetail
    metric_5_cnae_match: MetricDetail
    metric_6_emec_credentials: MetricDetail
    metric_7_contact_quality: MetricDetail
    metric_8_special_situation: MetricDetail
    total_score: int
    score_range: dict[str, int]


class Classification(BaseModel):
    """Risk classification"""

    level: str
    score: int
    threshold: dict[str, int]
    description: str


class Decision(BaseModel):
    """LLM-generated decision"""

    approved: bool
    confidence: str
    justification: str
    recommendations: list[str]
    llm_model_used: str


class AnalysisResultResponse(BaseModel):
    """Response from GET /api/analyses/{id}"""

    analysis_id: str
    cnpj: str
    status: str
    created_at: str
    completed_at: str
    duration_seconds: float
    company_data: dict[str, Any]
    emec_data: dict[str, Any] | None
    risk_metrics: dict[str, MetricDetail]
    total_score: int
    classification: Classification
    decision: Decision
    report: dict[str, str] | None = None


class LoginRequest(BaseModel):
    """Login request"""

    email: str
    password: str


class LoginResponse(BaseModel):
    """Login response with JWT tokens"""

    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int
    user: dict[str, Any]


class ErrorResponse(BaseModel):
    """Standardized error response"""

    error: dict[str, Any] = Field(
        ...,
        description="Error details",
        example={
            "code": "INVALID_CNPJ",
            "message": "CNPJ must contain exactly 14 digits",
            "details": {},
        },
    )
