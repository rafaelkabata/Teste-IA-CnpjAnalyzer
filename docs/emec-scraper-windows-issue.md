# e-MEC Scraper - Problema no Windows

## Problema Identificado

O scraper do e-MEC está falhando no Windows devido a uma limitação do Playwright com `asyncio.create_subprocess_exec()`:

```
NotImplementedError
File "...\asyncio\base_events.py", line 524, in _make_subprocess_transport
    raise NotImplementedError
```

## Por que isso acontece?

1. O Playwright tenta iniciar um processo do Chromium usando `asyncio.create_subprocess_exec()`
2. No Windows, o loop de eventos padrão do asyncio (`ProactorEventLoop`) não suporta subprocessos
3. Isso resulta em `NotImplementedError`

## Situação Atual

- ✅ **API CNPJA**: Funcionando perfeitamente
- ❌ **e-MEC Scraper**: Falhando no Windows
- ⚠️ **Circuit Breaker**: Após 3 falhas consecutivas, para de tentar por 5 minutos
- ✅ **Sistema continua funcionando**: O e-MEC é opcional, análises continuam normalmente

## Soluções

### Opção 1: Usar ProactorEventLoop com política SelectorEventLoop (Recomendado para desenvolvimento)

Adicionar no início do `app/main.py`:

```python
import sys
import asyncio

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
```

**Prós**: Resolve o problema temporariamente
**Contras**: Pode ter problemas de performance no Windows

### Opção 2: Desabilitar e-MEC temporariamente

Modificar `app/agents/data_collector.py` para pular o e-MEC no Windows:

```python
import sys

async def _fetch_emec_data(self, cnpj: str, cnpj_data: dict[str, Any]) -> dict[str, Any] | None:
    # Skip e-MEC on Windows due to Playwright limitations
    if sys.platform == 'win32':
        self.logger.info("emec_skipped_on_windows", cnpj=cnpj)
        return None

    # ... resto do código
```

### Opção 3: Usar Docker (Recomendado para produção)

O scraper funciona perfeitamente em containers Linux. Use Docker Compose para rodar o backend.

### Opção 4: Dados mockados para desenvolvimento

Criar dados fictícios do e-MEC para testes no Windows.

## Recomendação

Para **desenvolvimento no Windows**: Use a Opção 2 (desabilitar e-MEC)
Para **produção**: Use a Opção 3 (Docker com Linux)

## Status do requirements.txt

✅ O Playwright já está incluído no `requirements.txt` (linha 33)
✅ Após instalação do Python package, executar: `playwright install chromium`

## Notas

- O sistema foi projetado com "graceful degradation"
- Análises continuam funcionando sem dados do e-MEC
- A métrica #6 (e-MEC Credentials) usa valores padrão quando não há dados
- Isso está documentado no código como comportamento esperado
