"""
Analysis Orchestrator
Coordinates all agents to perform complete CNPJ analysis
"""
from typing import Any
from datetime import datetime

import structlog

from app.agents.data_collector import DataCollectorAgent
from app.agents.risk_analyzer import RiskAnalyzerAgent
from app.agents.decision_engine import DecisionEngineAgent

logger = structlog.get_logger()


class AnalysisOrchestrator:
    """
    Orchestrates the complete CNPJ analysis workflow.

    Coordinates:
    1. Data Collector Agent (fetch CNPJ + e-MEC data)
    2. Risk Analyzer Agent (calculate 8 metrics)
    3. Decision Engine Agent (LLM-generated justification)
    """

    def __init__(self):
        """Initialize orchestrator with all agents"""
        self.logger = logger.bind(orchestrator="analysis")

        self.data_collector = DataCollectorAgent()
        self.risk_analyzer = RiskAnalyzerAgent()
        self.decision_engine = DecisionEngineAgent()

    async def analyze(self, cnpj: str) -> dict[str, Any]:
        """
        Perform complete CNPJ analysis.

        Args:
            cnpj: 14-digit CNPJ number

        Returns:
            Complete analysis result with all agent outputs

        Raises:
            InvalidCNPJError: If CNPJ format is invalid
            ExternalAPIError: If critical data sources unavailable

        Example:
            >>> orchestrator = AnalysisOrchestrator()
            >>> result = await orchestrator.analyze("12345678000195")
            >>> print(result["classification"]["level"])
        """
        start_time = datetime.now()
        self.logger.info("analysis_orchestration_started", cnpj=cnpj)

        try:
            # Step 1: Data Collection
            self.logger.info("step_1_data_collection", cnpj=cnpj)
            collection_result = await self.data_collector.collect(cnpj)

            cnpj_data = collection_result["cnpj_data"]
            emec_data = collection_result.get("emec_data")

            # Step 2: Risk Analysis
            self.logger.info("step_2_risk_analysis", cnpj=cnpj)
            risk_analysis = self.risk_analyzer.analyze(cnpj_data, emec_data)

            # Step 3: Decision Generation
            self.logger.info("step_3_decision_generation", cnpj=cnpj)
            decision = await self.decision_engine.decide(
                cnpj_data, emec_data, risk_analysis
            )

            # Step 4: Aggregate results
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            result = {
                "cnpj": cnpj,
                "status": "COMPLETED",
                "created_at": start_time.isoformat(),
                "completed_at": end_time.isoformat(),
                "duration_seconds": duration,
                "company_data": cnpj_data,
                "emec_data": emec_data,
                "risk_metrics": risk_analysis["risk_metrics"],
                "total_score": risk_analysis["total_score"],
                "score_range": risk_analysis["score_range"],
                "classification": risk_analysis["classification"],
                "decision": decision,
                "collection_metadata": collection_result["collection_metadata"],
            }

            self.logger.info(
                "analysis_orchestration_completed",
                cnpj=cnpj,
                duration_seconds=duration,
                classification=risk_analysis["classification"]["level"],
                approved=decision["approved"],
            )

            return result

        except Exception as e:
            self.logger.error(
                "analysis_orchestration_failed", cnpj=cnpj, error=str(e)
            )
            raise
