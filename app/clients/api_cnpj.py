"""
API CNPJ Client - https://open.cnpja.com
Fetches company data from Brazilian CNPJ registry
"""
import asyncio
from typing import Any

import httpx
import structlog
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.config import settings
from app.exceptions import ExternalAPIError, InvalidCNPJError, RateLimitError
from app.utils.validators import validate_cnpj

logger = structlog.get_logger()


class APICNPJClient:
    """
    Client for API CNPJ (https://open.cnpja.com).

    Provides methods to fetch company data with retry logic and error handling.
    """

    def __init__(self, base_url: str | None = None, timeout: int = 10):
        """
        Initialize API CNPJ client.

        Args:
            base_url: Base URL for API CNPJ (default: from settings)
            timeout: Request timeout in seconds (default: 10)
        """
        self.base_url = base_url or settings.API_CNPJ_BASE_URL
        self.timeout = timeout
        self.client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "APICNPJClient":
        """Async context manager entry"""
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={
                "User-Agent": "CNPJ-Analyzer-IES/1.0.0",
                "Accept": "application/json",
            },
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.client:
            await self.client.aclose()

    @retry(
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.NetworkError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def fetch_cnpj_data(self, cnpj: str) -> dict[str, Any]:
        """
        Fetch company data from API CNPJ with automatic retries.

        Args:
            cnpj: 14-digit CNPJ number (numeric string)

        Returns:
            Dictionary with company data from API CNPJ

        Raises:
            InvalidCNPJError: If CNPJ format is invalid
            RateLimitError: If API rate limit is exceeded (429)
            ExternalAPIError: If API returns error or is unavailable

        Example:
            >>> async with APICNPJClient() as client:
            ...     data = await client.fetch_cnpj_data("12345678000195")
            ...     print(data["razao_social"])
        """
        if not validate_cnpj(cnpj):
            raise InvalidCNPJError(f"Invalid CNPJ format: {cnpj}")

        if not self.client:
            raise RuntimeError("Client not initialized. Use async context manager.")

        logger.info("api_cnpj_request", cnpj=cnpj)

        try:
            response = await self.client.get(f"/office/{cnpj}")

            # Handle rate limiting
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", 60))
                logger.warning(
                    "api_cnpj_rate_limit",
                    cnpj=cnpj,
                    retry_after=retry_after,
                )
                raise RateLimitError(
                    f"API CNPJ rate limit exceeded. Retry after {retry_after}s",
                    retry_after=retry_after,
                )

            # Handle not found
            if response.status_code == 404:
                logger.error("api_cnpj_not_found", cnpj=cnpj)
                raise ExternalAPIError(
                    f"CNPJ {cnpj} not found in API CNPJ database",
                    api_name="API_CNPJ",
                    status_code=404,
                )

            # Handle other errors
            if response.status_code >= 400:
                logger.error(
                    "api_cnpj_error",
                    cnpj=cnpj,
                    status_code=response.status_code,
                    response=response.text[:200],
                )
                raise ExternalAPIError(
                    f"API CNPJ returned error: {response.status_code}",
                    api_name="API_CNPJ",
                    status_code=response.status_code,
                )

            # Parse JSON response
            data = response.json()

            logger.info(
                "api_cnpj_success",
                cnpj=cnpj,
                razao_social=data.get("company", {}).get("name"),
            )

            # Transform response to our schema
            return self._transform_response(data)

        except httpx.TimeoutException as e:
            logger.error("api_cnpj_timeout", cnpj=cnpj, timeout=self.timeout)
            raise ExternalAPIError(
                f"API CNPJ request timed out after {self.timeout}s",
                api_name="API_CNPJ",
            ) from e

        except httpx.NetworkError as e:
            logger.error("api_cnpj_network_error", cnpj=cnpj, error=str(e))
            raise ExternalAPIError(
                "API CNPJ network error - service may be unavailable",
                api_name="API_CNPJ",
            ) from e

        except Exception as e:
            if isinstance(e, (InvalidCNPJError, RateLimitError, ExternalAPIError)):
                raise
            logger.error("api_cnpj_unexpected_error", cnpj=cnpj, error=str(e))
            raise ExternalAPIError(
                f"Unexpected error fetching CNPJ data: {str(e)}",
                api_name="API_CNPJ",
            ) from e

    def _transform_response(self, data: dict[str, Any]) -> dict[str, Any]:
        """
        Transform API CNPJ response to our internal schema.

        Args:
            data: Raw response from API CNPJ

        Returns:
            Transformed data matching our schema
        """
        company = data.get("company", {})
        address = data.get("address", {})

        # Extract mainActivity from root level (API structure changed)
        main_activity = data.get("mainActivity", {})
        main_activity_id = main_activity.get("id")  # e.g., 8532500
        main_activity_text = main_activity.get("text")  # e.g., "Educação superior..."

        # Convert activity ID to CNAE format (8532500 -> "8532-5")
        cnae_principal = None
        if main_activity_id:
            id_str = str(main_activity_id)
            if len(id_str) >= 5:
                cnae_principal = f"{id_str[:4]}-{id_str[4]}"
            elif len(id_str) == 4:
                cnae_principal = f"{id_str}-0"
            else:
                cnae_principal = id_str

        # Extract sideActivities from root level
        side_activities = data.get("sideActivities", [])
        cnae_secundarias = []
        for activity in side_activities:
            activity_id = activity.get("id")
            if activity_id:
                id_str = str(activity_id)
                if len(id_str) >= 5:
                    cnae_secundarias.append(f"{id_str[:4]}-{id_str[4]}")
                elif len(id_str) == 4:
                    cnae_secundarias.append(f"{id_str}-0")
                else:
                    cnae_secundarias.append(id_str)

        # Extract status from root level
        status_info = data.get("status", {})
        status_date = data.get("statusDate")

        return {
            "cnpj": company.get("id"),
            "razao_social": company.get("name"),
            "nome_fantasia": data.get("alias"),  # alias at root level
            "situacao_cadastral": status_info.get("text") if isinstance(status_info, dict) else status_info,
            "data_situacao_cadastral": status_date,
            "data_inicio_atividade": data.get("founded"),  # Founded at root level
            "capital_social": str(company.get("equity") or 0),
            "natureza_juridica": company.get("nature", {}).get("text") if isinstance(company.get("nature"), dict) else company.get("nature"),
            "cnae_fiscal_principal": cnae_principal,
            "cnae_fiscal_principal_descricao": main_activity_text,  # Add description
            "cnae_fiscal_secundaria": cnae_secundarias,
            "email": data.get("emails", [{}])[0].get("address") if data.get("emails") else None,  # emails at root
            "telefone": data.get("phones", [{}])[0].get("number") if data.get("phones") else None,  # phones at root
            "logradouro": address.get("street"),
            "numero": address.get("number"),
            "complemento": address.get("details"),
            "bairro": address.get("district"),
            "municipio": address.get("city"),
            "uf": address.get("state"),
            "cep": address.get("zip"),
            "situacao_especial": data.get("special", {}).get("text") if isinstance(data.get("special"), dict) else data.get("special"),
            "data_situacao_especial": data.get("specialDate"),
            # New fields for enhanced scoring
            "matriz_filial": "MATRIZ" if data.get("head") else "FILIAL",
            "socios": [
                {
                    "nome": member.get("person", {}).get("name"),
                    "qualificacao": member.get("role", {}).get("text"),
                    "data_entrada": member.get("since"),
                }
                for member in company.get("members", [])
            ],
            "alias": data.get("alias"),  # Nome fantasia / alias
        }


async def fetch_cnpj_data(cnpj: str) -> dict[str, Any]:
    """
    Convenience function to fetch CNPJ data (handles context manager automatically).

    Args:
        cnpj: 14-digit CNPJ number

    Returns:
        Dictionary with company data

    Raises:
        InvalidCNPJError: If CNPJ format is invalid
        RateLimitError: If API rate limit is exceeded
        ExternalAPIError: If API is unavailable

    Example:
        >>> data = await fetch_cnpj_data("12345678000195")
        >>> print(data["razao_social"])
    """
    async with APICNPJClient() as client:
        return await client.fetch_cnpj_data(cnpj)
