"""
Metric 1: Cadastral Status (Situação Cadastral)
Weight: 22 points (ajustado de 25 para soma total = 100)

Scoring:
- ATIVA: +22
- SUSPENSA: -20
- INAPTA: -30
- BAIXADA: -40
- NULA: -50
- Other: 0
"""
from typing import Any

from app.metrics.base import BaseMetric


class CadastralStatusMetric(BaseMetric):
    """
    Evaluates company cadastral status from Receita Federal.

    Active (ATIVA) status receives maximum points.
    Suspended/inactive statuses receive negative scores.
    """

    @property
    def weight(self) -> int:
        return 22  # Ajustado de 25 para soma total = 100

    @property
    def name(self) -> str:
        return "metric_1_cadastral_status"

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """
        Calculate cadastral status score.

        Args:
            cnpj_data: Company data with "situacao_cadastral" field
            emec_data: Not used for this metric

        Returns:
            Metric result dictionary
        """
        situacao_raw = cnpj_data.get("situacao_cadastral")
        situacao = situacao_raw.upper() if situacao_raw else ""

        # Score mapping
        scores = {
            "ATIVA": 22,  # Ajustado de 25 para soma total = 100
            "SUSPENSA": -20,
            "INAPTA": -30,
            "BAIXADA": -40,
            "NULA": -50,
        }

        raw_score = scores.get(situacao, 0)

        # Constrain to weight range
        score = self._constrain_score(raw_score)

        # Generate justification
        if situacao == "ATIVA":
            justification = "CNPJ com situação cadastral ATIVA - empresa regularizada"
        elif situacao == "SUSPENSA":
            justification = (
                "CNPJ com situação cadastral SUSPENSA - irregularidade temporária"
            )
        elif situacao == "INAPTA":
            justification = (
                "CNPJ INAPTA - empresa com pendências fiscais ou declarações não entregues"
            )
        elif situacao == "BAIXADA":
            justification = "CNPJ BAIXADA - empresa encerrou atividades"
        elif situacao == "NULA":
            justification = "CNPJ NULA - registro anulado pela Receita Federal"
        else:
            justification = f"Situação cadastral desconhecida: {situacao}"

        return {
            "score": raw_score,
            "weight": self.weight,
            "weighted_score": score,
            "justification": justification,
        }
