from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import json
from typing import Dict, Any

class PDFReportGenerator:
    def __init__(self, output_path: str):
        self.doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=30,
            leftMargin=30,
            topMargin=30,
            bottomMargin=30,
        )
        self.story = []
        self.styles = getSampleStyleSheet()
        self.normal_style = self.styles["Normal"]
        self.title_style = self.styles["Title"]
        
    def create_comparison_report(self, data: Dict[str, Any]):
        comp_data = data.get("comparison", {})
        
        # 1. Title
        self.story.append(Paragraph("PDF Comparison Report", self.title_style))
        self.story.append(Spacer(1, 12))
        
        # 2. Similarity Score
        score = comp_data.get("similarity_score", 0)
        score_color = "green" if score >= 90 else "orange" if score >= 70 else "red"
        
        score_text = f"<b>Data Similarity Score: <font color='{score_color}'>{score}%</font></b>"
        self.story.append(Paragraph(score_text, self.styles["Heading2"]))
        self.story.append(Spacer(1, 12))

        # 3. Executive Summary
        self.story.append(Paragraph("<b>Executive Summary:</b>", self.styles["Heading3"]))
        summary_text = comp_data.get("executive_summary", "No summary provided.")
        self.story.append(Paragraph(summary_text, self.normal_style))
        self.story.append(Spacer(1, 20))
        
        # 4. Discrepancy Tables
        tables = comp_data.get("discrepancy_tables", [])
        
        if not tables:
             self.story.append(Paragraph("No structured tables found for comparison.", self.normal_style))

        for t_data in tables:
            title = t_data.get("title", "Comparison Table")
            self.story.append(Paragraph(f"<b>{title}</b>", self.styles["Heading3"]))
            self.story.append(Spacer(1, 5))
            
            # Header
            table_rows = [["Item / Context", "Doc 1 Value", "Doc 2 Value", "Status"]]
            
            rows_data = t_data.get("rows", [])
            for r in rows_data:
                item = str(r.get("item", ""))
                val_a = str(r.get("value_a", ""))
                val_b = str(r.get("value_b", ""))
                status = str(r.get("status", ""))
                
                table_rows.append([
                    Paragraph(item, self.normal_style),
                    Paragraph(val_a, self.normal_style),
                    Paragraph(val_b, self.normal_style),
                    Paragraph(status, self.normal_style)
                ])
            
            # Column Widths
            t = Table(table_rows, colWidths=[160, 130, 130, 80])
            
            # Styles
            style_cmds = [
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]
            
            # Color coding for mismatch rows
            for i, row in enumerate(rows_data, start=1):
                status_text = row.get("status", "").lower()
                text_color = colors.black
                
                if "mismatch" in status_text or "diff" in status_text or "missing" in status_text:
                    text_color = colors.red
                elif "match" in status_text or "same" in status_text:
                    text_color = colors.green
                
                style_cmds.append(('TEXTCOLOR', (3, i), (3, i), text_color))

            t.setStyle(TableStyle(style_cmds))
            self.story.append(t)
            self.story.append(Spacer(1, 20))

        # 5. Key Observations
        obs = comp_data.get("key_observations", [])
        if obs:
            self.story.append(Paragraph("<b>Key Observations:</b>", self.styles["Heading3"]))
            for o in obs:
                self.story.append(Paragraph(f"• {o}", self.normal_style))

        try:
            self.doc.build(self.story)
        except Exception as e:
            print(f"Error building PDF: {e}")