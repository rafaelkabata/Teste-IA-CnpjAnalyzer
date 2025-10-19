"""
Decision Engine Agent
Generates intelligent justifications and recommendations based on risk metrics.
Supports optional LLM integration (Claude/OpenAI) for enhanced responses.
"""
from typing import Any

import structlog

from app.config import settings

logger = structlog.get_logger()

# Optional LLM imports
try:
    from anthropic import AsyncAnthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


class DecisionEngineAgent:
    """
    Agent responsible for generating intelligent decisions and justifications.

    Supports two modes:
    1. **Template Mode (default)**: Intelligent justifications based on metric analysis
    2. **AI Mode (optional)**: Enhanced responses using Claude Haiku

    Template mode generates high-quality, contextual justifications without requiring API keys.
    """

    def __init__(self):
        """Initialize Decision Engine with optional Claude integration"""
        self.logger = logger.bind(agent="decision_engine")

        # Initialize Claude client (optional)
        self.claude_client = None

        if ANTHROPIC_AVAILABLE and settings.ANTHROPIC_API_KEY:
            try:
                self.claude_client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
                self.logger.info("claude_client_initialized", mode="AI-enhanced")
            except Exception as e:
                self.logger.warning("claude_init_failed", error=str(e), fallback="template")
        else:
            self.logger.info("decision_engine_initialized", mode="template")

    async def decide(
        self,
        cnpj_data: dict[str, Any],
        emec_data: dict[str, Any] | None,
        risk_analysis: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Generate decision with LLM-powered justification.

        Args:
            cnpj_data: Company data from API CNPJ
            emec_data: Educational credentials from e-MEC
            risk_analysis: Risk analysis results with metrics and classification

        Returns:
            Dictionary containing:
            - approved: Boolean decision
            - confidence: "ALTA", "MÉDIA", "BAIXA"
            - justification: LLM-generated explanation
            - recommendations: List of actionable recommendations
            - llm_model_used: Model that generated the response

        Example:
            >>> engine = DecisionEngineAgent()
            >>> decision = await engine.decide(cnpj_data, emec_data, risk_analysis)
            >>> print(decision["justification"])
        """
        cnpj = cnpj_data.get("cnpj", "UNKNOWN")
        self.logger.info("decision_generation_started", cnpj=cnpj)

        # Generate response (Claude if available, otherwise intelligent template)
        try:
            if self.claude_client:
                prompt = self._build_prompt(cnpj_data, emec_data, risk_analysis)
                response = await self._call_claude(prompt)
                llm_model = "claude-haiku-20240307"
                self.logger.debug("using_claude_ai", cnpj=cnpj)
            else:
                # Use intelligent template (default - no API key needed)
                response = self._generate_template_response(risk_analysis, cnpj_data, emec_data)
                llm_model = "intelligent-template"
                self.logger.debug("using_template_mode", cnpj=cnpj)

        except Exception as e:
            self.logger.warning(
                "ai_call_failed_using_template", cnpj=cnpj, error=str(e)
            )
            # Fallback to template
            response = self._generate_template_response(risk_analysis, cnpj_data, emec_data)
            llm_model = "intelligent-template"

        # Parse LLM response
        decision = self._parse_response(response, risk_analysis)
        decision["llm_model_used"] = llm_model

        self.logger.info(
            "decision_generated",
            cnpj=cnpj,
            approved=decision["approved"],
            confidence=decision["confidence"],
            model=llm_model,
        )

        return decision

    def _build_prompt(
        self,
        cnpj_data: dict[str, Any],
        emec_data: dict[str, Any] | None,
        risk_analysis: dict[str, Any],
    ) -> str:
        """Build prompt for LLM"""
        classification = risk_analysis["classification"]
        metrics = risk_analysis["risk_metrics"]

        razao_social = cnpj_data.get("razao_social", "Empresa")
        situacao = cnpj_data.get("situacao_cadastral", "DESCONHECIDA")
        score = classification["score"]
        level = classification["level"]

        prompt = f"""Você é um analista de risco da Principia, fintech brasileira especializada em Instituições de Ensino Superior (IES).

Analise o CNPJ da empresa "{razao_social}" e forneça uma justificativa detalhada para a decisão de parceria.

**Dados da Análise:**
- Score Total: {score} pontos (classificação: {level})
- Situação Cadastral: {situacao}

**Métricas Calculadas:**
"""

        for metric_name, metric_data in metrics.items():
            prompt += f"\n- {metric_name}: {metric_data['score']} pontos - {metric_data['justification']}"

        if emec_data:
            prompt += f"\n\n**Dados e-MEC:**\n- Credenciamento: {emec_data.get('credenciamento', 'N/A')}\n- Situação: {emec_data.get('situacao', 'N/A')}\n- Cursos Ativos: {emec_data.get('cursos_ativos', 0)}"

        prompt += """

**Tarefa:**
1. Forneça uma justificativa de 2-3 parágrafos explicando a decisão de APROVAR ou REPROVAR a parceria
2. Liste 2-3 recomendações práticas para a equipe comercial da Principia
3. Seja direto, objetivo e focado em riscos financeiros

**Formato de Resposta:**
JUSTIFICATIVA: [seu texto aqui]
RECOMENDAÇÕES:
- [recomendação 1]
- [recomendação 2]
"""

        return prompt

    async def _call_claude(self, prompt: str) -> str:
        """Call Claude Haiku API"""
        response = await self.claude_client.messages.create(
            model="claude-haiku-20240307",
            max_tokens=1000,
            temperature=0.3,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    def _generate_template_response(
        self,
        risk_analysis: dict[str, Any],
        cnpj_data: dict[str, Any],
        emec_data: dict[str, Any] | None
    ) -> str:
        """Generate intelligent template response based on metrics analysis"""
        classification = risk_analysis["classification"]
        metrics = risk_analysis["risk_metrics"]
        level = classification["level"]
        score = classification["score"]

        # Analyze metrics to build contextual justification
        positive_points = []
        negative_points = []
        critical_issues = []

        for metric_name, metric_data in metrics.items():
            metric_score = metric_data["score"]
            justif = metric_data["justification"]

            if metric_score >= 10:
                positive_points.append(justif)
            elif metric_score < 0:
                if metric_score <= -15:
                    critical_issues.append(justif)
                else:
                    negative_points.append(justif)

        # Build justification paragraphs based on NEW classification levels
        if level == "EMPRESA SÓLIDA":
            para1 = f"A análise identificou score total de {score} pontos, classificando a empresa como SÓLIDA E CONFIÁVEL para parceria com a Principia."
            para2 = f"Os principais pontos positivos incluem: {'. '.join(positive_points[:3]) if positive_points else 'perfil geral adequado'}."
            para3 = "A empresa demonstra solidez cadastral e estrutura compatível com as exigências para instituições de ensino superior parceiras."

            recommendations = [
                "✅ APROVAR parceria comercial",
                "Proceder com análise jurídica dos contratos e estatuto social",
                "Validar documentação institucional junto ao MEC antes da formalização"
            ]

        elif level == "REGULAR":
            para1 = f"A análise resultou em score de {score} pontos, classificando a empresa como REGULAR - requer acompanhamento."
            para2 = f"Pontos positivos identificados: {'. '.join(positive_points[:2]) if positive_points else 'estrutura básica adequada'}."

            if negative_points:
                para3 = f"Pontos de atenção: {'. '.join(negative_points[:2])}. Recomenda-se validação adicional e monitoramento."
            else:
                para3 = "Alguns indicadores estão abaixo do ideal. Recomenda-se validação adicional antes de prosseguir."

            recommendations = [
                "⚠️ APROVAR COM RESSALVAS - estabelecer garantias adicionais",
                "Solicitar esclarecimentos sobre os pontos de atenção identificados",
                "Acompanhamento trimestral nos primeiros 12 meses de parceria"
            ]

        else:  # RISCO ELEVADO
            para1 = f"A análise resultou em score de {score} pontos, classificando a empresa como RISCO ELEVADO."

            if critical_issues:
                para2 = f"Foram identificados problemas críticos: {'. '.join(critical_issues[:2])}."
            elif negative_points:
                para2 = f"Múltiplos indicadores de risco foram identificados: {'. '.join(negative_points[:3])}."
            else:
                para2 = "O score geral está abaixo do mínimo recomendado para parceria."

            para3 = "❌ NÃO recomendamos estabelecer parceria comercial com esta empresa no momento atual. Os riscos identificados superam os benefícios potenciais."

            recommendations = [
                "❌ NÃO PROSSEGUIR com a parceria comercial",
                "Reavaliar apenas após resolução completa das irregularidades identificadas",
                "Se houver interesse estratégico excepcional, exigir garantias bancárias substanciais"
            ]

        # Combine paragraphs
        justification = f"{para1} {para2} {para3}"

        # Format response
        response = f"""JUSTIFICATIVA: {justification}
RECOMENDAÇÕES:
- {recommendations[0]}
- {recommendations[1]}
- {recommendations[2] if len(recommendations) > 2 else 'Análise manual complementar pela equipe comercial'}"""

        return response

    def _parse_response(
        self, llm_response: str, risk_analysis: dict[str, Any]
    ) -> dict[str, Any]:
        """Parse LLM response into structured decision"""
        classification = risk_analysis["classification"]
        level = classification["level"]

        # Extract justification
        if "JUSTIFICATIVA:" in llm_response:
            parts = llm_response.split("RECOMENDAÇÕES:")
            justification = parts[0].replace("JUSTIFICATIVA:", "").strip()
            recommendations_text = parts[1] if len(parts) > 1 else ""
        else:
            justification = llm_response.strip()
            recommendations_text = ""

        # Extract recommendations
        recommendations = []
        for line in recommendations_text.split("\n"):
            line = line.strip()
            if line.startswith("-") or line.startswith("•"):
                recommendations.append(line.lstrip("-•").strip())

        # Determine approval based on NEW classification levels
        approved = level in ["EMPRESA SÓLIDA", "REGULAR"]

        # Determine confidence based on NEW score ranges
        score = classification["score"]
        if score >= 80:  # EMPRESA SÓLIDA (high confidence)
            confidence = "ALTA"
        elif 60 <= score < 80:  # REGULAR (medium confidence)
            confidence = "MÉDIA"
        else:  # RISCO ELEVADO (varies)
            if score < 40:
                confidence = "ALTA"  # High confidence it's bad
            else:
                confidence = "BAIXA"  # Border case

        return {
            "approved": approved,
            "confidence": confidence,
            "justification": justification,
            "recommendations": recommendations if recommendations else [
                "Análise manual adicional recomendada"
            ],
        }
