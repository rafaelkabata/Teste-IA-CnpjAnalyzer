"""
Risk Analyzer Agent
Calculates all risk metrics and produces risk assessment
"""
from typing import Any

import structlog

# Import metrics
from app.metrics.metric_1_cadastral_status import CadastralStatusMetric
from app.metrics.metric_2_registration_time import RegistrationTimeMetric
from app.metrics.metric_3_share_capital import ShareCapitalMetric
from app.metrics.metric_4_legal_nature import LegalNatureMetric
from app.metrics.metric_5_cnae_match import CNAEMatchMetric
from app.metrics.metric_6_emec_credentials import EmecCredentialsMetric
from app.metrics.metric_7_contact_quality import ContactQualityMetric
from app.metrics.metric_8_special_situation import SpecialSituationMetric

logger = structlog.get_logger()


class RiskAnalyzerAgent:
    """
    Agent responsible for calculating all risk metrics.

    Executes 8 metric calculators with weighted scoring:
    1. Cadastral Status - Legal registration status
    2. Registration Time - Business maturity
    3. Share Capital - Financial capacity
    4. Legal Nature - Legal structure & governance
    5. CNAE Match - Economic activity alignment (CRITICAL for IES)
    6. EMEC Credentials - Educational institution credentials
    7. Contact Quality - Contact information completeness
    8. Special Situation - Special tax/legal situations
    """

    # Classification thresholds (0-100 scale)
    THRESHOLDS = {
        "EMPRESA SÓLIDA": (80, 100),
        "REGULAR": (60, 79),
        "RISCO ELEVADO": (0, 59),
    }

    def __init__(self):
        """Initialize Risk Analyzer Agent with 8 metrics"""
        self.logger = logger.bind(agent="risk_analyzer")

        # Initialize 8 metrics
        self.metrics = [
            CadastralStatusMetric(),         # 1. Cadastral Status
            RegistrationTimeMetric(),        # 2. Registration Time
            ShareCapitalMetric(),            # 3. Share Capital
            LegalNatureMetric(),             # 4. Legal Nature
            CNAEMatchMetric(),               # 5. CNAE Match
            EmecCredentialsMetric(),         # 6. EMEC Credentials
            ContactQualityMetric(),          # 7. Contact Quality
            SpecialSituationMetric(),        # 8. Special Situation
        ]

    def analyze(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """
        Analyze CNPJ risk using 8 metrics.

        Args:
            cnpj_data: Company data from API CNPJ
            emec_data: Educational credentials from e-MEC (optional)

        Returns:
            Dictionary containing:
            - risk_metrics: Results from 8 metrics
            - total_score: Aggregate score (0-100 scale)
            - classification: Risk classification level
            - score_range: Min/max possible scores

        Example:
            >>> analyzer = RiskAnalyzerAgent()
            >>> result = analyzer.analyze(cnpj_data, emec_data)
            >>> print(result["classification"]["level"])
            "EMPRESA SÓLIDA"
        """
        cnpj = cnpj_data.get("cnpj", "UNKNOWN")
        self.logger.info("risk_analysis_started", cnpj=cnpj)

        # Calculate all metrics
        risk_metrics = {}
        total_score = 0

        for metric in self.metrics:
            try:
                result = metric.calculate(cnpj_data, emec_data)
                risk_metrics[metric.name] = result
                total_score += result["weighted_score"]  # Use weighted_score instead of score

                self.logger.debug(
                    "metric_calculated",
                    cnpj=cnpj,
                    metric=metric.name,
                    score=result["score"],
                    weighted_score=result["weighted_score"],
                )
            except Exception as e:
                self.logger.error(
                    "metric_calculation_failed",
                    cnpj=cnpj,
                    metric=metric.name,
                    error=str(e),
                )
                # Add zero-score metric on failure
                risk_metrics[metric.name] = {
                    "score": 0,
                    "weight": metric.weight,
                    "weighted_score": 0,
                    "justification": f"Erro ao calcular métrica: {str(e)[:100]}",
                }

        # Limit total_score to maximum of 100
        total_score = min(total_score, 100)

        # Determine classification
        classification = self._classify(total_score)

        result = {
            "risk_metrics": risk_metrics,
            "total_score": total_score,
            "classification": classification,
            "score_range": {"min": 0, "max": 100},
        }

        self.logger.info(
            "risk_analysis_completed",
            cnpj=cnpj,
            total_score=total_score,
            classification=classification["level"],
        )

        return result

    def _classify(self, total_score: int) -> dict[str, Any]:
        """
        Classify risk level based on total score (0-100 scale).

        Args:
            total_score: Aggregate score from all metrics (capped at 100)

        Returns:
            Dictionary with classification details
        """
        for level, (min_score, max_score) in self.THRESHOLDS.items():
            if min_score <= total_score <= max_score:
                return {
                    "level": level,
                    "score": total_score,
                    "threshold": {"min": min_score, "max": max_score},
                    "description": self._get_description(level),
                }

        # Fallback for scores below 0 (edge case)
        return {
            "level": "RISCO ELEVADO",
            "score": max(0, total_score),
            "threshold": {"min": 0, "max": 59},
            "description": "Risco elevado - múltiplas irregularidades",
        }

    def _get_description(self, level: str) -> str:
        """Get human-readable description for classification level"""
        descriptions = {
            "EMPRESA SÓLIDA": "Empresa sólida e confiável (80-100 pontos)",
            "REGULAR": "Empresa regular, acompanhar (60-79 pontos)",
            "RISCO ELEVADO": "Risco elevado (<60 pontos)",
        }
        return descriptions.get(level, "Classificação desconhecida")
