"""
Test script to demonstrate improved error messages
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.validators import validate_cnpj_with_details


def test_error_messages():
    """Test various CNPJ validation scenarios"""

    test_cases = [
        ("", "CNPJ vazio"),
        ("123", "CNPJ muito curto (3 dígitos)"),
        ("12345678901234567890", "CNPJ muito longo (20 dígitos)"),
        ("11111111111111", "Todos os dígitos iguais"),
        ("00000000000000", "Todos zeros"),
        ("12345678000100", "Dígito verificador inválido"),
        ("abc123def456gh", "Caracteres não numéricos"),
        ("12.345.678/0001-95", "CNPJ válido formatado"),
        ("11222333000181", "CNPJ válido sem formatação"),
    ]

    print("=" * 80)
    print("TESTE DE MENSAGENS DE ERRO - VALIDAÇÃO DE CNPJ")
    print("=" * 80)
    print()

    for cnpj_input, description in test_cases:
        is_valid, error_msg = validate_cnpj_with_details(cnpj_input)

        print(f"Caso: {description}")
        print(f"  Input: '{cnpj_input}'")
        print(f"  Válido: {is_valid}")

        if is_valid:
            print(f"  [OK] CNPJ valido!")
        else:
            print(f"  [ERRO] {error_msg}")

        print()


if __name__ == "__main__":
    test_error_messages()
