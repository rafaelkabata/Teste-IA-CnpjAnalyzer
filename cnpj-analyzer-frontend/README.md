# CNPJ Analyzer - Frontend

Interface simples e minimalista para análise de CNPJs.

## 🎨 Design

- Fundo branco
- Texto preto
- Interface limpa e direta
- Botão para salvar em PDF

## 🚀 Como Rodar

### 1. Instalar Dependências

```bash
npm install
```

### 2. Rodar Servidor de Desenvolvimento

```bash
npm run dev
```

### 3. Acessar Aplicação

Abra o navegador em:
```
http://localhost:3000
```

## 📋 Funcionalidades

- ✅ Campo de entrada com formatação automática de CNPJ
- ✅ Validação em tempo real
- ✅ Chamada para API backend
- ✅ Exibição de resultados completos
- ✅ Botão para gerar PDF (via impressão do navegador)

## 🔗 Configuração

O frontend se conecta ao backend em `http://localhost:8000` (configurado em `.env.local`).

Certifique-se que o backend está rodando antes de usar o frontend!

## 📦 Tecnologias

- Next.js 14.1.0
- React 18
- TypeScript
- Estilização inline (sem dependências CSS)
