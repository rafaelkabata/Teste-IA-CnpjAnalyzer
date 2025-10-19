"""
Metric 8: Special Situation (Situação Especial)
Weight: 2 points

Scoring:
- Sem situação especial: +2
- Recuperação judicial: -10 (triggers BLOCKING RULE)
- Falência: -20 (triggers BLOCKING RULE)
- Liquidação: -5 (triggers BLOCKING RULE)
- Intervenção: -5 (triggers BLOCKING RULE)
- Outras situações: -5

IMPORTANT: Falência, Liquidação, Intervenção, and Recuperação Judicial trigger
automatic rejection in the Risk Analyzer Agent (blocking rules), setting the
total score to 0 regardless of other metrics.

Note: Text normalization (accent removal, uppercase) is applied in the
Risk Analyzer blocking rules to ensure consistent matching.
"""
from typing import Any
import unicodedata

from app.metrics.base import BaseMetric


class SpecialSituationMetric(BaseMetric):
    """
    Evaluates special situations (bankruptcy, judicial recovery, liquidation, etc.)

    This metric detects critical financial/legal situations that indicate high risk.
    While it assigns negative scores, the actual blocking logic is enforced in the
    Risk Analyzer Agent to ensure centralized decision-making.
    """

    @property
    def weight(self) -> int:
        return 1  # Ajustado de 2 para soma total = 100

    @property
    def name(self) -> str:
        return "metric_8_special_situation"

    def _normalize_text(self, text: str) -> str:
        """
        Normalize text by removing accents and converting to uppercase.

        Args:
            text: Text to normalize

        Returns:
            Normalized text (uppercase, no accents)
        """
        nfd = unicodedata.normalize('NFD', text)
        without_accents = ''.join(char for char in nfd if unicodedata.category(char) != 'Mn')
        return without_accents.upper()

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """
        Calculate special situation metric score.

        Checks for critical situations that indicate financial/legal distress:
        - Falência (Bankruptcy): -20 points
        - Recuperação Judicial (Judicial Recovery): -10 points
        - Liquidação (Liquidation): -5 points
        - Intervenção (Intervention): -5 points
        - Other special situations: -5 points
        - No special situation: +2 points

        Args:
            cnpj_data: Company data
            emec_data: Optional e-MEC data (not used in this metric)

        Returns:
            Metric result with score, weight, and justification
        """
        situacao_especial = cnpj_data.get("situacao_especial")

        if not situacao_especial or (isinstance(situacao_especial, str) and situacao_especial.strip() == ""):
            raw_score = 2
            justification = "Sem situações especiais cadastradas - empresa regular"
        else:
            # Normalize text for consistent matching (remove accents, uppercase)
            situacao_normalized = self._normalize_text(str(situacao_especial))

            if "FALENCIA" in situacao_normalized or "FALIDA" in situacao_normalized:
                raw_score = -20
                justification = f"⛔ Empresa em processo de falência - risco crítico (situação: {situacao_especial})"
            elif "RECUPERACAO JUDICIAL" in situacao_normalized:
                raw_score = -10
                justification = f"⚠️ Empresa em recuperação judicial - risco financeiro elevado (situação: {situacao_especial})"
            elif "LIQUIDACAO" in situacao_normalized:
                raw_score = -5
                justification = f"⛔ Empresa em liquidação - risco crítico (situação: {situacao_especial})"
            elif "INTERVENCAO" in situacao_normalized:
                raw_score = -5
                justification = f"⛔ Empresa sob intervenção - risco crítico (situação: {situacao_especial})"
            else:
                raw_score = -5
                justification = f"⚠️ Situação especial detectada: {situacao_especial}"

        return {
            "score": raw_score,
            "weight": self.weight,
            "weighted_score": self._constrain_score(raw_score),
            "justification": justification,
        }
