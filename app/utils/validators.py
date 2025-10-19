"""
Validation utilities for CNPJ and other data
"""
import re
from typing import Tuple


def validate_cnpj(cnpj: str) -> bool:
    """
    Validate CNPJ format (14 digits).

    Args:
        cnpj: CNPJ string (numeric only, 14 digits)

    Returns:
        True if valid, False otherwise

    Example:
        >>> validate_cnpj("12345678000195")
        True
        >>> validate_cnpj("123456")
        False
    """
    result, _ = validate_cnpj_with_details(cnpj)
    return result


def validate_cnpj_with_details(cnpj: str) -> Tuple[bool, str]:
    """
    Validate CNPJ format with detailed error messages.

    Args:
        cnpj: CNPJ string (may contain formatting)

    Returns:
        Tuple of (is_valid, error_message)
        - If valid: (True, "")
        - If invalid: (False, "detailed error message")

    Example:
        >>> validate_cnpj_with_details("123")
        (False, "CNPJ deve ter exatamente 14 dígitos. Você forneceu 3 dígitos.")
    """
    if not cnpj or not isinstance(cnpj, str):
        return False, "CNPJ não pode ser vazio ou nulo."

    # Remove non-numeric characters
    cnpj_clean = re.sub(r"\D", "", cnpj)

    # Check if empty after cleaning
    if not cnpj_clean:
        return False, "CNPJ deve conter apenas números. Nenhum dígito válido encontrado."

    # Must be exactly 14 digits
    if len(cnpj_clean) != 14:
        if len(cnpj_clean) < 14:
            return False, f"CNPJ muito curto. Esperado 14 dígitos, fornecido {len(cnpj_clean)} dígito(s)."
        else:
            return False, f"CNPJ muito longo. Esperado 14 dígitos, fornecido {len(cnpj_clean)} dígitos."

    # Must be numeric
    if not cnpj_clean.isdigit():
        return False, "CNPJ deve conter apenas números."

    # Check if all digits are the same (invalid CNPJ)
    if cnpj_clean == cnpj_clean[0] * 14:
        return False, f"CNPJ inválido. Todos os dígitos são iguais ({cnpj_clean[0]})."

    # Calculate verification digits
    def calculate_digit(cnpj_partial: str, weights: list[int]) -> int:
        total = sum(int(digit) * weight for digit, weight in zip(cnpj_partial, weights))
        remainder = total % 11
        return 0 if remainder < 2 else 11 - remainder

    # First verification digit
    weights_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    digit_1 = calculate_digit(cnpj_clean[:12], weights_1)

    if int(cnpj_clean[12]) != digit_1:
        formatted = format_cnpj(cnpj_clean)
        return False, f"CNPJ inválido ({formatted}). Dígito verificador incorreto."

    # Second verification digit
    weights_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    digit_2 = calculate_digit(cnpj_clean[:13], weights_2)

    if int(cnpj_clean[13]) != digit_2:
        formatted = format_cnpj(cnpj_clean)
        return False, f"CNPJ inválido ({formatted}). Dígito verificador incorreto."

    return True, ""


def sanitize_cnpj(cnpj: str) -> str:
    """
    Remove non-numeric characters from CNPJ.

    Args:
        cnpj: CNPJ string (may contain dots, slashes, hyphens)

    Returns:
        Clean CNPJ with only numeric characters

    Example:
        >>> sanitize_cnpj("12.345.678/0001-95")
        "12345678000195"
    """
    return re.sub(r"\D", "", cnpj)


def format_cnpj(cnpj: str) -> str:
    """
    Format CNPJ for display (XX.XXX.XXX/XXXX-XX).

    Args:
        cnpj: CNPJ string (14 numeric digits)

    Returns:
        Formatted CNPJ string

    Example:
        >>> format_cnpj("12345678000195")
        "12.345.678/0001-95"
    """
    cnpj_clean = sanitize_cnpj(cnpj)

    if len(cnpj_clean) != 14:
        return cnpj  # Return as-is if invalid

    return f"{cnpj_clean[:2]}.{cnpj_clean[2:5]}.{cnpj_clean[5:8]}/{cnpj_clean[8:12]}-{cnpj_clean[12:]}"
