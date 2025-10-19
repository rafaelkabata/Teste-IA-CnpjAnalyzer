"""
Metric 4: Legal Nature (Natureza Jurídica)
Weight: 9 points (ajustado de 10 para soma total = 100)

Scoring:
- Adequate for IES (S.A., LTDA, Associação, Fundação): +9
- Other: 0
"""
from typing import Any

from app.metrics.base import BaseMetric


class LegalNatureMetric(BaseMetric):
    """Evaluates if legal nature is adequate for educational institutions"""

    @property
    def weight(self) -> int:
        return 9  # Ajustado de 10 para soma total = 100

    @property
    def name(self) -> str:
        return "metric_4_legal_nature"

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        natureza_raw = cnpj_data.get("natureza_juridica")
        natureza = natureza_raw.upper() if natureza_raw else ""

        # Adequate legal natures for IES
        adequate_keywords = [
            "SOCIEDADE ANÔNIMA",
            "S.A.",
            "S/A",
            "LTDA",
            "LIMITADA",
            "ASSOCIAÇÃO",
            "FUNDAÇÃO",
            "ORGANIZAÇÃO SOCIAL",
        ]

        is_adequate = any(keyword in natureza for keyword in adequate_keywords)

        if is_adequate:
            raw_score = 9  # Ajustado de 10 para soma total = 100
            justification = f"Natureza jurídica adequada para IES: {natureza}"
        else:
            raw_score = 0
            justification = f"Natureza jurídica incomum para IES: {natureza}"

        return {
            "score": raw_score,
            "weight": self.weight,
            "weighted_score": self._constrain_score(raw_score),
            "justification": justification,
        }
