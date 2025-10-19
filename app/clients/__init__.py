"""External API clients"""
from app.clients.api_cnpj import APICNPJClient, fetch_cnpj_data

__all__ = ["APICNPJClient", "fetch_cnpj_data"]
