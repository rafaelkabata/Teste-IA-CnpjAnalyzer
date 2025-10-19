"""
PDF Report Generator
Creates branded PDF reports using ReportLab
"""
import os
from datetime import datetime
from typing import Any

import structlog
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.config import settings

logger = structlog.get_logger()


class PDFReportGenerator:
    """
    Generates PDF reports for CNPJ analysis results.

    Uses ReportLab to create branded PDFs with Principia logo,
    metrics breakdown, classification, and recommendations.
    """

    def __init__(self):
        """Initialize PDF generator"""
        self.logger = logger.bind(generator="pdf")
        self.styles = getSampleStyleSheet()

        # Custom styles
        self.title_style = ParagraphStyle(
            "CustomTitle",
            parent=self.styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1a237e"),
            spaceAfter=30,
            alignment=1,  # Center
        )

        self.heading_style = ParagraphStyle(
            "CustomHeading",
            parent=self.styles["Heading2"],
            fontSize=16,
            textColor=colors.HexColor("#1a237e"),
            spaceBefore=20,
            spaceAfter=12,
        )

    def generate(self, analysis_result: dict[str, Any], output_path: str) -> str:
        """
        Generate PDF report from analysis result.

        Args:
            analysis_result: Complete analysis result from orchestrator
            output_path: Path where PDF should be saved

        Returns:
            Path to generated PDF file

        Example:
            >>> generator = PDFReportGenerator()
            >>> pdf_path = generator.generate(analysis_result, "/tmp/report.pdf")
        """
        cnpj = analysis_result.get("cnpj", "UNKNOWN")
        self.logger.info("pdf_generation_started", cnpj=cnpj, output_path=output_path)

        try:
            # Create PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=2 * cm,
                leftMargin=2 * cm,
                topMargin=2 * cm,
                bottomMargin=2 * cm,
            )

            # Build content
            story = []

            # Header with logo (if available)
            logo_path = settings.PRINCIPIA_LOGO_PATH
            self.logger.info("attempting_logo_load", path=logo_path, exists=os.path.exists(logo_path))

            if os.path.exists(logo_path):
                try:
                    # Auto-scale logo maintaining aspect ratio
                    logo = Image(logo_path, width=8 * cm, height=3 * cm, kind='proportional')
                    logo.hAlign = 'CENTER'
                    story.append(logo)
                    story.append(Spacer(1, 0.5 * cm))
                    self.logger.info("logo_loaded_successfully", path=logo_path)
                except Exception as e:
                    self.logger.error("logo_load_failed", path=logo_path, error=str(e), exc_info=True)
            else:
                self.logger.warning("logo_not_found", path=logo_path, cwd=os.getcwd())

            # Title
            title = Paragraph(
                "Relatório de Análise de CNPJ", self.title_style
            )
            story.append(title)
            story.append(Spacer(1, 0.5 * cm))

            # Company info section
            story.extend(self._build_company_section(analysis_result))

            # Classification section
            story.extend(self._build_classification_section(analysis_result))

            # Metrics section
            story.extend(self._build_metrics_section(analysis_result))

            # Decision section
            story.extend(self._build_decision_section(analysis_result))

            # Footer
            story.extend(self._build_footer(analysis_result))

            # Build PDF
            doc.build(story)

            self.logger.info("pdf_generated_successfully", cnpj=cnpj, path=output_path)
            return output_path

        except Exception as e:
            self.logger.error("pdf_generation_failed", cnpj=cnpj, error=str(e))
            raise

    def _build_company_section(self, result: dict[str, Any]) -> list:
        """Build company information section"""
        company_data = result.get("company_data", {})

        data = [
            ["CNPJ:", result.get("cnpj", "N/A")],
            ["Razão Social:", company_data.get("razao_social", "N/A")],
            ["Situação:", company_data.get("situacao_cadastral", "N/A")],
            ["Capital Social:", f"R$ {company_data.get('capital_social', '0')}"],
            [
                "Município/UF:",
                f"{company_data.get('municipio', 'N/A')}/{company_data.get('uf', 'N/A')}",
            ],
        ]

        table = Table(data, colWidths=[5 * cm, 12 * cm])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e3f2fd")),
                    ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1a237e")),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ]
            )
        )

        return [
            Paragraph("Dados da Empresa", self.heading_style),
            table,
            Spacer(1, 0.5 * cm),
        ]

    def _build_classification_section(self, result: dict[str, Any]) -> list:
        """Build classification section with score"""
        classification = result.get("classification", {})
        total_score = result.get("total_score", 0)

        level = classification.get("level", "DESCONHECIDO")
        description = classification.get("description", "")

        # Color based on level
        color_map = {
            "APROVADO": colors.HexColor("#4caf50"),
            "APROVADO COM RESSALVAS": colors.HexColor("#ff9800"),
            "ATENÇÃO": colors.HexColor("#ff5722"),
            "REPROVADO": colors.HexColor("#f44336"),
        }
        level_color = color_map.get(level, colors.grey)

        level_style = ParagraphStyle(
            "LevelStyle",
            parent=self.styles["Normal"],
            fontSize=20,
            textColor=level_color,
            fontName="Helvetica-Bold",
            alignment=1,
        )

        return [
            Paragraph("Classificação de Risco", self.heading_style),
            Paragraph(level, level_style),
            Paragraph(
                f"<b>Score Total:</b> {total_score} pontos", self.styles["Normal"]
            ),
            Paragraph(f"{description}", self.styles["Normal"]),
            Spacer(1, 0.5 * cm),
        ]

    def _build_metrics_section(self, result: dict[str, Any]) -> list:
        """Build metrics breakdown section"""
        metrics = result.get("risk_metrics", {})

        # Table header
        data = [["Métrica", "Score", "Peso", "Justificativa"]]

        # Metric rows
        for metric_name, metric_data in metrics.items():
            metric_label = metric_name.replace("metric_", "").replace("_", " ").title()
            data.append(
                [
                    metric_label,
                    str(metric_data.get("score", 0)),
                    str(metric_data.get("weight", 0)),
                    metric_data.get("justification", "N/A")[:60] + "...",
                ]
            )

        table = Table(data, colWidths=[4 * cm, 2 * cm, 2 * cm, 9 * cm])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a237e")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("ALIGN", (1, 0), (2, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f5f5")]),
                ]
            )
        )

        return [
            Paragraph("Detalhamento das Métricas", self.heading_style),
            table,
            Spacer(1, 0.5 * cm),
        ]

    def _build_decision_section(self, result: dict[str, Any]) -> list:
        """Build decision and recommendations section"""
        decision = result.get("decision", {})

        justification = decision.get("justification", "N/A")
        recommendations = decision.get("recommendations", [])
        approved = decision.get("approved", False)

        decision_text = "✓ APROVADO PARA PARCERIA" if approved else "✗ NÃO APROVADO"
        decision_style = ParagraphStyle(
            "DecisionStyle",
            parent=self.styles["Normal"],
            fontSize=14,
            textColor=colors.HexColor("#4caf50") if approved else colors.HexColor("#f44336"),
            fontName="Helvetica-Bold",
        )

        elements = [
            Paragraph("Decisão e Recomendações", self.heading_style),
            Paragraph(decision_text, decision_style),
            Spacer(1, 0.3 * cm),
            Paragraph("<b>Justificativa:</b>", self.styles["Normal"]),
            Paragraph(justification, self.styles["Normal"]),
            Spacer(1, 0.3 * cm),
            Paragraph("<b>Recomendações:</b>", self.styles["Normal"]),
        ]

        for rec in recommendations:
            elements.append(Paragraph(f"• {rec}", self.styles["Normal"]))

        elements.append(Spacer(1, 0.5 * cm))

        return elements

    def _build_footer(self, result: dict[str, Any]) -> list:
        """Build report footer"""
        completed_at = result.get("completed_at", datetime.now().isoformat())
        model_used = result.get("decision", {}).get("llm_model_used", "N/A")

        footer_style = ParagraphStyle(
            "Footer",
            parent=self.styles["Normal"],
            fontSize=8,
            textColor=colors.grey,
            alignment=1,
        )

        return [
            Spacer(1, 1 * cm),
            Paragraph("─" * 80, footer_style),
            Paragraph(
                f"Relatório gerado em {completed_at} | Modelo IA: {model_used}",
                footer_style,
            ),
            Paragraph(
                "Principia - Fintech especializada em Instituições de Ensino Superior",
                footer_style,
            ),
        ]
