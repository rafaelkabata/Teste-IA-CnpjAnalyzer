"""
Metric 8: Special Situation (Situação Especial)
Weight: 2 points

Scoring:
- Sem situação especial: +2
- Recuperação judicial: -10
- Falência: -20
- Outras situações: -5
"""
from typing import Any

from app.metrics.base import BaseMetric


class SpecialSituationMetric(BaseMetric):
    """Evaluates special situations (bankruptcy, judicial recovery, etc.)"""

    @property
    def weight(self) -> int:
        return 2

    @property
    def name(self) -> str:
        return "metric_8_special_situation"

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        situacao_especial = cnpj_data.get("situacao_especial")

        if not situacao_especial or (isinstance(situacao_especial, str) and situacao_especial.strip() == ""):
            raw_score = 2
            justification = "Sem situações especiais cadastradas - empresa regular"
        else:
            situacao_upper = str(situacao_especial).upper()

            if "FALÊNCIA" in situacao_upper or "FALIDA" in situacao_upper:
                raw_score = -20
                justification = "Empresa em processo de falência - risco crítico"
            elif "RECUPERAÇÃO JUDICIAL" in situacao_upper:
                raw_score = -10
                justification = (
                    "Empresa em recuperação judicial - risco financeiro elevado"
                )
            else:
                raw_score = -5
                justification = f"Situação especial: {situacao_especial}"

        return {
            "score": raw_score,
            "weight": self.weight,
            "weighted_score": self._constrain_score(raw_score),
            "justification": justification,
        }
