"""
Test script for Metric 6 (e-MEC Credentials) improvements
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.metrics.metric_6_emec_credentials import EmecCredentialsMetric


def test_metric_6():
    """Test Metric 6 with different scenarios"""
    metric = EmecCredentialsMetric()

    test_cases = [
        {
            "name": "Empresa NÃO educacional (comércio)",
            "cnpj_data": {
                "cnae_fiscal_principal": "4711-3",  # Comércio varejista
                "cnae_fiscal_secundaria": [],
            },
            "emec_data": None,
            "expected_score": 10,
            "expected_justification_contains": "não educacional"
        },
        {
            "name": "Empresa NÃO educacional (tecnologia)",
            "cnpj_data": {
                "cnae_fiscal_principal": "6201-5",  # Desenvolvimento de software
                "cnae_fiscal_secundaria": [],
            },
            "emec_data": None,
            "expected_score": 10,
            "expected_justification_contains": "não educacional"
        },
        {
            "name": "IES (CNAE 8532) SEM dados e-MEC",
            "cnpj_data": {
                "cnae_fiscal_principal": "8532-5",  # Educação superior
                "cnae_fiscal_secundaria": [],
            },
            "emec_data": None,
            "expected_score": -10,
            "expected_justification_contains": "sem dados no e-MEC"
        },
        {
            "name": "IES (CNAE 8533) SEM dados e-MEC",
            "cnpj_data": {
                "cnae_fiscal_principal": "4711-3",
                "cnae_fiscal_secundaria": ["8533-3"],  # Pós-graduação
            },
            "emec_data": None,
            "expected_score": -10,
            "expected_justification_contains": "sem dados no e-MEC"
        },
        {
            "name": "IES credenciada e ativa",
            "cnpj_data": {
                "cnae_fiscal_principal": "8532-5",
                "cnae_fiscal_secundaria": [],
            },
            "emec_data": {
                "credenciamento": "CREDENCIADA",
                "situacao": "EM_ATIVIDADE",
                "cursos_ativos": 15
            },
            "expected_score": 15,
            "expected_justification_contains": "credenciada"
        },
        {
            "name": "IES credenciada mas com situação irregular",
            "cnpj_data": {
                "cnae_fiscal_principal": "8532-5",
                "cnae_fiscal_secundaria": [],
            },
            "emec_data": {
                "credenciamento": "CREDENCIADA",
                "situacao": "EM_SUPERVISAO",
                "cursos_ativos": 5
            },
            "expected_score": 5,
            "expected_justification_contains": "irregular"
        },
        {
            "name": "IES descredenciada",
            "cnpj_data": {
                "cnae_fiscal_principal": "8532-5",
                "cnae_fiscal_secundaria": [],
            },
            "emec_data": {
                "credenciamento": "DESCREDENCIADA",
                "situacao": "INATIVA",
                "cursos_ativos": 0
            },
            "expected_score": -15,
            "expected_justification_contains": "descredenciada"
        },
    ]

    print("=" * 80)
    print("TESTE DA MÉTRICA 6 - e-MEC CREDENTIALS (MELHORADA)")
    print("=" * 80)
    print()

    passed = 0
    failed = 0

    for i, test_case in enumerate(test_cases, 1):
        print(f"Teste {i}: {test_case['name']}")
        print(f"  CNAE Principal: {test_case['cnpj_data'].get('cnae_fiscal_principal')}")
        print(f"  CNAE Secundaria: {test_case['cnpj_data'].get('cnae_fiscal_secundaria')}")
        print(f"  e-MEC Data: {'Sim' if test_case['emec_data'] else 'Não'}")

        result = metric.calculate(test_case["cnpj_data"], test_case["emec_data"])

        score = result["score"]
        justification = result["justification"]
        weighted_score = result["weighted_score"]

        print(f"  Score: {score} (esperado: {test_case['expected_score']})")
        print(f"  Weighted Score: {weighted_score}")
        print(f"  Justificativa: {justification}")

        # Verify results
        score_ok = score == test_case["expected_score"]
        justification_ok = test_case["expected_justification_contains"].lower() in justification.lower()

        if score_ok and justification_ok:
            print(f"  Status: [PASS]")
            passed += 1
        else:
            print(f"  Status: [FAIL]")
            if not score_ok:
                print(f"    - Score incorreto: esperado {test_case['expected_score']}, obtido {score}")
            if not justification_ok:
                print(f"    - Justificativa não contém: {test_case['expected_justification_contains']}")
            failed += 1

        print()

    print("=" * 80)
    print(f"RESULTADOS: {passed} passou, {failed} falhou de {len(test_cases)} testes")
    print("=" * 80)


if __name__ == "__main__":
    test_metric_6()
