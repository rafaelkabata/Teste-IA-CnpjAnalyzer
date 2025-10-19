# CNPJ Analyzer IES - Documento de Arquitetura Frontend

**Versão:** 2.0.0
**Última Atualização:** 2025-10-19
**Proprietário do Documento:** Time de Arquitetura (Winston)

---

## Histórico de Mudanças

| Data | Versão | Descrição | Autor |
|------|---------|-------------|--------|
| 2025-10-17 | 1.0 | Arquitetura frontend inicial para CNPJ Analyzer IES MVP | Winston (Architect) |
| 2025-10-19 | 2.0.0 | Tradução para português brasileiro | Time de Arquitetura |

---

## Introdução

Este documento descreve a arquitetura frontend para **CNPJ Analyzer IES**, uma aplicação web responsiva construída com Next.js 14+ que fornece aos analistas da Principia uma interface intuitiva para análise de CNPJ. Esta arquitetura se integra com a API REST do backend (documentada em [Backend Architecture](./architecture.md)) para entregar resultados de análise em tempo real e relatórios PDF.

**Relação com a Arquitetura Backend:**
Este documento de arquitetura frontend deve ser usado em conjunto com o [Documento de Arquitetura Backend](./architecture.md). Todos os contratos de API e modelos de dados são definidos na arquitetura backend.

### Template Inicial

**Next.js 14+ App Router** - Next.js moderno com Server Components e App Router (sem Pages Router)
- Template: `npx create-next-app@latest cnpj-analyzer-frontend --typescript --tailwind --app`
- Pré-configurado: TypeScript, Tailwind CSS, ESLint, App Router

---

## Arquitetura de Alto Nível

### Resumo Técnico

O frontend do CNPJ Analyzer é uma aplicação **Next.js 14+ App Router** com TypeScript, utilizando componentes Shadcn/ui e TailwindCSS para estilização. Implementa um fluxo de trabalho de página única (entrada de CNPJ → rastreamento de progresso → exibição de resultados) com React Query para gerenciamento de estado da API, autenticação JWT via httpOnly cookies e performance otimizada visando pontuações Lighthouse 90+. A arquitetura prioriza a experiência do desenvolvedor (DX) com clientes API type-safe, padrões de composição de componentes e tratamento abrangente de erros.

### Visão Geral de Alto Nível

**Estilo Arquitetural:** Single Page Application com Renderização Server-Side (SSR) e Client Components para interatividade

**Características Principais:**
- **App Router (Next.js 14+):** Roteamento moderno com Server Components por padrão
- **Renderização Híbrida:** Server Components para conteúdo estático, Client Components para UI interativa
- **Comunicação API:** Chamadas REST API via React Query (TanStack Query)
- **Autenticação:** Tokens JWT armazenados em httpOnly cookies, gerenciados via API routes
- **Gerenciamento de Estado:** React Query para estado do servidor, React Context para estado do cliente (mínimo)
- **Estilização:** TailwindCSS + biblioteca de componentes Shadcn/ui

**Fluxo Principal do Usuário:**
1. Usuário acessa a página inicial (Server Component renderiza o layout)
2. Usuário insere CNPJ no formulário (Client Component)
3. Formulário envia → POST /api/analyze → exibe indicador de progresso
4. Faz polling GET /api/analyze/{id}/status a cada 2s (React Query)
5. Quando completo, exibe resultados com botão de download PDF
6. Usuário pode acessar barra lateral de histórico (últimas 50 análises)

**Decisões Arquiteturais Principais:**

1. **App Router em vez de Pages Router**
   - **Por quê:** App Router é o futuro do Next.js, habilita Server Components, melhor DX
   - **Trade-off:** API mais nova (menos respostas no Stack Overflow) mas melhor performance e DX

2. **Shadcn/ui em vez de Material-UI**
   - **Por quê:** Componentes copy-paste (sem bloat no bundle), totalmente customizável, design moderno
   - **Alternativa:** Material-UI rejeitado devido ao tamanho grande do bundle e estilização opinativa

3. **React Query em vez de Redux**
   - **Por quê:** Feito para busca de dados assíncrona, cache automático, updates otimistas, menos boilerplate
   - **Alternativa:** Redux rejeitado - exagero para este caso de uso (estado do cliente mínimo)

4. **httpOnly Cookies em vez de localStorage para JWT**
   - **Por quê:** Imune a ataques XSS, mais seguro para tokens de autenticação
   - **Trade-off:** Requer API routes server-side para gerenciamento de cookies

---

### Diagrama de Projeto de Alto Nível

```mermaid
graph TB
    subgraph "Browser"
        Pages[Next.js Pages<br/>Server Components]
        Components[Client Components<br/>Interactive UI]
        RQ[React Query<br/>API State Management]
    end

    subgraph "Next.js Server"
        APIRoutes[API Routes<br/>Middleware Layer]
        Auth[Auth Logic<br/>JWT Cookies]
    end

    subgraph "External Backend"
        Backend[FastAPI Backend<br/>REST API]
    end

    Pages --> Components
    Components --> RQ
    RQ --> APIRoutes
    APIRoutes --> Auth
    APIRoutes --> Backend
    Auth --> Backend

    Components -.->|Optimistic Updates| RQ
    RQ -.->|Cache| Components
```

---

## Stack de Tecnologia

### Tabela de Stack de Tecnologia

| Categoria | Tecnologia | Versão | Propósito | Justificativa |
|----------|-----------|---------|---------|-----------|
| **Framework** | Next.js | 14.1.0 | Framework React | App Router, Server Components, otimização integrada, melhor DX da classe |
| **Linguagem** | TypeScript | 5.3.3 | Type safety | Captura erros em tempo de compilação, melhor suporte IDE, alinha com backend |
| **Componentes UI** | Shadcn/ui | Latest | Biblioteca de componentes | Componentes copy-paste, sem bloat no bundle, customização completa, design moderno |
| **Estilização** | TailwindCSS | 3.4.1 | CSS utility-first | Desenvolvimento rápido de UI, sistema de design consistente, bundle de produção minúsculo |
| **Gerenciamento de Estado** | React Query (TanStack Query) | 5.17.19 | Estado do servidor | Melhor busca de dados da classe, cache, updates otimistas, refetching automático |
| **Formulários** | React Hook Form | 7.50.0 | Gerenciamento de formulários | Performático, re-renders mínimos, excelente suporte a validação |
| **Validação** | Zod | 3.22.4 | Validação de schema | TypeScript-first, validação em runtime, integra com React Hook Form |
| **Cliente HTTP** | Fetch API (nativo) | - | Requisições API | Integrado, sem deps extras, funciona com React Query |
| **Ícones** | Lucide React | 0.323.0 | Biblioteca de ícones | Moderna, tree-shakeable, consistente com Shadcn/ui |
| **Formatação de Data** | date-fns | 3.3.1 | Utilitários de data | Leve, tree-shakeable, API simples |
| **Animações** | Framer Motion | 11.0.3 | Animações UI | Transições suaves, suporte a gestos, performance otimizada |
| **Visualizador PDF** | Browser nativo | - | Exibição PDF | Nenhuma biblioteca necessária - use <object> ou download |
| **Testes** | Jest | 29.7.0 | Testes unitários | Padrão para React, snapshot testing, mocking |
| **Testes** | React Testing Library | 14.1.2 | Testes de componentes | Testes centrados no usuário, incentiva componentes acessíveis |
| **Testes E2E** | Playwright | 1.41.0 | Testes end-to-end | Rápido, confiável, suporte multi-browser |
| **Linting** | ESLint | 8.56.0 | Code linting | Config otimizada para Next.js, captura erros comuns |
| **Formatação** | Prettier | 3.2.4 | Formatação de código | Zero config, integra com ESLint, estilo consistente |
| **Ferramenta de Build** | Turbopack (Next.js built-in) | - | Dev server | 700x mais rápido que Webpack (padrão Next.js) |

**Ferramentas de Desenvolvimento:**
- **TypeScript Plugin:** @typescript-eslint/eslint-plugin
- **Tailwind Plugin:** prettier-plugin-tailwindcss (ordena classes automaticamente)
- **MSW (Mock Service Worker):** 2.1.2 - Mock API em testes e desenvolvimento

---

## Modelos de Dados (Frontend)

Os modelos de dados do frontend **devem corresponder** aos modelos Pydantic do backend. Use interfaces TypeScript geradas a partir da especificação OpenAPI do backend.

### Tipos Principais

**Da API Backend (veja Arquitetura Backend):**

```typescript
// CNPJ Data (corresponde ao CNPJData do backend)
interface CNPJData {
  cnpj: string;
  razao_social: string;
  nome_fantasia?: string;
  situacao_cadastral: 'ATIVA' | 'INAPTA' | 'SUSPENSA' | 'BAIXADA' | 'NULA';
  data_inicio_atividade: string; // ISO date
  capital_social: string; // Decimal as string
  natureza_juridica: string;
  porte?: string;
  cnae_fiscal_principal: string;
  cnae_fiscal_secundaria: string[];
  email?: string;
  telefone?: string;
  logradouro?: string;
  numero?: string;
  municipio: string;
  uf: string;
  cep?: string;
  situacao_especial?: string;
  data_situacao_especial?: string;
}

// Metric Result
interface MetricResult {
  metric_name: string;
  score: number;
  max_score: number;
  weight: number;
  details: Record<string, any>;
  requires_manual_review: boolean;
}

// Risk Analysis Result
interface RiskAnalysisResult {
  analysis_id: string;
  cnpj: string;
  total_score: number;
  max_possible_score: number;
  metric_results: MetricResult[];
  requires_manual_review: boolean;
  analyzed_at: string; // ISO datetime
}

// Final Decision
interface FinalDecision {
  analysis_id: string;
  cnpj_data: CNPJData;
  risk_analysis: RiskAnalysisResult;
  classification: 'APROVADO' | 'APROVADO COM RESSALVAS' | 'ATENÇÃO' | 'REPROVADO';
  classification_color: 'green' | 'yellow' | 'orange' | 'red';
  justification: string;
  pdf_report_url?: string;
  created_at: string;
}

// Analysis Status (para polling)
interface AnalysisStatus {
  stage: 'data_collection' | 'risk_analysis' | 'report_generation';
  status: 'in_progress' | 'completed' | 'failed';
  progress_percentage: number;
  error?: string;
}

// History Item
interface AnalysisHistoryItem {
  analysis_id: string;
  cnpj: string; // Masked: XX.XXX.XXX/****-**
  timestamp: string;
  classification: string;
  score: number;
}

// API Error
interface APIError {
  error: {
    code: string;
    message: string;
    details?: Record<string, any>;
  };
}
```

**Tipos Específicos do Frontend:**

```typescript
// Form state
interface CNPJFormData {
  cnpj: string; // User input (may be formatted or not)
}

// UI state
interface ToastNotification {
  id: string;
  type: 'success' | 'error' | 'info' | 'warning';
  message: string;
  duration: number;
}
```

---

## Arquitetura de Componentes

### Hierarquia de Componentes

```
app/
├── layout.tsx (Root Layout - Server Component)
│   └── Providers (Client - React Query, Auth Context)
│
├── page.tsx (Home - Server Component wrapper)
│   └── AnalysisWorkflow (Client Component)
│       ├── CNPJInputForm
│       ├── ProgressIndicator
│       └── ResultsDisplay
│           ├── ClassificationBadge
│           ├── ScoreDisplay
│           ├── MetricBreakdownTable
│           ├── JustificationSection
│           └── PDFDownloadButton
│
├── login/page.tsx (Login Page - Server)
│   └── LoginForm (Client)
│
└── components/ (Reusable Components)
    ├── ui/ (Shadcn/ui components)
    │   ├── button.tsx
    │   ├── input.tsx
    │   ├── card.tsx
    │   ├── badge.tsx
    │   ├── table.tsx
    │   └── toast.tsx
    ├── layout/
    │   ├── Header.tsx
    │   ├── Sidebar.tsx (History)
    │   └── Footer.tsx
    └── features/
        ├── CNPJInputForm.tsx
        ├── ProgressIndicator.tsx
        ├── ResultsDisplay.tsx
        └── HistorySidebar.tsx
```

### Componentes Principais

**1. CNPJInputForm** (Client Component)
- React Hook Form + validação Zod
- Formata CNPJ automaticamente enquanto o usuário digita (XX.XXX.XXX/XXXX-XX)
- Valida checksum do CNPJ antes de enviar
- Estado desabilitado enquanto análise está em progresso

**2. ProgressIndicator** (Client Component)
- 3 estágios: Coleta de Dados → Análise de Risco → Geração de Relatório
- Barra de progresso animada com Framer Motion
- Faz polling do status do backend a cada 2s com React Query

**3. ResultsDisplay** (Client Component)
- Badge de classificação (colorido com Tailwind)
- Exibição de pontuação grande (36pt)
- Tabela de métricas expansível (Shadcn/ui Accordion)
- Seção de texto de justificativa
- Botão de download PDF

**4. HistorySidebar** (Client Component)
- Últimas 50 análises (infinite scroll com React Query)
- Clique para carregar análise anterior
- Animação slide-in (Framer Motion)

**5. Header** (Server Component)
- Logo da Principia
- Informações do usuário + botão de logout (se autenticado)
- Responsivo mobile (menu hamburger)

---

## Integração com API

### Configuração React Query

**Localização:** `lib/api/query-client.ts`

```typescript
import { QueryClient } from '@tanstack/react-query';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      cacheTime: 10 * 60 * 1000, // 10 minutes
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});
```

### Cliente API

**Localização:** `lib/api/client.ts`

```typescript
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

async function apiRequest<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    credentials: 'include', // Include cookies for JWT
  });

  if (!response.ok) {
    const error: APIError = await response.json();
    throw new Error(error.error.message);
  }

  return response.json();
}

// API methods
export const api = {
  analyze: (cnpj: string) =>
    apiRequest<{ analysis_id: string }>('/analyze', {
      method: 'POST',
      body: JSON.stringify({ cnpj }),
    }),

  getStatus: (analysisId: string) =>
    apiRequest<AnalysisStatus>(`/analyze/${analysisId}/status`),

  getResult: (analysisId: string) =>
    apiRequest<FinalDecision>(`/analyses/${analysisId}`),

  getHistory: () =>
    apiRequest<{ analyses: AnalysisHistoryItem[] }>('/analyses/history'),

  downloadPDF: (reportId: string) =>
    fetch(`${API_BASE_URL}/reports/${reportId}`, { credentials: 'include' }),

  login: (email: string, password: string) =>
    apiRequest<{ access_token: string }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
};
```

### Hooks React Query

**Localização:** `hooks/useAnalysis.ts`

```typescript
export function useAnalyzeСNPJ() {
  return useMutation({
    mutationFn: api.analyze,
    onSuccess: (data) => {
      // Start polling status
      queryClient.invalidateQueries(['analysis-status', data.analysis_id]);
    },
  });
}

export function useAnalysisStatus(analysisId: string | null) {
  return useQuery({
    queryKey: ['analysis-status', analysisId],
    queryFn: () => api.getStatus(analysisId!),
    enabled: !!analysisId,
    refetchInterval: (data) =>
      data?.status === 'in_progress' ? 2000 : false, // Poll every 2s
  });
}

export function useAnalysisHistory() {
  return useQuery({
    queryKey: ['analysis-history'],
    queryFn: api.getHistory,
  });
}
```

---

## Roteamento e Páginas

### Estrutura do App Router

```
app/
├── layout.tsx              # Root layout (auth check, providers)
├── page.tsx                # Home (analysis workflow)
├── login/
│   └── page.tsx            # Login page
└── api/                    # API routes (server-side)
    └── auth/
        └── [...nextauth].ts # NextAuth.js config (optional)
```

### Fluxo de Autenticação

**Usando httpOnly Cookies:**

1. Usuário faz login via `/login`
2. API route chama backend `POST /auth/login`
3. Backend retorna JWT access_token
4. API route do frontend define httpOnly cookie
5. Todas as requisições subsequentes incluem cookie automaticamente
6. Middleware verifica cookie em rotas protegidas

**Middleware** (`middleware.ts`):
```typescript
export function middleware(request: NextRequest) {
  const token = request.cookies.get('auth-token');

  if (!token && !request.nextUrl.pathname.startsWith('/login')) {
    return NextResponse.redirect(new URL('/login', request.url));
  }
}

export const config = {
  matcher: ['/((?!api|_next/static|_next/image|favicon.ico|login).*)'],
};
```

---

## Estilização e Sistema de Design

### Configuração Tailwind

**Arquivo:** `tailwind.config.ts`

```typescript
export default {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // Principia brand colors (TBD by design team)
        primary: {
          green: '#10B981',
          yellow: '#F59E0B',
          orange: '#F97316',
          red: '#EF4444',
        },
      },
    },
  },
  plugins: [require('tailwindcss-animate')],
};
```

### Componentes Shadcn/ui

**Instalação:**
```bash
npx shadcn-ui@latest init
npx shadcn-ui@latest add button input card badge table toast
```

**Componentes a usar:**
- Button (CTA primário, ações secundárias)
- Input (campo de formulário CNPJ)
- Card (container de resultados)
- Badge (badge de classificação)
- Table (detalhamento de métricas)
- Toast (notificações de erro/sucesso)
- Accordion (métricas expansíveis)

---

## Tratamento de Erros e Estados de Carregamento

### Error Boundaries

**Componente:** `components/ErrorBoundary.tsx`

```typescript
'use client';

export function ErrorBoundary({ children }: { children: React.ReactNode }) {
  return (
    <ErrorBoundaryImpl
      fallback={<ErrorFallback />}
      onError={(error) => console.error('Error:', error)}
    >
      {children}
    </ErrorBoundaryImpl>
  );
}
```

### Estados de Carregamento

- **Suspense boundaries** para Server Components
- **Skeleton loaders** (Shadcn/ui) para dados assíncronos
- **Updates otimistas** com React Query

### Notificações Toast

**Hook:** `hooks/useToast.ts` (Shadcn/ui built-in)

Uso:
```typescript
const { toast } = useToast();

toast({
  title: 'Análise completa',
  description: 'CNPJ analisado com sucesso',
  variant: 'success',
});
```

---

## Otimização de Performance

### Code Splitting

- **Dynamic imports** para componentes pesados
- **Route-based splitting** (automático com App Router)

### Otimização de Imagem

- Use componente Next.js `<Image>` para logo da Principia
- Formato WebP com fallback PNG

### Análise de Bundle

```bash
npm run build
npm run analyze
```

**Meta:** <100KB bundle inicial, <50KB chunks de rota

### Metas Lighthouse (Story 4.8)

- Performance: ≥90
- Acessibilidade: ≥90 (WCAG AA)
- Melhores Práticas: ≥90
- SEO: ≥90

---

## Estratégia de Testes

### Testes Unitários (Jest + RTL)

**Teste:** `components/CNPJInputForm.test.tsx`

```typescript
test('validates CNPJ format', () => {
  render(<CNPJInputForm />);
  const input = screen.getByLabelText('CNPJ');

  fireEvent.change(input, { target: { value: '123' } });
  expect(screen.getByText('CNPJ inválido')).toBeInTheDocument();
});
```

### Testes E2E (Playwright)

**Teste:** `e2e/analysis-flow.spec.ts`

```typescript
test('complete analysis flow', async ({ page }) => {
  await page.goto('/');
  await page.fill('[name="cnpj"]', '12.345.678/0001-95');
  await page.click('button:has-text("Analisar CNPJ")');

  await expect(page.locator('text=Coletando dados')).toBeVisible();
  await expect(page.locator('text=APROVADO')).toBeVisible({ timeout: 30000 });
  await page.click('button:has-text("Baixar PDF")');
});
```

### Mocking de API (MSW)

**Configuração:** `mocks/handlers.ts`

```typescript
export const handlers = [
  http.post('/api/analyze', () => {
    return HttpResponse.json({ analysis_id: 'mock-id-123' });
  }),

  http.get('/api/analyze/:id/status', () => {
    return HttpResponse.json({
      stage: 'completed',
      status: 'completed',
      progress_percentage: 100,
    });
  }),
];
```

---

## Segurança

### Sanitização de Input

- Validação de CNPJ (formato + checksum)
- Proteção XSS (React auto-escapa)
- Tokens CSRF (Next.js built-in)

### Autenticação

- JWT em httpOnly cookies (imune a XSS)
- Lógica de refresh de token (refresh token de 7 dias)
- Logout limpa cookies

### Content Security Policy

**Configuração Next.js:** `next.config.js`

```javascript
const securityHeaders = [
  { key: 'X-Frame-Options', value: 'DENY' },
  { key: 'X-Content-Type-Options', value: 'nosniff' },
  { key: 'Referrer-Policy', value: 'origin-when-cross-origin' },
];
```

---

## Deploy

**Plataforma:** Vercel (tier gratuito)

**Variáveis de Ambiente:**
- `NEXT_PUBLIC_API_URL` - URL base da API Backend
- `AUTH_SECRET` - Secret NextAuth (se usar NextAuth)

**Comando de Build:** `npm run build`
**Output:** Estático + serverless functions (híbrido)

**CI/CD:** GitHub Actions (lint → test → deploy)

---

## Árvore de Arquivos

```
cnpj-analyzer-frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx
│   ├── login/page.tsx
│   └── api/auth/[...auth].ts
├── components/
│   ├── ui/ (Shadcn/ui)
│   ├── layout/
│   └── features/
├── lib/
│   ├── api/
│   │   ├── client.ts
│   │   └── query-client.ts
│   └── utils.ts
├── hooks/
│   ├── useAnalysis.ts
│   └── useToast.ts
├── types/
│   └── api.ts (TypeScript interfaces)
├── public/
│   └── logo-principia.svg
├── e2e/
│   └── analysis-flow.spec.ts
├── .env.example
├── next.config.js
├── tailwind.config.ts
├── tsconfig.json
└── package.json
```

---

## Próximos Passos

1. **Inicializar repositório** (Story 1.2)
2. **Configurar Shadcn/ui** (`npx shadcn-ui@latest init`)
3. **Criar componentes de layout** (Header, Footer)
4. **Implementar autenticação** (página de Login + middleware)
5. **Construir fluxo de análise** (Form → Progress → Results)

**Timeline:** Epic 4 (~1-2 semanas, paralelo ao desenvolvimento backend)

**Integração:** Use MSW para mockar API backend até que o backend esteja pronto

---

_Fim do Documento de Arquitetura Frontend_

**Versão:** 2.0.0
**Referências:** Backend Architecture, PRD v1.1 Epic 4
**Contato:** Winston (Architect)
