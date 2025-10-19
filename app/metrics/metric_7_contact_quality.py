"""
Metric 7: Contact Quality (Qualidade de Dados de Contato)
Weight: 3 points

Scoring:
- Email + Telefone: +3
- Apenas Email ou Telefone: +1
- Nenhum: 0
"""
from typing import Any

from app.metrics.base import BaseMetric


class ContactQualityMetric(BaseMetric):
    """Evaluates presence and quality of contact information"""

    @property
    def weight(self) -> int:
        return 3

    @property
    def name(self) -> str:
        return "metric_7_contact_quality"

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        email = cnpj_data.get("email")
        telefone = cnpj_data.get("telefone")

        has_email = bool(email and isinstance(email, str) and email.strip())
        has_telefone = bool(telefone and isinstance(telefone, str) and telefone.strip())

        if has_email and has_telefone:
            raw_score = 3
            justification = "Email e telefone presentes - contato completo"
        elif has_email or has_telefone:
            raw_score = 1
            contact_type = "email" if has_email else "telefone"
            justification = f"Apenas {contact_type} presente - contato parcial"
        else:
            raw_score = 0
            justification = "Sem dados de contato (email e telefone ausentes)"

        return {
            "score": raw_score,
            "weight": self.weight,
            "weighted_score": self._constrain_score(raw_score),
            "justification": justification,
        }
