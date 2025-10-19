# 9. Epic 4: Web Interface & User Experience

**Epic Goal**: Deliver a responsive web interface that enables Principia analysts to efficiently perform CNPJ analyses by providing a simple input form, real-time progress tracking, comprehensive results display with PDF download, and a history of recent analyses for quick re-access.

## Story 4.1: Create CNPJ Input Form with Validation

**As a** risk analyst,
**I want** a web form to enter CNPJs with automatic formatting and validation,
**so that** I can quickly initiate analyses without errors.

### Acceptance Criteria

1. Homepage (`/`) displays centered form with: CNPJ input field (text input, large font), "Analisar CNPJ" primary button (green background, white text)
2. Input field auto-formats CNPJ as user types: XX.XXX.XXX/XXXX-XX (adds dots, slashes, dashes)
3. Client-side validation: input must be exactly 14 digits (ignoring formatting), displays error message "CNPJ inválido" below field if invalid
4. Submit button disabled until valid CNPJ entered (gray background when disabled)
5. Form submission triggers API call to `POST /api/analyze` with CNPJ in request body: `{"cnpj": "12345678000195"}`
6. Loading state: button shows spinner and text "Analisando..." while API call in progress
7. Error handling: if API returns 404 (CNPJ not found), display error message "CNPJ não encontrado na base de dados"
8. Keyboard accessibility: Enter key submits form, Tab key navigates between input and button

## Story 4.2: Implement Real-Time Progress Tracking UI

**As a** risk analyst,
**I want** to see real-time progress during analysis,
**so that** I know the system is working and can estimate completion time.

### Acceptance Criteria

1. Progress component displays 3 stages with icons: "Coletando dados" (📡), "Analisando riscos" (🔍), "Gerando relatório" (📄)
2. Current stage highlighted with PRIMARY_GREEN color and animated pulse effect
3. Completed stages show checkmark icon (✓) in green
4. Pending stages show grayed-out icons
5. Progress component positioned below form during analysis
6. Backend API endpoint `GET /api/analyze/{analysis_id}/status` returns: `{"stage": "data_collection|risk_analysis|report_generation", "status": "in_progress|completed", "progress_percentage": 0-100}`
7. Frontend polls status endpoint every 2 seconds until status="completed"
8. Estimated time remaining displayed: "Tempo estimado: ~15 segundos" (calculated from average completion times)

## Story 4.3: Create Results Display Screen with Classification and Metrics

**As a** risk analyst,
**I want** to see comprehensive analysis results on screen,
**so that** I can review the decision and supporting metrics before downloading PDF.

### Acceptance Criteria

1. Results screen displays: Classification badge (large, centered, color-coded), total risk score ("{score}/100" in 36pt), "Baixar PDF Completo" button (primary CTA)
2. If `requires_manual_review=True`, display warning banner: "⚠ Esta análise requer revisão manual por analista" (orange background)
3. Collapsible metric breakdown table (initially collapsed): 8 metrics with columns (Metric Name, Score, Weight), expand/collapse button ("Ver detalhes dos critérios")
4. Justification section: "Justificativa" header, justification text (readable font, 1.5 line spacing)
5. CNPJ data summary: Razão Social, CNPJ (formatted), Situação Cadastral, Capital Social (formatted)
6. "Nova Análise" button at bottom (secondary button, resets to input form)
7. Results screen responsive: desktop (2-column layout for metrics/data), mobile (single column, stacked sections)
8. Animations: fade-in for classification badge, slide-up for metric table on expand

## Story 4.4: Implement PDF Download Functionality

**As a** risk analyst,
**I want** to download the complete PDF report,
**so that** I can share it with stakeholders and maintain records.

### Acceptance Criteria

1. "Baixar PDF Completo" button triggers download of PDF file from `GET /api/reports/{report_id}`
2. Downloaded filename: `analise-{cnpj}-{YYYYMMDD}.pdf` (e.g., `analise-12345678000195-20251017.pdf`)
3. Button shows loading state during download: spinner + "Baixando..." text
4. Success feedback: browser initiates file download, button shows checkmark (✓) for 2 seconds
5. Error handling: if download fails (network error, expired report), display error toast: "Erro ao baixar PDF. Tente novamente."
6. Download button remains accessible after initial download (allows re-download)
7. Mobile optimization: download button full-width on mobile devices
8. Accessibility: button includes aria-label="Baixar relatório PDF completo"

## Story 4.5: Implement Recent Analyses History Sidebar

**As a** risk analyst,
**I want** to view my recent CNPJ analyses,
**so that** I can quickly re-access previous results without re-running analyses.

### Acceptance Criteria

1. History sidebar positioned on right side of screen (collapsed by default on mobile)
2. Toggle button (hamburger icon) opens/closes sidebar with slide-in animation
3. Sidebar displays last 50 analyses: CNPJ (formatted, partially masked: XX.XXX.XXX/****-**), timestamp (relative: "5 min atrás", "2 horas atrás"), classification badge (small, color-coded)
4. Click on history item navigates to results screen for that analysis (loads from backend: `GET /api/analyses/{analysis_id}`)
5. History persists across page refreshes (fetched from backend: `GET /api/analyses/history`)
6. If no history, display: "Nenhuma análise recente" placeholder
7. History items sorted by timestamp (most recent first)
8. Keyboard accessibility: arrow keys navigate history list, Enter key selects item

## Story 4.6: Implement Authentication and User Session Management

**As a** Principia administrator,
**I want** the web interface to require authentication,
**so that** only authorized analysts can access CNPJ analysis functionality.

### Acceptance Criteria

1. Login page (`/login`) displays: Email input, Password input, "Entrar" button, Principia logo
2. Authentication uses JWT tokens: `POST /api/auth/login` returns `{"access_token": "...", "expires_in": 3600}`
3. JWT token stored in httpOnly cookie for security
4. Protected routes (`/`, `/analysis/*`) redirect to `/login` if no valid token present
5. Logout button in header: clears JWT cookie and redirects to login page
6. Token refresh: if token expires during session, automatically refresh using `POST /api/auth/refresh` (returns new token)
7. Error handling: invalid credentials display "Email ou senha incorretos" message
8. Password field uses type="password" with show/hide toggle button

## Story 4.7: Add Error Handling and User Feedback Throughout Interface

**As a** risk analyst,
**I want** clear error messages and loading states throughout the interface,
**so that** I understand what's happening and can recover from errors.

### Acceptance Criteria

1. Toast notification component implemented for error/success messages (auto-dismiss after 5 seconds, dismissible with X button)
2. API error handling: 400 (invalid CNPJ) → "CNPJ inválido", 404 (not found) → "CNPJ não encontrado", 429 (rate limit) → "Limite de requisições atingido. Aguarde 1 minuto.", 500 (server error) → "Erro no servidor. Tente novamente."
3. Network error handling: offline/timeout → "Sem conexão com o servidor. Verifique sua internet."
4. Loading skeletons displayed while fetching data (results screen, history sidebar)
5. Empty states: no history → placeholder message, no results → "Nenhum resultado disponível"
6. Form validation errors displayed inline below input fields (red text, small font)
7. Retry button for failed operations: "Tentar novamente" (appears after error toast)
8. Accessibility: error messages announced by screen readers (aria-live="polite")

## Story 4.8: Optimize Frontend Performance and Mobile Responsiveness

**As a** mobile user,
**I want** the web interface to load quickly and work smoothly on my phone,
**so that** I can perform analyses on the go.

### Acceptance Criteria

1. Initial page load (homepage) completes in <2 seconds on 3G connection (Lighthouse Performance score ≥90)
2. React Query (TanStack Query) implemented for API calls with caching (5-minute cache for analysis results)
3. Images optimized: Principia logo served as WebP format with PNG fallback, lazy loading for non-critical images
4. Mobile responsive breakpoints: 320px (small mobile), 768px (tablet), 1024px (desktop)
5. Mobile optimizations: sidebar converts to full-screen modal, buttons full-width, font sizes adjusted (minimum 16px for inputs to prevent zoom on iOS)
6. Touch targets minimum 44×44px for all interactive elements (WCAG 2.1 guideline)
7. PWA capabilities: service worker caches static assets, app installable on mobile home screen, offline fallback page
8. Performance monitoring: Web Vitals tracked (LCP <2.5s, FID <100ms, CLS <0.1)

---
