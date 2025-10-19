"""
Script para gerar PDF resumido do README.md (máximo 6 páginas)
"""
import os
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Image, KeepTogether
)
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY


def create_summary_pdf(output_pdf: str):
    """
    Cria um PDF resumido do README com imagens (máximo 6 páginas)
    """
    # Criar PDF
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm
    )

    # Estilos
    styles = getSampleStyleSheet()

    # Estilos customizados
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#000000'),
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading1'],
        fontSize=14,
        textColor=colors.HexColor('#000000'),
        spaceAfter=8,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontSize=11,
        textColor=colors.HexColor('#333333'),
        spaceAfter=6,
        spaceBefore=10,
        fontName='Helvetica-Bold'
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['BodyText'],
        fontSize=9,
        textColor=colors.HexColor('#000000'),
        alignment=TA_JUSTIFY,
        spaceAfter=6,
        leading=12
    )

    list_style = ParagraphStyle(
        'List',
        parent=styles['BodyText'],
        fontSize=8,
        textColor=colors.HexColor('#000000'),
        spaceAfter=3,
        leftIndent=15,
        leading=10
    )

    # Lista de elementos
    story = []

    # PÁGINA 1: Título e Imagens
    story.append(Paragraph("CNPJ Analyzer IES", title_style))
    story.append(Paragraph(
        "Sistema Inteligente de Análise de CNPJ para Instituições de Ensino Superior",
        body_style
    ))
    story.append(Spacer(1, 0.3*cm))

    # Logo
    logo_path = Path("assets/logo.png")
    if logo_path.exists():
        try:
            logo = Image(str(logo_path), width=3*cm, height=3*cm, kind='proportional')
            story.append(logo)
            story.append(Spacer(1, 0.3*cm))
        except Exception as e:
            print(f"Aviso: Não foi possível carregar logo: {e}")

    # Screenshots (reduzidos)
    screenshot_files = [
        "assets/cnpj_init.png",
        "assets/cnpj_2.png",
        "assets/cnpj_3.png",
    ]

    for img_file in screenshot_files:
        img_path = Path(img_file)
        if img_path.exists():
            try:
                img = Image(str(img_path), width=14*cm, height=8*cm, kind='proportional')
                story.append(img)
                story.append(Spacer(1, 0.2*cm))
            except Exception as e:
                print(f"Aviso: Não foi possível carregar {img_file}: {e}")

    story.append(PageBreak())

    # PÁGINA 2: Visão Geral
    story.append(Paragraph("1. Visão Geral", h1_style))
    story.append(Paragraph(
        "Sistema baseado em arquitetura de IA multi-agente que automatiza a análise de viabilidade "
        "de parcerias com Instituições de Ensino Superior (IES). Reduz tempo de análise de 30 minutos "
        "para menos de 30 segundos.",
        body_style
    ))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph("Componentes Principais:", h2_style))
    components = [
        "API REST (FastAPI) - Endpoints /analyze, /reports",
        "Analysis Orchestrator (LangGraph) - Orquestração de agentes",
        "Data Collector Agent - Coleta dados de ReceitaWS e e-MEC",
        "Risk Analyzer Agent - Calcula score 0-100 com 8 métricas",
        "Decision Engine - Gera decisões com IA (Claude Haiku) ou Templates"
    ]
    for comp in components:
        story.append(Paragraph(f"- {comp}", list_style))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Tecnologias:", h2_style))
    techs = [
        "Backend: Python 3.11+, FastAPI, LangChain, LangGraph",
        "Frontend: Next.js 14, React 18, TypeScript",
        "Database: PostgreSQL 15+, SQLAlchemy",
        "IA: Claude Haiku (opcional), Modo Template (padrão)",
        "Scraping: Playwright (e-MEC)",
        "PDF: ReportLab"
    ]
    for tech in techs:
        story.append(Paragraph(f"- {tech}", list_style))

    story.append(PageBreak())

    # PÁGINA 3: Instalação
    story.append(Paragraph("2. Instalação Rápida", h1_style))

    story.append(Paragraph("Pré-requisitos:", h2_style))
    prereqs = [
        "Python 3.11+ e pip",
        "Node.js 18+ e npm",
        "PostgreSQL 15+ (ou Supabase gratuito)",
        "API Keys (opcional): Anthropic ou OpenAI para modo LLM"
    ]
    for prereq in prereqs:
        story.append(Paragraph(f"- {prereq}", list_style))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Windows - Método Rápido (start.bat):", h2_style))
    story.append(Paragraph(
        "1. Clone o repositório: git clone https://github.com/rafaelkabata/Teste-IA-CnpjAnalyzer.git",
        list_style
    ))
    story.append(Paragraph("2. Configure .env (copie .env.example)", list_style))
    story.append(Paragraph("3. Instale backend: pip install -r requirements.txt", list_style))
    story.append(Paragraph("4. Instale Playwright: playwright install chromium", list_style))
    story.append(Paragraph("5. Instale frontend: cd cnpj-analyzer-frontend && npm install", list_style))
    story.append(Paragraph("6. Execute: start.bat (inicia backend porta 8000 + frontend porta 3000)", list_style))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Modo LLM (Opcional):", h2_style))
    story.append(Paragraph(
        "Sistema funciona SEM API Keys usando templates. Para usar IA: adicione ANTHROPIC_API_KEY "
        "ou OPENAI_API_KEY no arquivo .env e reinicie.",
        body_style
    ))

    story.append(PageBreak())

    # PÁGINA 4: Arquitetura e Métricas
    story.append(Paragraph("3. Arquitetura de Agentes", h1_style))

    story.append(Paragraph("Agent 1 - Data Collector:", h2_style))
    story.append(Paragraph(
        "Coleta dados de ReceitaWS (cadastrais) e e-MEC (credenciamento). Tratamento de falhas com "
        "circuit breaker e retry com backoff exponencial.",
        body_style
    ))

    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("Agent 2 - Risk Analyzer:", h2_style))
    story.append(Paragraph("8 Metricas Ponderadas (Score Total 0-100):", body_style))
    metrics = [
        "Situacao Cadastral (25 pts) - ATIVA=100, outras=BLOQUEIO",
        "Tempo de Registro (10 pts) - maior que 10 anos=100, menor que 1 ano=0",
        "Capital Social (15 pts) - maior que R$500k=100, menor que R$50k=0",
        "Natureza Juridica (10 pts) - S.A.=100, LTDA=80",
        "Match CNAE (15 pts) - Educacional=100, sem match=BLOQUEIO",
        "Credenciamento e-MEC (15 pts) - Ativa=100, sem=0",
        "Qualidade Contato (5 pts) - Email+Tel=100",
        "Situacao Especial (5 pts) - Falencia/Recup.Judicial=BLOQUEIO"
    ]
    for metric in metrics:
        story.append(Paragraph(f"- {metric}", list_style))

    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("Agent 3 - Decision Engine:", h2_style))
    story.append(Paragraph(
        "Modo Template (padrao, sem API Keys): Justificativas estruturadas baseadas em thresholds. "
        "Modo LLM (opcional): Claude Haiku para justificativas elaboradas. "
        "Classificacao: APROVADO (maior ou igual 80), ATENCAO (60-79), REPROVADO (menor que 60).",
        body_style
    ))

    story.append(PageBreak())

    # PÁGINA 5: Estratégia e Custos
    story.append(Paragraph("4. Estratégia de Análise", h1_style))

    story.append(Paragraph("Regras de Bloqueio (Score=0 automático):", h2_style))
    blocks = [
        "Situacao diferente de ATIVA (BAIXADA, NULA, INAPTA, SUSPENSA)",
        "Situacao Especial: Falencia, Liquidacao, Intervencao, Recuperacao Judicial",
        "Sem CNAE educacional (8511, 8512, 8513)"
    ]
    for block in blocks:
        story.append(Paragraph(f"- {block}", list_style))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Fluxo de Decisao:", h2_style))
    story.append(Paragraph(
        "1. Analise Quantitativa: Calcula score 0-100, aplica bloqueios. "
        "2. Analise Qualitativa: LLM/Template gera justificativa. "
        "3. Consolidacao: Se bloqueio=True -&gt; REPROVADO, senao score maior ou igual 80 -&gt; APROVADO.",
        body_style
    ))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("5. Custos e Performance", h1_style))
    story.append(Paragraph("Estimativa Mensal (100 analises/dia):", h2_style))
    costs = [
        "Claude Haiku: $0.38/mes (~1.5M tokens)",
        "ReceitaWS API: Gratuito",
        "e-MEC scraping: ~$2-5/mes (computacional)",
        "PostgreSQL (Supabase): Gratuito (tier 500MB)",
        "Hosting (Railway): $5/mes (hobby tier)",
        "TOTAL: ~$5-10/mes"
    ]
    for cost in costs:
        story.append(Paragraph(f"- {cost}", list_style))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Metricas de Sucesso:", h2_style))
    success = [
        "Tempo de analise: menor que 30 segundos (vs. 30 min manual)",
        "Disponibilidade: maior que 99% uptime",
        "Custo operacional: menor que $10/mes (ate 3k analises)",
        "Precisao: maior que 90% concordancia com analise humana"
    ]
    for s in success:
        story.append(Paragraph(f"- {s}", list_style))

    story.append(PageBreak())

    # PÁGINA 6: Observabilidade e Contato
    story.append(Paragraph("6. Observabilidade", h1_style))

    story.append(Paragraph("Rastreabilidade:", h2_style))
    story.append(Paragraph(
        "Logging estruturado (structlog) com JSON. Database persistence de todas análises, prompts e "
        "responses LLM. Versionamento de prompts no Git. Health checks (/health endpoint).",
        body_style
    ))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("Monitoramento:", h2_style))
    monitoring = [
        "Sentry: Error tracking e performance monitoring",
        "Metricas: Latencia, taxa de erro, custo por analise",
        "Alertas: ReceitaWS indisponivel, e-MEC bloqueio, LLM timeout"
    ]
    for mon in monitoring:
        story.append(Paragraph(f"- {mon}", list_style))

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("7. Deploy", h1_style))
    story.append(Paragraph("Recomendacoes:", h2_style))
    deploy = [
        "Backend: Railway (free tier) ou Render",
        "Frontend: Vercel (otimizado para Next.js)",
        "Database: Supabase (PostgreSQL gratuito)",
        "Comando: railway up (apos configurar Railway CLI)"
    ]
    for d in deploy:
        story.append(Paragraph(f"- {d}", list_style))

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Contato", h1_style))
    story.append(Paragraph("Autor: Rafael Kabata", body_style))
    story.append(Paragraph("GitHub: github.com/rafaelkabata/Teste-IA-CnpjAnalyzer", body_style))
    story.append(Paragraph("Email: rafaelkabata@icloud.com", body_style))

    story.append(Spacer(1, 0.5*cm))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=7,
        textColor=colors.gray,
        alignment=TA_CENTER
    )
    story.append(Paragraph(
        "Documento gerado automaticamente - CNPJ Analyzer v2.0",
        footer_style
    ))

    # Gerar PDF
    try:
        doc.build(story)
        print(f"PDF gerado com sucesso: {output_pdf}")

        # Verificar número de páginas
        import PyPDF2
        with open(output_pdf, 'rb') as f:
            pdf = PyPDF2.PdfReader(f)
            num_pages = len(pdf.pages)
            print(f"Total de paginas: {num_pages}")
            if num_pages > 6:
                print("AVISO: PDF tem mais de 6 paginas!")
    except Exception as e:
        print(f"Erro ao gerar PDF: {e}")


if __name__ == '__main__':
    create_summary_pdf('README.pdf')
