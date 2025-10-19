"""
Unit tests for Data Collector Agent
"""
import pytest

from app.agents.data_collector import DataCollectorAgent
from app.exceptions import ExternalAPIError, InvalidCNPJError


@pytest.fixture
def sample_cnpj_data():
    """Sample CNPJ data from API"""
    return {
        "cnpj": "12345678000195",
        "razao_social": "UNIVERSIDADE EXEMPLO S.A.",
        "situacao_cadastral": "ATIVA",
        "data_inicio_atividade": "2015-03-15",
        "capital_social": "850000.00",
        "natureza_juridica": "Sociedade Anônima Fechada",
        "cnae_fiscal_principal": "8532-5/00",
        "cnae_fiscal_secundaria": ["8533-3/00"],
        "email": "contato@uniexemplo.edu.br",
        "telefone": "(11) 3456-7890",
        "municipio": "São Paulo",
        "uf": "SP",
    }


@pytest.mark.asyncio
async def test_collect_success(mocker, sample_cnpj_data):
    """Test successful data collection"""
    # Mock fetch_cnpj_data to return sample data
    mocker.patch(
        "app.agents.data_collector.fetch_cnpj_data",
        return_value=sample_cnpj_data,
    )

    agent = DataCollectorAgent()
    result = await agent.collect("12345678000195")

    assert result["cnpj"] == "12345678000195"
    assert result["cnpj_data"]["razao_social"] == "UNIVERSIDADE EXEMPLO S.A."
    assert "API_CNPJ" in result["collection_metadata"]["sources_succeeded"]
    assert result["collection_metadata"]["sources_failed"] == ["E_MEC"]  # Not implemented yet


@pytest.mark.asyncio
async def test_collect_invalid_cnpj(mocker):
    """Test that invalid CNPJ raises InvalidCNPJError"""
    # Mock fetch_cnpj_data to raise InvalidCNPJError
    mocker.patch(
        "app.agents.data_collector.fetch_cnpj_data",
        side_effect=InvalidCNPJError("Invalid CNPJ format: 123456"),
    )

    agent = DataCollectorAgent()

    with pytest.raises(InvalidCNPJError):
        await agent.collect("123456")


@pytest.mark.asyncio
async def test_collect_api_cnpj_unavailable(mocker):
    """Test that API CNPJ failure raises ExternalAPIError"""
    # Mock fetch_cnpj_data to raise ExternalAPIError
    mocker.patch(
        "app.agents.data_collector.fetch_cnpj_data",
        side_effect=ExternalAPIError("API unavailable", api_name="API_CNPJ"),
    )

    agent = DataCollectorAgent()

    with pytest.raises(ExternalAPIError):
        await agent.collect("12345678000195")


@pytest.mark.asyncio
async def test_collect_handles_emec_failure_gracefully(mocker, sample_cnpj_data):
    """Test that e-MEC failure does not prevent collection"""
    # Mock successful CNPJ fetch
    mocker.patch(
        "app.agents.data_collector.fetch_cnpj_data",
        return_value=sample_cnpj_data,
    )

    # Mock _fetch_emec_data to raise exception
    mocker.patch.object(
        DataCollectorAgent,
        "_fetch_emec_data",
        side_effect=Exception("e-MEC timeout"),
    )

    agent = DataCollectorAgent()
    result = await agent.collect("12345678000195")

    # Should still succeed with CNPJ data
    assert result["cnpj_data"]["razao_social"] == "UNIVERSIDADE EXEMPLO S.A."
    assert "E_MEC" in result["collection_metadata"]["sources_failed"]
    assert any(
        err["source"] == "E_MEC" for err in result["collection_metadata"]["errors"]
    )


@pytest.mark.asyncio
async def test_fetch_emec_data_non_educational_cnae(sample_cnpj_data):
    """Test that non-educational CNAE skips e-MEC scraping"""
    # Change CNAE to non-educational
    sample_cnpj_data["cnae_fiscal_principal"] = "4711-3/02"  # Supermarket
    sample_cnpj_data["cnae_fiscal_secundaria"] = []

    agent = DataCollectorAgent()
    result = await agent._fetch_emec_data("12345678000195", sample_cnpj_data)

    assert result is None


@pytest.mark.asyncio
async def test_fetch_emec_data_educational_cnae_returns_none(sample_cnpj_data):
    """Test that educational CNAE triggers e-MEC check (not implemented yet)"""
    # CNAE already educational in fixture
    agent = DataCollectorAgent()
    result = await agent._fetch_emec_data("12345678000195", sample_cnpj_data)

    # Should return None because e-MEC scraper not implemented yet
    assert result is None


@pytest.mark.asyncio
async def test_health_check(mocker):
    """Test health check for data sources"""
    # Mock successful API CNPJ call
    mocker.patch(
        "app.agents.data_collector.fetch_cnpj_data",
        return_value={"cnpj": "00000000000191"},
    )

    agent = DataCollectorAgent()
    health = await agent.health_check()

    assert health["api_cnpj"] == "available"
    assert health["emec"] == "not_implemented"


@pytest.mark.asyncio
async def test_health_check_api_cnpj_unavailable(mocker):
    """Test health check when API CNPJ is unavailable"""
    # Mock failed API CNPJ call
    mocker.patch(
        "app.agents.data_collector.fetch_cnpj_data",
        side_effect=ExternalAPIError("Timeout", api_name="API_CNPJ"),
    )

    agent = DataCollectorAgent()
    health = await agent.health_check()

    assert "unavailable" in health["api_cnpj"].lower()
