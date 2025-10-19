"""
Data Collector Agent
Orchestrates data collection from multiple sources (API CNPJ, e-MEC)
"""
import sys
from typing import Any

import structlog

from app.clients.api_cnpj import fetch_cnpj_data
from app.clients.emec_scraper import scrape_emec_credentials
from app.exceptions import CircuitBreakerOpenError, ExternalAPIError, InvalidCNPJError

logger = structlog.get_logger()


class DataCollectorAgent:
    """
    Agent responsible for collecting all necessary data for CNPJ analysis.

    Orchestrates calls to:
    - API CNPJ (company registration data)
    - e-MEC (educational credentials) - implemented in Story 1.8

    Implements retry logic and graceful degradation.
    """

    def __init__(self):
        """Initialize Data Collector Agent"""
        self.logger = logger.bind(agent="data_collector")

    async def collect(self, cnpj: str) -> dict[str, Any]:
        """
        Collect all data for CNPJ analysis.

        Args:
            cnpj: 14-digit CNPJ number

        Returns:
            Dictionary containing:
            - cnpj_data: Company registration data from API CNPJ
            - emec_data: Educational credentials from e-MEC (optional)
            - collection_metadata: Timestamps, sources, errors

        Raises:
            InvalidCNPJError: If CNPJ format is invalid
            ExternalAPIError: If critical data sources are unavailable

        Example:
            >>> agent = DataCollectorAgent()
            >>> result = await agent.collect("12345678000195")
            >>> print(result["cnpj_data"]["razao_social"])
        """
        self.logger.info("data_collection_started", cnpj=cnpj)

        result: dict[str, Any] = {
            "cnpj": cnpj,
            "cnpj_data": {},
            "emec_data": {},
            "collection_metadata": {
                "sources_attempted": [],
                "sources_succeeded": [],
                "sources_failed": [],
                "errors": [],
            },
        }

        # Step 1: Fetch CNPJ data (CRITICAL - required for analysis)
        try:
            result["collection_metadata"]["sources_attempted"].append("API_CNPJ")
            cnpj_data = await fetch_cnpj_data(cnpj)
            result["cnpj_data"] = cnpj_data
            result["collection_metadata"]["sources_succeeded"].append("API_CNPJ")
            self.logger.info(
                "api_cnpj_collected",
                cnpj=cnpj,
                razao_social=cnpj_data.get("razao_social"),
            )
        except InvalidCNPJError as e:
            self.logger.error("invalid_cnpj", cnpj=cnpj, error=str(e))
            raise  # Re-raise - cannot proceed with invalid CNPJ
        except ExternalAPIError as e:
            self.logger.error("api_cnpj_failed", cnpj=cnpj, error=str(e))
            result["collection_metadata"]["sources_failed"].append("API_CNPJ")
            result["collection_metadata"]["errors"].append(
                {"source": "API_CNPJ", "error": str(e), "error_type": type(e).__name__}
            )
            raise  # Re-raise - CNPJ data is critical

        # Step 2: Fetch e-MEC data (OPTIONAL - analysis can proceed without it)
        # NOTE: e-MEC scraper will be implemented in Story 1.8
        # For now, we'll check if CNAE suggests educational activity
        try:
            result["collection_metadata"]["sources_attempted"].append("E_MEC")
            emec_data = await self._fetch_emec_data(cnpj, cnpj_data)
            if emec_data:
                result["emec_data"] = emec_data
                result["collection_metadata"]["sources_succeeded"].append("E_MEC")
                self.logger.info(
                    "emec_data_collected",
                    cnpj=cnpj,
                    credenciamento=emec_data.get("credenciamento"),
                )
            else:
                result["collection_metadata"]["sources_failed"].append("E_MEC")
                self.logger.warning("emec_data_not_found", cnpj=cnpj)
        except Exception as e:
            # e-MEC errors are non-critical - log and continue
            self.logger.warning("emec_collection_failed", cnpj=cnpj, error=str(e))
            result["collection_metadata"]["sources_failed"].append("E_MEC")
            result["collection_metadata"]["errors"].append(
                {"source": "E_MEC", "error": str(e), "error_type": type(e).__name__}
            )

        # Step 3: Validate collected data
        if not result["cnpj_data"]:
            raise ExternalAPIError(
                "Failed to collect CNPJ data from any source",
                api_name="DATA_COLLECTION",
            )

        self.logger.info(
            "data_collection_completed",
            cnpj=cnpj,
            sources_succeeded=result["collection_metadata"]["sources_succeeded"],
            sources_failed=result["collection_metadata"]["sources_failed"],
        )

        return result

    async def _fetch_emec_data(
        self, cnpj: str, cnpj_data: dict[str, Any]
    ) -> dict[str, Any] | None:
        """
        Fetch e-MEC credential data (placeholder - implemented in Story 1.8).

        Args:
            cnpj: 14-digit CNPJ number
            cnpj_data: CNPJ data from API (used to determine if scraping is needed)

        Returns:
            e-MEC data dictionary or None if not applicable/available

        Note:
            This is a placeholder. Full implementation with Playwright
            will be added in Story 1.8.
        """
        # Skip e-MEC scraping on Windows due to Playwright limitations with asyncio
        if sys.platform == 'win32':
            self.logger.info(
                "emec_skipped_on_windows",
                cnpj=cnpj,
                reason="Playwright subprocess not supported on Windows with asyncio ProactorEventLoop"
            )
            return None

        # Check if CNAE suggests educational institution
        cnae_principal = cnpj_data.get("cnae_fiscal_principal") or ""
        cnae_secundarias = cnpj_data.get("cnae_fiscal_secundaria") or []

        # CNAEs for educational activities: 8532-5/00 (higher ed), 8533-3/00, etc.
        educational_cnaes = ["8532", "8533", "8541", "8542", "8599"]

        is_educational = any(
            cnae.startswith(tuple(educational_cnaes))
            for cnae in [cnae_principal] + cnae_secundarias
            if cnae  # Skip None or empty strings
        )

        if not is_educational:
            self.logger.info(
                "cnpj_not_educational",
                cnpj=cnpj,
                cnae_principal=cnae_principal,
            )
            return None

        # Scrape e-MEC credentials using Playwright
        try:
            emec_data = await scrape_emec_credentials(cnpj)
            return emec_data
        except CircuitBreakerOpenError as e:
            self.logger.warning(
                "emec_circuit_breaker_open",
                cnpj=cnpj,
                reset_timeout=e.reset_timeout,
            )
            return None  # Non-critical - allow analysis to proceed
        except ExternalAPIError as e:
            self.logger.warning("emec_scrape_failed", cnpj=cnpj, error=str(e))
            return None  # Non-critical - allow analysis to proceed

    async def health_check(self) -> dict[str, str]:
        """
        Check health of external data sources.

        Returns:
            Dictionary with status of each data source
        """
        health = {}

        # Check API CNPJ
        try:
            # Try to fetch a known valid CNPJ (Receita Federal test CNPJ)
            test_cnpj = "00000000000191"
            await fetch_cnpj_data(test_cnpj)
            health["api_cnpj"] = "available"
        except Exception as e:
            health["api_cnpj"] = f"unavailable: {str(e)[:50]}"

        # Check e-MEC circuit breaker status
        from app.clients.emec_scraper import get_circuit_breaker_status

        circuit_status = get_circuit_breaker_status()
        health["emec"] = circuit_status["state"]

        return health
