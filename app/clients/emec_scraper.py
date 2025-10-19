"""
e-MEC Scraper
Scrapes educational credentials from e-MEC portal using Playwright
"""
import asyncio
from typing import Any

import structlog
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

from app.config import settings
from app.exceptions import CircuitBreakerOpenError, ExternalAPIError
from app.utils.circuit_breaker import CircuitBreaker

logger = structlog.get_logger()

# Global circuit breaker for e-MEC scraper (shared across instances)
_emec_circuit_breaker = CircuitBreaker(
    failure_threshold=3,
    recovery_timeout=300,  # 5 minutes
    expected_exception=ExternalAPIError,
)


class EmecScraper:
    """
    Scraper for e-MEC educational credentials portal.

    Uses Playwright headless browser to extract credentialing information.
    Implements circuit breaker pattern for resilience.
    """

    BASE_URL = "https://emec.mec.gov.br"
    SEARCH_URL = f"{BASE_URL}/emec/consulta-cadastro/listar-ies"

    def __init__(self, timeout: int = 30000):
        """
        Initialize e-MEC scraper.

        Args:
            timeout: Page load timeout in milliseconds (default: 30000 = 30s)
        """
        self.timeout = timeout
        self.logger = logger.bind(scraper="emec")

    async def scrape_credentials(self, cnpj: str) -> dict[str, Any] | None:
        """
        Scrape educational credentials from e-MEC.

        Args:
            cnpj: 14-digit CNPJ number

        Returns:
            Dictionary with e-MEC data or None if not found

        Raises:
            CircuitBreakerOpenError: If circuit breaker is open
            ExternalAPIError: If scraping fails

        Example:
            >>> scraper = EmecScraper()
            >>> data = await scraper.scrape_credentials("12345678000195")
            >>> print(data["credenciamento"])
        """
        self.logger.info("emec_scrape_started", cnpj=cnpj)

        try:
            # Execute through circuit breaker
            return await _emec_circuit_breaker.call(self._scrape_with_playwright, cnpj)
        except CircuitBreakerOpenError as e:
            self.logger.warning(
                "emec_circuit_breaker_open",
                cnpj=cnpj,
                reset_timeout=e.reset_timeout,
            )
            raise
        except ExternalAPIError as e:
            self.logger.error("emec_scrape_failed", cnpj=cnpj, error=str(e))
            raise

    async def _scrape_with_playwright(self, cnpj: str) -> dict[str, Any] | None:
        """
        Internal scraping logic using Playwright.

        Args:
            cnpj: 14-digit CNPJ number

        Returns:
            Dictionary with e-MEC data or None if not found

        Raises:
            ExternalAPIError: If scraping fails
        """
        try:
            async with async_playwright() as p:
                # Launch headless browser
                browser = await p.chromium.launch(
                    headless=True,
                    args=["--no-sandbox", "--disable-setuid-sandbox"],
                )

                context = await browser.new_context(
                    viewport={"width": 1920, "height": 1080},
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                )

                page = await context.new_page()

                try:
                    # Navigate to e-MEC search page
                    self.logger.debug("emec_navigate", url=self.SEARCH_URL)
                    await page.goto(self.SEARCH_URL, timeout=self.timeout)

                    # Wait for search form
                    await page.wait_for_selector("#cnpj", timeout=10000)

                    # Fill CNPJ search field
                    await page.fill("#cnpj", cnpj)

                    # Click search button
                    await page.click("button[type='submit']")

                    # Wait for results
                    await page.wait_for_selector(".resultado-busca", timeout=10000)

                    # Check if results found
                    no_results = await page.query_selector(".sem-resultado")
                    if no_results:
                        self.logger.info("emec_no_results", cnpj=cnpj)
                        return None

                    # Extract data from results
                    data = await self._extract_data(page, cnpj)

                    self.logger.info(
                        "emec_scrape_success",
                        cnpj=cnpj,
                        credenciamento=data.get("credenciamento"),
                    )

                    return data

                except PlaywrightTimeoutError as e:
                    self.logger.error("emec_timeout", cnpj=cnpj, timeout=self.timeout)
                    raise ExternalAPIError(
                        f"e-MEC scraping timed out after {self.timeout}ms",
                        api_name="E_MEC",
                    ) from e

                finally:
                    await browser.close()

        except Exception as e:
            if isinstance(e, ExternalAPIError):
                raise

            self.logger.error("emec_unexpected_error", cnpj=cnpj, error=str(e))
            raise ExternalAPIError(
                f"e-MEC scraping failed: {str(e)}",
                api_name="E_MEC",
            ) from e

    async def _extract_data(self, page, cnpj: str) -> dict[str, Any]:
        """
        Extract data from e-MEC results page.

        Args:
            page: Playwright page object
            cnpj: CNPJ number (for logging)

        Returns:
            Dictionary with extracted data
        """
        data: dict[str, Any] = {
            "cnpj": cnpj,
            "credenciamento": None,
            "situacao": None,
            "cursos_ativos": 0,
            "numero_protocolo": None,
        }

        try:
            # Extract credentialing status
            credenciamento_elem = await page.query_selector(".credenciamento")
            if credenciamento_elem:
                data["credenciamento"] = await credenciamento_elem.text_content()

            # Extract situation
            situacao_elem = await page.query_selector(".situacao")
            if situacao_elem:
                data["situacao"] = await situacao_elem.text_content()

            # Extract active courses count
            cursos_elem = await page.query_selector(".cursos-ativos")
            if cursos_elem:
                cursos_text = await cursos_elem.text_content()
                try:
                    data["cursos_ativos"] = int(cursos_text.strip())
                except (ValueError, AttributeError):
                    data["cursos_ativos"] = 0

            # Extract protocol number
            protocolo_elem = await page.query_selector(".protocolo")
            if protocolo_elem:
                data["numero_protocolo"] = await protocolo_elem.text_content()

        except Exception as e:
            self.logger.warning(
                "emec_partial_extraction",
                cnpj=cnpj,
                error=str(e),
            )

        return data


async def scrape_emec_credentials(cnpj: str) -> dict[str, Any] | None:
    """
    Convenience function to scrape e-MEC credentials.

    Args:
        cnpj: 14-digit CNPJ number

    Returns:
        Dictionary with e-MEC data or None if not found

    Raises:
        CircuitBreakerOpenError: If circuit breaker is open
        ExternalAPIError: If scraping fails

    Example:
        >>> data = await scrape_emec_credentials("12345678000195")
        >>> print(data["credenciamento"])
    """
    scraper = EmecScraper()
    return await scraper.scrape_credentials(cnpj)


def get_circuit_breaker_status() -> dict:
    """
    Get current circuit breaker status for e-MEC scraper.

    Returns:
        Dictionary with circuit breaker state

    Example:
        >>> status = get_circuit_breaker_status()
        >>> print(status["state"])  # "CLOSED", "OPEN", or "HALF_OPEN"
    """
    return _emec_circuit_breaker.get_state()


def reset_circuit_breaker():
    """
    Manually reset e-MEC circuit breaker.

    Use this after resolving e-MEC service issues.

    Example:
        >>> reset_circuit_breaker()  # Force circuit closed
    """
    _emec_circuit_breaker.reset()
