"""
Metric 3: Share Capital (Capital Social)
Weight: 10 points

Scoring:
- >= R$ 1.000.000: +10
- R$ 500.000 - R$ 1.000.000: +7
- R$ 100.000 - R$ 500.000: +5
- < R$ 100.000: 0
"""
from typing import Any

from app.metrics.base import BaseMetric


class ShareCapitalMetric(BaseMetric):
    """
    Evaluates company share capital (capital social).

    Higher capital indicates financial capacity and reduces risk.
    """

    @property
    def weight(self) -> int:
        return 9  # Ajustado de 10 para soma total = 100

    @property
    def name(self) -> str:
        return "metric_3_share_capital"

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """
        Calculate share capital score.

        Args:
            cnpj_data: Company data with "capital_social" field (string or float)
            emec_data: Not used for this metric

        Returns:
            Metric result dictionary
        """
        capital_str = cnpj_data.get("capital_social", "0")

        try:
            # Convert to float (handle both string and float)
            if isinstance(capital_str, str):
                # Check if it's Brazilian format (1.000.000,00) or US format (1000000.00)
                if ',' in capital_str:
                    # Brazilian format: remove dots, replace comma with dot
                    capital_str = capital_str.replace(".", "").replace(",", ".")
                # US format: already has dot as decimal separator, just use it
                capital = float(capital_str)
            else:
                capital = float(capital_str)

            # Score based on capital
            if capital >= 1_000_000:
                raw_score = 10
                justification = f"Capital social de R$ {capital:,.2f} (>= R$ 1.000.000)"
            elif capital >= 500_000:
                raw_score = 7
                justification = (
                    f"Capital social de R$ {capital:,.2f} (R$ 500.000 - R$ 1.000.000)"
                )
            elif capital >= 100_000:
                raw_score = 5
                justification = (
                    f"Capital social de R$ {capital:,.2f} (R$ 100.000 - R$ 500.000)"
                )
            else:
                raw_score = 0
                justification = f"Capital social de R$ {capital:,.2f} (< R$ 100.000)"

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
                "justification": f"Erro ao processar capital social: {str(e)[:50]}",
            }
