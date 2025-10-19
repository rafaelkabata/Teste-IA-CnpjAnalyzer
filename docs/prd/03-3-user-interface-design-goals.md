# 3. User Interface Design Goals

## 3.1 Overall UX Vision

The CNPJ Analyzer interface should feel fast, professional, and trustworthy - reflecting Principia's brand as a modern fintech. The analysis workflow must be dead simple: paste CNPJ → click analyze → view results. Real-time progress indicators build confidence during the 10-30 second processing time. Results are presented with clear visual hierarchy: classification badge (color-coded), risk score (large number), metric breakdown (collapsible table), and justification text (readable paragraph). The PDF download is prominently featured as the primary output artifact.

**Key Assumption**: Users are internal Principia analysts who understand risk metrics - interface prioritizes efficiency over explanatory content.

## 3.2 Key Interaction Paradigms

- **Single-page workflow**: No navigation required for core analysis task
- **Optimistic progress**: Show incremental progress (Data collection → Risk analysis → Report generation) rather than generic spinner
- **Immediate feedback**: Form validation on CNPJ input (format check, duplicate detection)
- **Download-first**: PDF download button is primary CTA after analysis completes
- **History sidebar**: Collapsible recent analyses list for quick re-access

## 3.3 Core Screens and Views

1. **Analysis Input Screen** (Home)
   - CNPJ input field (auto-formats as user types: XX.XXX.XXX/XXXX-XX)
   - "Analisar CNPJ" primary button
   - Recent analyses sidebar (collapsed by default on mobile)

2. **Analysis Progress Screen**
   - Animated progress indicator with stage labels
   - Current stage highlighted (Coletando dados → Analisando riscos → Gerando relatório)
   - Estimated time remaining

3. **Results Display Screen**
   - Classification badge (APROVADO/APROVADO COM RESSALVAS/ATENÇÃO/REPROVADO) with color
   - Risk score (large, centered number out of 100)
   - "Baixar PDF Completo" download button (primary CTA)
   - Collapsible metric breakdown table (8 metrics with scores)
   - Justification text section
   - CNPJ data summary (razão social, situação cadastral, capital social)
   - "Nova Análise" button to reset

4. **Recent Analyses History** (Sidebar/Modal)
   - List of last 50 analyses with CNPJ, date, classification
   - Click to re-view results or re-download PDF

## 3.4 Accessibility

**WCAG AA compliance required** for web interface:
- Keyboard navigation support for all interactive elements
- Screen reader labels for all form inputs and buttons
- Sufficient color contrast (4.5:1 minimum) for classification badges
- Focus indicators on all focusable elements
- Alt text for Principia logo

**Assumption**: Internal tool usage justifies AA (not AAA) standard.

## 3.5 Branding

- **Principia Educação logo**: Provided as PNG/SVG asset, displayed in header of both web interface and PDF reports
- **Color palette**: Primary brand colors used for classification badges (green/yellow/orange/red) and CTAs - exact hex values to be provided by design team
- **Typography**: Modern sans-serif (Inter or similar) for web, professional serif (Georgia or similar) for PDF body text
- **Tone**: Professional, confident, data-driven - no playful elements

**Assumption**: Principia brand assets will be provided before UI development begins.

## 3.6 Target Device and Platforms

**Web Responsive** (desktop-first with mobile optimization):
- **Primary**: Desktop browsers (Chrome, Firefox, Edge) at 1920x1080 and 1366x768
- **Secondary**: Tablet (iPad) in landscape mode
- **Tertiary**: Mobile (iOS/Android) in portrait mode with simplified layout

**Rationale**: Internal analysts primarily use desktop workstations, but mobile support enables field analysis scenarios.

---
