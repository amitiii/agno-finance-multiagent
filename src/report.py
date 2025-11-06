from typing import Dict, Any, List
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors

def _para(txt, style=None):
    style = style or ParagraphStyle(name='Normal', fontSize=10, leading=14)
    return Paragraph(txt.replace('\n','<br/>'), style)

def _table(data, colWidths=None):
    t = Table(data, colWidths=colWidths)
    t.setStyle(TableStyle([
        ('FONT', (0,0), (-1,-1), 'Helvetica', 9),
        ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
    ]))
    return t

def build_pdf(output_path: str, bundle: Dict[str, Any]) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc = SimpleDocTemplate(output_path, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    story: List[Any] = []
    title_style = ParagraphStyle(name='Title', fontSize=18, leading=22, spaceAfter=12)
    h_style = ParagraphStyle(name='H', fontSize=13, leading=17, spaceAfter=6)

    story.append(_para("<b>Financial Analysis Report</b>", title_style))
    story.append(_para(bundle.get('executive_summary','No summary provided.')))
    story.append(Spacer(1, 12))

    kpis = bundle.get('kpis', {})
    if kpis:
        story.append(_para('<b>Key Performance Indicators</b>', h_style))
        rows = [['Indicator','Value']]+[[k, f"{v:,.4f}" if isinstance(v,(float,int)) else str(v)] for k,v in kpis.items()]
        story.append(_table(rows, colWidths=[8*cm, 8*cm]))
        story.append(Spacer(1, 8))

    risk = bundle.get('risk', {})
    if risk:
        story.append(_para('<b>Risk Indicators</b>', h_style))
        rows = [['Metric','Value']]+[[k, f"{v:,.4f}" if isinstance(v,(float,int)) else str(v)] for k,v in risk.items()]
        story.append(_table(rows, colWidths=[8*cm, 8*cm]))
        story.append(Spacer(1, 8))

    st = bundle.get('strategy', {})
    if st:
        story.append(_para('<b>Market Strategy</b>', h_style))
        story.append(_para(f"<b>Stance:</b> {st.get('stance','')}"))
        sc = st.get('scenarios', [])
        if sc:
            rows = [['Scenario','Guidance']]+[[x.get('name',''), x.get('allocation_note','')] for x in sc]
            story.append(_table(rows, colWidths=[4*cm, 12*cm]))
        story.append(Spacer(1, 8))

    notes = bundle.get('notes', '')
    if notes:
        story.append(_para('<b>Notes</b>', h_style))
        story.append(_para(notes))

    prov = bundle.get('provenance', {})
    if prov:
        story.append(Spacer(1, 16))
        story.append(_para('<b>Appendix: Agent Contributions</b>', h_style))
        for agent, content in prov.items():
            story.append(_para(f"<b>{agent}</b>"))
            story.append(_para(content))

    doc.build(story)
    return output_path
