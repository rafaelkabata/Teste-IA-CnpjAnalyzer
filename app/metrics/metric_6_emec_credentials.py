"""
Metric 6: e-MEC Credentials (Credenciamento e-MEC) - MELHORADO
Weight: 13 points (ajustado de 15 para soma total = 100)

Scoring (baseado no tipo de empresa):

Para IES (Instituições de Ensino Superior - CNAE educacional):
- CREDENCIADA + EM_ATIVIDADE + cursos ativos: +13 pontos
- CREDENCIADA + situação irregular: +4 pontos
- Dados e-MEC não disponíveis: +9 pontos (neutro - scraper pode estar desabilitado)
- DESCREDENCIADA: -13 pontos (alto risco)

Para empresas NÃO educacionais:
- Score neutro (+9 pontos): Métrica não se aplica, não penalizar

NOTA: O scraper do e-MEC está desabilitado no Windows devido a limitações do Playwright.
Em produção (Linux/Docker), os dados do e-MEC serão coletados normalmente.
"""
from typing import Any

from app.metrics.base import BaseMetric


class EmecCredentialsMetric(BaseMetric):
    """
    Evaluates e-MEC credentialing status for educational institutions.

    For non-educational companies, gives neutral score to avoid unfair penalties.
    """

    # CNAEs related to education (higher education focus)
    EDUCATIONAL_CNAES = [
        "8532",  # Educação superior - graduação
        "8533",  # Educação superior - pós-graduação e extensão
        "8541",  # Educação profissional de nível técnico
        "8542",  # Educação profissional de nível tecnológico
        "8599",  # Outras atividades de ensino
        "8513",  # Ensino fundamental
        "8520",  # Ensino médio
    ]

    @property
    def weight(self) -> int:
        return 13  # Ajustado de 15 para soma total = 100

    @property
    def name(self) -> str:
        return "metric_6_emec_credentials"

    def _is_educational_institution(self, cnpj_data: dict[str, Any]) -> bool:
        """Check if company has educational CNAE"""
        cnae_principal = cnpj_data.get("cnae_fiscal_principal") or ""
        cnae_secundarias = cnpj_data.get("cnae_fiscal_secundaria") or []

        # Check all CNAEs (principal + secundarias)
        all_cnaes = [cnae_principal] + cnae_secundarias

        for cnae in all_cnaes:
            if cnae and any(cnae.startswith(edu_cnae) for edu_cnae in self.EDUCATIONAL_CNAES):
                return True

        return False

    def calculate(
        self, cnpj_data: dict[str, Any], emec_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """
        Calculate e-MEC credentials score.

        Strategy:
        1. Check if company is educational (CNAE)
        2. If NOT educational: return neutral score (avoid penalty)
        3. If educational: evaluate e-MEC data
        """
        is_educational = self._is_educational_institution(cnpj_data)

        # Case 1: NOT an educational institution
        if not is_educational:
            return {
                "score": 9,  # Neutral positive score - ajustado de 10
                "weight": self.weight,
                "weighted_score": self._constrain_score(9),
                "justification": "Empresa não educacional - métrica e-MEC não se aplica (pontuação neutra)",
            }

        # Case 2: Educational institution WITHOUT e-MEC data
        if not emec_data:
            return {
                "score": 9,  # Neutral score - ajustado de 10
                "weight": self.weight,
                "weighted_score": self._constrain_score(9),
                "justification": "Dados do e-MEC não disponíveis - métrica não aplicada (pontuação neutra)",
            }

        # Case 3: Educational institution WITH e-MEC data - evaluate it
        credenciamento = emec_data.get("credenciamento", "").upper()
        situacao = emec_data.get("situacao", "").upper()
        cursos_ativos = emec_data.get("cursos_ativos", 0)

        # Check for DESCREDENCIADA first (before generic CREDENCIADA check)
        if "DESCREDENCIADA" in credenciamento or "EXTINTA" in credenciamento:
            raw_score = -13  # Ajustado de -15
            justification = "IES descredenciada ou extinta no e-MEC - alto risco"
        elif "CREDENCIADA" in credenciamento and "EM_ATIVIDADE" in situacao:
            raw_score = 13  # Ajustado de 15
            justification = (
                f"IES credenciada no e-MEC em atividade regular com {cursos_ativos} curso(s) ativo(s)"
            )
        elif "CREDENCIADA" in credenciamento:
            raw_score = 4  # Ajustado de 5
            justification = (
                f"IES credenciada no e-MEC mas situação irregular: {situacao}"
            )
        else:
            raw_score = 0
            justification = f"Status e-MEC não reconhecido: {credenciamento}"

        return {
            "score": raw_score,
            "weight": self.weight,
            "weighted_score": self._constrain_score(raw_score),
            "justification": justification,
        }
