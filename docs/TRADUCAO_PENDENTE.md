# 📝 Tradução de Documentação Pendente

**Status:** Lista de arquivos .md em inglês que precisam ser traduzidos para PT-BR

---

## 🎯 Arquivos Prioritários para Tradução

### Alta Prioridade (Usar diariamente)

1. **README.md** (raiz do projeto)
   - Atual: Inglês
   - Conteúdo: Visão geral do projeto, instalação, quick start
   - Linhas: 227

2. **QUICK_START.md**
   - Atual: Inglês
   - Conteúdo: Guia rápido de início
   - Verificar se existe

3. **cnpj-analyzer-frontend/README.md**
   - Atual: Inglês
   - Conteúdo: Documentação do frontend
   - Verificar conteúdo

### Média Prioridade (Documentação técnica)

4. **docs/api-specification.md**
   - Atual: Inglês
   - Conteúdo: Especificação da API

5. **docs/architecture.md**
   - Atual: Inglês
   - Conteúdo: Arquitetura do backend

6. **docs/frontend-architecture.md**
   - Atual: Inglês
   - Conteúdo: Arquitetura do frontend

7. **docs/brief.md**
   - Atual: Inglês
   - Conteúdo: Brief do projeto

8. **docs/coding-standards.md**
   - Atual: Inglês
   - Conteúdo: Padrões de código

9. **docs/error-handling.md**
   - Atual: Inglês
   - Conteúdo: Tratamento de erros

10. **docs/metric-6-improvements.md**
    - Atual: Inglês
    - Conteúdo: Melhorias da métrica 6

### Baixa Prioridade (README auxiliares)

11. **tests/fixtures/README.md**
12. **assets/README.md**
13. **cnpj-analyzer-frontend/public/images/README.md**

---

## ✅ Arquivos JÁ em Português

- ✅ **docs/MELHORIAS_UX_ERRORS.md** (Português)
- ✅ **docs/OBSERVABILIDADE.md** (Português)
- ✅ **docs/OBSERVABILIDADE_QUICK_REFERENCE.md** (Português)
- ✅ **docs/QUICK_START_MELHORIAS.md** (Português)
- ✅ **docs/RESUMO_IMPLEMENTACAO.md** (Português)
- ✅ **docs/como-adicionar-logo.md** (Português)
- ✅ **docs/emec-scraper-windows-issue.md** (Português - parcial)

---

## 📋 Arquivos de Configuração (Não traduzir)

Manter em inglês (padrão da indústria):
- .bmad-core/**/*.md (configurações do BMAD)
- .claude/**/*.md (configurações do Claude)
- .pytest_cache/**
- node_modules/**

---

## 🔧 Como Traduzir

### Opção 1: Manual (Recomendado para arquivos importantes)

```bash
# 1. Abrir arquivo
code README.md

# 2. Traduzir seções principais:
- Headers (##)
- Introdução
- Instruções de instalação
- Exemplos

# 3. Manter em inglês:
- Comandos bash/código
- Nomes de tecnologias
- URLs
```

### Opção 2: Script Python (Para volume)

```python
# Já criado em: translate_docs.py
python translate_docs.py
```

**Nota:** Script básico - revisar traduções manualmente!

### Opção 3: Ferramentas Online

1. **DeepL** (melhor qualidade)
   - https://www.deepl.com/translator
   - Copiar/colar seções
   - Revisar tradução

2. **Google Translate**
   - Mais rápido, menos preciso
   - Bom para rascunho inicial

---

## 📝 Guia de Tradução

### Traduzir

```
Overview → Visão Geral
Quick Start → Início Rápido
Prerequisites → Pré-requisitos
Installation → Instalação
Configuration → Configuração
Running → Executando
Testing → Testes
Deployment → Deploy
Features → Funcionalidades
Architecture → Arquitetura
Contributing → Contribuindo
License → Licença
Support → Suporte
```

### Manter em Inglês

```
Framework
Stack
API
Endpoint
Backend
Frontend
Build
Deploy
Coverage
Database
Repository
```

### Exemplos de Tradução

**Antes:**
```markdown
## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15.x
```

**Depois:**
```markdown
## Início Rápido

### Pré-requisitos

- Python 3.11+
- PostgreSQL 15.x
```

---

## ⚠️ Cuidados

1. **Não traduzir código:**
   ```bash
   # ✅ Manter assim
   pip install -r requirements.txt

   # ❌ NÃO fazer
   pip instalar -r requisitos.txt
   ```

2. **Não traduzir nomes de arquivos/diretórios:**
   ```
   ✅ app/main.py
   ❌ aplicativo/principal.py
   ```

3. **Não traduzir termos técnicos estabelecidos:**
   ```
   ✅ endpoint, API, backend
   ❌ ponto final, IPA, back-final
   ```

4. **Manter comentários em código:**
   ```python
   # ✅ OK traduzir
   # Valida CNPJ antes de processar

   # ✅ Mas código em inglês
   def validate_cnpj(cnpj: str) -> bool:
   ```

---

## 🎯 Próximos Passos

### Prioridade Imediata

1. [ ] Traduzir README.md principal
2. [ ] Traduzir QUICK_START.md
3. [ ] Traduzir cnpj-analyzer-frontend/README.md

### Segunda Fase

4. [ ] Traduzir docs/architecture.md
5. [ ] Traduzir docs/api-specification.md
6. [ ] Traduzir docs/brief.md

### Terceira Fase

7. [ ] Revisar todas as traduções
8. [ ] Garantir consistência de termos
9. [ ] Atualizar links internos

---

## 📊 Estatísticas

| Categoria | Total | Português | Inglês | % Traduzido |
|-----------|-------|-----------|--------|-------------|
| **Principais** | 13 | 7 | 6 | 54% |
| **Técnicos** | 6 | 0 | 6 | 0% |
| **Auxiliares** | 3 | 1 | 2 | 33% |
| **TOTAL** | 22 | 8 | 14 | 36% |

---

## 💡 Dica

Para traduzir rapidamente usando Claude:

```
Prompt: "Traduza este arquivo .md de inglês para português BR,
mantendo comandos, código e termos técnicos em inglês.
Preserve a formatação markdown."

[Cole o conteúdo do arquivo]
```

---

**Última Atualização:** 2025-10-18
**Responsável:** Equipe de Documentação
