"""
Script para traduzir arquivos .md de inglês para português BR
Traduz apenas os arquivos principais do projeto (exclui node_modules, .bmad-core, etc.)
"""
import os
import re
from pathlib import Path

# Dicionário de traduções comuns
TRANSLATIONS = {
    # Headers
    "# CNPJ Analyzer IES - Backend": "# CNPJ Analyzer IES - Backend",
    "## Overview": "## Visão Geral",
    "## Tech Stack": "## Stack Tecnológico",
    "## Quick Start": "## Início Rápido",
    "## Prerequisites": "## Pré-requisitos",
    "## Installation": "## Instalação",
    "## Configuration": "## Configuração",
    "## Running the Application": "## Executando a Aplicação",
    "## API Documentation": "## Documentação da API",
    "## Testing": "## Testes",
    "## Deployment": "## Deploy",
    "## Features": "## Funcionalidades",
    "## Architecture": "## Arquitetura",
    "## Contributing": "## Contribuindo",
    "## License": "## Licença",
    "## Support": "## Suporte",

    # Common phrases
    "Clone the repository": "Clone o repositório",
    "Create virtual environment": "Crie o ambiente virtual",
    "Install dependencies": "Instale as dependências",
    "Using Poetry (recommended):": "Usando Poetry (recomendado):",
    "Using pip:": "Usando pip:",
    "Set up environment variables": "Configure as variáveis de ambiente",
    "Run database migrations": "Execute as migrações do banco de dados",
    "Start the development server": "Inicie o servidor de desenvolvimento",
    "Run tests": "Execute os testes",
    "Build for production": "Build para produção",

    # Technical terms (keep most in English or translate carefully)
    "Automated CNPJ analysis system": "Sistema automatizado de análise de CNPJ",
    "Educational Institutions": "Instituições de Ensino",
    "multi-agent AI architecture": "arquitetura de IA multi-agente",
    "professional PDF reports": "relatórios PDF profissionais",
}

def translate_line(line: str) -> str:
    """
    Traduz uma linha usando o dicionário de traduções
    """
    for eng, ptbr in TRANSLATIONS.items():
        if eng in line:
            line = line.replace(eng, ptbr)
    return line

def should_translate_file(file_path: Path) -> bool:
    """
    Verifica se o arquivo deve ser traduzido
    """
    # Excluir node_modules, .next, .bmad-core, .claude
    exclude_patterns = [
        'node_modules',
        '.next',
        '.bmad-core',
        '.claude',
        '.pytest_cache'
    ]

    path_str = str(file_path)
    for pattern in exclude_patterns:
        if pattern in path_str:
            return False

    # Incluir apenas arquivos principais
    include_files = [
        'README.md',
        'QUICK_START.md',
        'docs/api-specification.md',
        'docs/architecture.md',
        'docs/brief.md',
        'docs/coding-standards.md',
        'docs/error-handling.md',
        'docs/frontend-architecture.md',
        'docs/metric-6-improvements.md',
        'tests/fixtures/README.md',
        'assets/README.md',
        'cnpj-analyzer-frontend/README.md',
        'cnpj-analyzer-frontend/public/images/README.md',
    ]

    for include_file in include_files:
        if path_str.endswith(include_file):
            return True

    return False

def translate_file(file_path: Path):
    """
    Traduz um arquivo .md
    """
    print(f"Traduzindo: {file_path}")

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Traduzir linha por linha
        lines = content.split('\n')
        translated_lines = [translate_line(line) for line in lines]
        translated_content = '\n'.join(translated_lines)

        # Salvar
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(translated_content)

        print(f"  ✓ Traduzido")

    except Exception as e:
        print(f"  ✗ Erro: {e}")

def main():
    """
    Função principal
    """
    base_path = Path(__file__).parent

    # Encontrar todos os arquivos .md
    md_files = list(base_path.rglob('*.md'))

    # Filtrar arquivos para traduzir
    files_to_translate = [f for f in md_files if should_translate_file(f)]

    print(f"Encontrados {len(files_to_translate)} arquivos para traduzir\n")

    for file_path in files_to_translate:
        translate_file(file_path)

    print(f"\n✓ Tradução concluída!")
    print(f"Total de arquivos traduzidos: {len(files_to_translate)}")

if __name__ == '__main__':
    main()
