"""
Metric 2: Registration Time (Tempo de Atividade)
Weight: 13 points (ajustado de 15 para soma total = 100)

Scoring:
- >= 10 years: +13
- 5-10 years: +9
- 2-5 years: +4
- < 2 years: 0
"""
from datetime import datetime
from typing import Any

from app.metrics.base import BaseMetric


class RegistrationTimeMetric(BaseMetric):
    """
    Evaluates company registration time (years of activity).

    Longer registration time indicates stability and reduces risk.
    """

    @property
    def weight(self) -> int:
        return 13  # Ajustado de 15 para soma total = 100

    @property
    def name(self) -> str:
        return "metric_2_registration_time"

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """
        Calculate registration time score.

        Args:
            cnpj_data: Company data with "data_inicio_atividade" field (YYYY-MM-DD)
            emec_data: Not used for this metric

        Returns:
            Metric result dictionary
        """
        data_inicio = cnpj_data.get("data_inicio_atividade")

        if not data_inicio:
            return {
                "score": 0,
                "weight": self.weight,
                "weighted_score": 0,
                "justification": "Data de início de atividade não disponível",
            }

        try:
            # Parse date (format: YYYY-MM-DD)
            inicio = datetime.strptime(data_inicio, "%Y-%m-%d")
            hoje = datetime.now()

            # Calculate years of activity
            years = (hoje - inicio).days / 365.25

            # Score based on years (ajustado para soma total = 100)
            if years >= 10:
                raw_score = 13  # Ajustado de 15
                justification = f"Empresa registrada há {years:.1f} anos (>= 10 anos)"
            elif years >= 5:
                raw_score = 9  # Ajustado de 10
                justification = f"Empresa registrada há {years:.1f} anos (5-10 anos)"
            elif years >= 2:
                raw_score = 4  # Ajustado de 5
                justification = f"Empresa registrada há {years:.1f} anos (2-5 anos)"
            else:
                raw_score = 0
                justification = f"Empresa registrada há apenas {years:.1f} anos (< 2 anos)"

            score = self._constrain_score(raw_score)

            return {
                "score": raw_score,
                "weight": self.weight,
                "weighted_score": score,
                "justification": justification,
            }

        except (ValueError, TypeError) as e:
            return {
                "score": 0,
                "weight": self.weight,
                "weighted_score": 0,
                "justification": f"Erro ao processar data de início: {str(e)[:50]}",
            }
