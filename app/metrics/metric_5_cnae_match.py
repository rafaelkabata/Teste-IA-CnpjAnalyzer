"""
Metric 5: CNAE Match (Correspondência de CNAE com educação)
Weight: 30 points (PESO CRÍTICO - ajustado de 35 para soma total = 100)

Scoring:
- CNAE principal educacional: +30 (PONTUAÇÃO MÁXIMA - perfil ideal IES)
- CNAE secundário educacional: +13
- Sem CNAE educacional: -20 (PENALIDADE ALTA - não é IES)
"""
from typing import Any

from app.metrics.base import BaseMetric


class CNAEMatchMetric(BaseMetric):
    """Evaluates if CNAE codes match educational activities"""

    # CNAEs for educational activities
    EDUCATIONAL_CNAES = {
        "8532-5": "Educação superior - graduação",
        "8533-3": "Educação superior - pós-graduação e extensão",
        "8541-4": "Educação profissional de nível técnico",
        "8542-2": "Educação profissional de nível tecnológico",
        "8599-6": "Outras atividades de ensino",
    }

    @property
    def weight(self) -> int:
        return 30  # PESO CRÍTICO - ajustado de 35 para soma total = 100

    @property
    def name(self) -> str:
        return "metric_5_cnae_match"

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        cnae_principal = cnpj_data.get("cnae_fiscal_principal") or ""
        cnaes_secundarios = cnpj_data.get("cnae_fiscal_secundaria") or []

        # Check principal CNAE
        is_principal_educational = bool(cnae_principal) and any(
            cnae_principal.startswith(code) for code in self.EDUCATIONAL_CNAES.keys()
        )

        # Check secondary CNAEs
        is_secondary_educational = any(
            any(cnae.startswith(code) for code in self.EDUCATIONAL_CNAES.keys())
            for cnae in cnaes_secundarios
        )

        if is_principal_educational:
            raw_score = 30  # PONTUAÇÃO MÁXIMA - ajustado de 35 para soma total = 100
            description = next(
                (
                    desc
                    for code, desc in self.EDUCATIONAL_CNAES.items()
                    if cnae_principal.startswith(code)
                ),
                "educação",
            )
            justification = f"✅ CNAE principal {cnae_principal} EDUCACIONAL - {description} (PERFIL IDEAL IES)"
        elif is_secondary_educational:
            raw_score = 13  # Ajustado de 15 para soma total = 100
            justification = (
                f"⚠️ CNAE secundário compatível com educação (principal: {cnae_principal}) - não é atividade principal"
            )
        else:
            raw_score = -20  # PENALIDADE ALTA
            justification = f"❌ CNAE principal {cnae_principal} NÃO compatível com educação - NÃO é IES (PENALIDADE ALTA)"

        return {
            "score": raw_score,
            "weight": self.weight,
            "weighted_score": self._constrain_score(raw_score),
            "justification": justification,
        }
