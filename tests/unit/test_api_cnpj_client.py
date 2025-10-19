"""
Unit tests for API CNPJ Client
"""
import pytest
from httpx import AsyncClient, Response

from app.clients.api_cnpj import APICNPJClient
from app.exceptions import ExternalAPIError, InvalidCNPJError, RateLimitError


@pytest.fixture
def mock_api_response():
    """Sample API CNPJ response"""
    return {
        "company": {
            "id": "12345678000195",
            "name": "UNIVERSIDADE EXEMPLO S.A.",
            "trade": "UNI EXEMPLO",
            "status": {"text": "ATIVA", "date": "2015-03-15"},
            "founded": "2015-03-15",
            "equity": 850000.0,
            "nature": {"text": "Sociedade Anônima Fechada"},
            "main_activity": {"code": "8532-5/00"},
            "side_activities": [{"code": "8533-3/00"}, {"code": "8599-6/04"}],
            "email": "contato@uniexemplo.edu.br",
            "phone": "(11) 3456-7890",
        },
        "address": {
            "street": "Rua Exemplo",
            "number": "123",
            "details": "Sala 456",
            "district": "Centro",
            "city": "São Paulo",
            "state": "SP",
            "zip": "01000-000",
        },
    }


@pytest.mark.asyncio
async def test_fetch_cnpj_data_success(mocker, mock_api_response):
    """Test successful CNPJ data fetch"""
    # Mock httpx response
    mock_response = mocker.Mock(spec=Response)
    mock_response.status_code = 200
    mock_response.json.return_value = mock_api_response

    mocker.patch.object(AsyncClient, "get", return_value=mock_response)

    async with APICNPJClient() as client:
        result = await client.fetch_cnpj_data("12345678000195")

    assert result["cnpj"] == "12345678000195"
    assert result["razao_social"] == "UNIVERSIDADE EXEMPLO S.A."
    assert result["situacao_cadastral"] == "ATIVA"
    assert result["capital_social"] == "850000.0"
    assert result["email"] == "contato@uniexemplo.edu.br"


@pytest.mark.asyncio
async def test_fetch_cnpj_data_invalid_cnpj():
    """Test that invalid CNPJ raises InvalidCNPJError"""
    async with APICNPJClient() as client:
        with pytest.raises(InvalidCNPJError):
            await client.fetch_cnpj_data("123456")  # Too short


@pytest.mark.asyncio
async def test_fetch_cnpj_data_rate_limit(mocker):
    """Test that 429 response raises RateLimitError"""
    mock_response = mocker.Mock(spec=Response)
    mock_response.status_code = 429
    mock_response.headers = {"Retry-After": "60"}

    mocker.patch.object(AsyncClient, "get", return_value=mock_response)

    async with APICNPJClient() as client:
        with pytest.raises(RateLimitError) as exc_info:
            await client.fetch_cnpj_data("00000000000191")

    assert exc_info.value.retry_after == 60


@pytest.mark.asyncio
async def test_fetch_cnpj_data_not_found(mocker):
    """Test that 404 response raises ExternalAPIError"""
    mock_response = mocker.Mock(spec=Response)
    mock_response.status_code = 404

    mocker.patch.object(AsyncClient, "get", return_value=mock_response)

    async with APICNPJClient() as client:
        with pytest.raises(ExternalAPIError) as exc_info:
            await client.fetch_cnpj_data("00000000000191")

    assert exc_info.value.status_code == 404
    assert "not found" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_fetch_cnpj_data_server_error(mocker):
    """Test that 500 response raises ExternalAPIError"""
    mock_response = mocker.Mock(spec=Response)
    mock_response.status_code = 500
    mock_response.text = "Internal Server Error"

    mocker.patch.object(AsyncClient, "get", return_value=mock_response)

    async with APICNPJClient() as client:
        with pytest.raises(ExternalAPIError) as exc_info:
            await client.fetch_cnpj_data("00000000000191")

    assert exc_info.value.status_code == 500


@pytest.mark.asyncio
async def test_transform_response():
    """Test response transformation"""
    client = APICNPJClient()
    raw_response = {
        "company": {
            "id": "12345678000195",
            "name": "TEST COMPANY",
            "status": {"text": "ATIVA"},
            "equity": 100000,
            "main_activity": {"code": "8532-5/00"},
            "side_activities": [],
        },
        "address": {"city": "São Paulo", "state": "SP"},
    }

    result = client._transform_response(raw_response)

    assert result["cnpj"] == "12345678000195"
    assert result["razao_social"] == "TEST COMPANY"
    assert result["situacao_cadastral"] == "ATIVA"
    assert result["capital_social"] == "100000"
    assert result["municipio"] == "São Paulo"
    assert result["uf"] == "SP"
