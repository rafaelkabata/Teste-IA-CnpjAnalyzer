"""
Script para gerar PDF do README.md com imagens locais
"""
import re
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Image, Table, TableStyle, Preformatted
)
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY


def parse_markdown_to_pdf(markdown_file: str, output_pdf: str):
    """
    Converte README.md para PDF com imagens locais
    """
    # Ler README
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Substituir links de imagens do GitHub por paths locais
    content = re.sub(
        r'!\[.*?\]\(https://github\.com/rafaelkabata/Teste-IA-CnpjAnalyzer/blob/main/assets/(.*?)\)',
        r'![]\(assets/\1)',
        content
    )

    # Criar PDF
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    # Estilos
    styles = getSampleStyleSheet()

    # Estilos customizados
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#000000'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    heading1_style = ParagraphStyle(
        'CustomHeading1',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#000000'),
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold'
    )

    heading2_style = ParagraphStyle(
        'CustomHeading2',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#333333'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )

    heading3_style = ParagraphStyle(
        'CustomHeading3',
        parent=styles['Heading3'],
        fontSize=12,
        textColor=colors.HexColor('#555555'),
        spaceAfter=8,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )

    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=10,
        textColor=colors.HexColor('#000000'),
        alignment=TA_JUSTIFY,
        spaceAfter=8,
        leading=14
    )

    code_style = ParagraphStyle(
        'CustomCode',
        parent=styles['Code'],
        fontSize=8,
        fontName='Courier',
        textColor=colors.HexColor('#333333'),
        backColor=colors.HexColor('#f5f5f5'),
        leftIndent=20,
        rightIndent=20,
        spaceAfter=10,
        spaceBefore=5
    )

    # Lista de elementos do PDF
    story = []

    # Processar markdown linha por linha
    lines = content.split('\n')
    i = 0
    in_code_block = False
    code_block = []

    while i < len(lines):
        line = lines[i].strip()

        # Ignorar linha vazia se não estiver em bloco de código
        if not line and not in_code_block:
            story.append(Spacer(1, 0.1*inch))
            i += 1
            continue

        # Bloco de código
        if line.startswith('```'):
            if in_code_block:
                # Fim do bloco
                code_text = '\n'.join(code_block)
                if code_text.strip():
                    # Limitar largura do código
                    code_para = Preformatted(
                        code_text[:2000],  # Limitar caracteres
                        code_style,
                        maxLineLength=80
                    )
                    story.append(code_para)
                code_block = []
                in_code_block = False
            else:
                in_code_block = True
            i += 1
            continue

        if in_code_block:
            code_block.append(line)
            i += 1
            continue

        # Imagem
        if line.startswith('!['):
            match = re.match(r'!\[.*?\]\((.*?)\)', line)
            if match:
                img_path = match.group(1)
                if Path(img_path).exists():
                    try:
                        img = Image(img_path, width=5*inch, height=3*inch)
                        story.append(img)
                        story.append(Spacer(1, 0.2*inch))
                    except:
                        pass
            i += 1
            continue

        # Títulos
        if line.startswith('# '):
            text = line[2:].strip()
            # Remover emojis e caracteres especiais problemáticos
            text = re.sub(r'[^\w\s\-_.,;:()\[\]{}]', '', text)
            story.append(Paragraph(text, title_style))
            i += 1
            continue

        if line.startswith('## '):
            text = line[3:].strip()
            text = re.sub(r'[^\w\s\-_.,;:()\[\]{}]', '', text)
            story.append(Paragraph(text, heading1_style))
            i += 1
            continue

        if line.startswith('### '):
            text = line[4:].strip()
            text = re.sub(r'[^\w\s\-_.,;:()\[\]{}]', '', text)
            story.append(Paragraph(text, heading2_style))
            i += 1
            continue

        if line.startswith('#### '):
            text = line[5:].strip()
            text = re.sub(r'[^\w\s\-_.,;:()\[\]{}]', '', text)
            story.append(Paragraph(text, heading3_style))
            i += 1
            continue

        # Lista
        if line.startswith('- ') or line.startswith('* '):
            text = line[2:].strip()
            # Escapar HTML
            text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            story.append(Paragraph(f'• {text}', body_style))
            i += 1
            continue

        # Lista numerada
        if re.match(r'^\d+\.\s', line):
            text = re.sub(r'^\d+\.\s', '', line).strip()
            text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            story.append(Paragraph(text, body_style))
            i += 1
            continue

        # Linha horizontal
        if line.startswith('---'):
            story.append(Spacer(1, 0.1*inch))
            i += 1
            continue

        # Texto normal
        if line:
            # Escapar HTML
            text = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            # Remover markdown de bold/italic simples
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
            # Limitar tamanho
            if len(text) > 500:
                text = text[:500] + '...'
            try:
                story.append(Paragraph(text, body_style))
            except:
                # Se falhar, adicionar como texto simples
                pass

        i += 1

    # Adicionar nota de rodapé
    story.append(PageBreak())
    story.append(Spacer(1, 0.5*inch))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.gray,
        alignment=TA_CENTER
    )
    story.append(Paragraph(
        'Documento gerado automaticamente a partir do README.md',
        footer_style
    ))
    story.append(Paragraph(
        'CNPJ Analyzer - Sistema de Análise Automatizada com IA Multi-Agente',
        footer_style
    ))

    # Gerar PDF
    doc.build(story)
    print(f"PDF gerado com sucesso: {output_pdf}")


if __name__ == '__main__':
    parse_markdown_to_pdf('README.md', 'README.pdf')
