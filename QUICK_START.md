# ⚡ QUICK START - Sistema Completo

## 🎯 Sistema Pronto!

✅ **Backend:** FastAPI com 3 agentes IA
✅ **Frontend:** Next.js interface minimalista
✅ **Ambos rodando!**

---

## 🌐 Acesse Agora

### Frontend (Use este!)
```
http://localhost:3000
```
👆 **Interface com campo de CNPJ e resultados**

### Backend API (Para desenvolvedores)
```
http://localhost:8000/docs
```
👆 **Swagger UI para testar API diretamente**

---

## 🧪 Teste Rápido

1. **Abra:** http://localhost:3000
2. **Digite:** `00000000000191`
3. **Clique:** "Analisar CNPJ"
4. **Aguarde:** ~2-5 segundos
5. **Veja:** Resultado completo!
6. **Baixe:** Clique em "📄 Salvar em PDF"

---

## 📊 O Que Você Verá

### Na Interface:
```
┌────────────────────────────────────┐
│ Digite aqui o CNPJ a consultar     │
│                                    │
│ [00.000.000/0001-91]              │
│                                    │
│ [    Analisar CNPJ    ]           │
└────────────────────────────────────┘

        ↓ Após análise ↓

┌────────────────────────────────────┐
│ Resultado da Análise               │
│                                    │
│ Dados da Empresa                   │
│ CNPJ: 00.000.000/0001-91          │
│ Razão Social: EMPRESA TESTE       │
│ Situação: ATIVA                    │
│                                    │
│ Classificação                      │
│ APROVADO (verde) ou REPROVADO (vermelho)
│ Score Total: 85 pontos            │
│                                    │
│ Justificativa                      │
│ (Texto completo gerado pelo AI)   │
│                                    │
│ Recomendações                      │
│ • Item 1                          │
│ • Item 2                          │
│ • Item 3                          │
│                                    │
│ [📄 Salvar em PDF]                │
└────────────────────────────────────┘
```

---

## 🔧 Servidores Rodando

### Backend (Terminal 1)
```bash
Porta: 8000
Status: ✅ Rodando
URL: http://localhost:8000
```

### Frontend (Terminal 2)
```bash
Porta: 3000
Status: ✅ Rodando
URL: http://localhost:3000
```

---

## 📝 CNPJs de Teste

| CNPJ | Descrição | Score |
|------|-----------|-------|
| `00000000000191` | Receita Federal | ~50-70 |
| `12345678000195` | APROVADO | ~98 |
| `98765432000111` | REPROVADO | ~20 |

---

## 🎨 Design da Interface

✅ **Fundo:** Branco puro
✅ **Texto:** Preto
✅ **Botões:** Preto com texto branco
✅ **Bordas:** Pretas simples
✅ **Sem cores chamativas:** Design minimalista
✅ **Formatação automática:** CNPJ formatado enquanto digita

---

## 📄 Gerando PDF

Quando clicar em "Salvar em PDF":

1. **Nova janela abre** com o relatório formatado
2. **Diálogo de impressão** aparece automaticamente
3. **Escolha "Salvar como PDF"** no destino
4. **Salve onde quiser!**

**Conteúdo do PDF:**
- ✅ Dados da empresa
- ✅ Classificação com cor
- ✅ Score detalhado
- ✅ Justificativa completa
- ✅ Recomendações
- ✅ Métricas detalhadas (todas as 8)
- ✅ Timestamp e rodapé

---

## 🚀 Arquitetura

```
┌──────────────────────────────────────┐
│         FRONTEND (Next.js)           │
│      http://localhost:3000           │
│                                      │
│  • Campo de entrada CNPJ            │
│  • Exibição de resultados           │
│  • Geração de PDF                    │
└──────────────┬───────────────────────┘
               │
               │ HTTP POST/GET
               │
┌──────────────▼───────────────────────┐
│       BACKEND (FastAPI)              │
│      http://localhost:8000           │
│                                      │
│  ┌───────────────────────────────┐  │
│  │  Data Collector Agent         │  │
│  │  • API CNPJ                   │  │
│  │  • e-MEC Scraper              │  │
│  └──────────┬────────────────────┘  │
│             │                        │
│  ┌──────────▼────────────────────┐  │
│  │  Risk Analyzer Agent          │  │
│  │  • 8 Metric Calculators       │  │
│  │  • Score Aggregator           │  │
│  └──────────┬────────────────────┘  │
│             │                        │
│  ┌──────────▼────────────────────┐  │
│  │  Decision Engine Agent        │  │
│  │  • Template Mode (default)    │  │
│  │  • Claude Haiku (opcional)    │  │
│  └───────────────────────────────┘  │
└──────────────────────────────────────┘
```

---

## 📚 Documentação Completa

- **[README.md](README.md)** - Setup backend
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Resumo completo
- **[START_HERE.md](START_HERE.md)** - Como rodar backend
- **[FRONTEND_START.md](FRONTEND_START.md)** - Como rodar frontend
- **[IMPROVEMENTS.md](IMPROVEMENTS.md)** - Melhorias implementadas
- **[docs/api-specification.md](docs/api-specification.md)** - API completa

---

## 🎉 Pronto para Usar!

**Acesse agora:** http://localhost:3000

**Digite um CNPJ e veja a mágica acontecer!** ✨

---

**Sistema desenvolvido para Principia Educação**
**Reduz análise de CNPJ de 30 minutos para <30 segundos**
