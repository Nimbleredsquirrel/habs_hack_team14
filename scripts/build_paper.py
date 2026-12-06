"""Build the reviewed paper from editable text, result tables and figures."""
from pathlib import Path
import html
import json
import re

import pandas as pd
from matplotlib import font_manager
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = Path(font_manager.findfont('DejaVu Serif')).parent
for name, filename in [('Body', 'DejaVuSerif.ttf'), ('BodyBold', 'DejaVuSerif-Bold.ttf'), ('BodyItalic', 'DejaVuSerif-Italic.ttf'), ('BodyBoldItalic', 'DejaVuSerif-BoldItalic.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='BodyBold', italic='BodyItalic', boldItalic='BodyBoldItalic')
TEXT = json.loads((ROOT / 'paper/manuscript.json').read_text())
styles = {
    'title': ParagraphStyle('title', fontName='BodyBold', fontSize=15, leading=18, alignment=TA_CENTER, spaceAfter=8),
    'author': ParagraphStyle('author', fontName='Body', fontSize=10, leading=13, alignment=TA_CENTER, spaceAfter=5),
    'body': ParagraphStyle('body', fontName='Body', fontSize=10, leading=12.8, alignment=TA_JUSTIFY, spaceAfter=7),
    'heading': ParagraphStyle('heading', fontName='BodyBold', fontSize=12, leading=15, spaceBefore=8, spaceAfter=6, keepWithNext=True),
    'caption': ParagraphStyle('caption', fontName='Body', fontSize=8, leading=10.4, spaceAfter=7),
    'reference': ParagraphStyle('reference', fontName='Body', fontSize=8.2, leading=10.3, spaceAfter=5),
    'table': ParagraphStyle('table', fontName='Body', fontSize=7.1, leading=9),
}

def markup(text):
    text = html.escape(text)
    prefix = re.match(r'^(Abstract\.|Analysis plan\.|2\.[1-6] [^.]+\.|No gain over the clip mean\.|No demonstrated gain from added body features\.|Two error measures\.|Unseen clips\.|Sensitivity analyses\.|Why some weak signals look positive\.|Exploratory EEG-heart coupling\.|What our data show\.|Why the signal may be hard to recover\.|Methodological lessons\.|EEG-heart coupling\.|Limitations\.|With four more weeks\.|Data and code\.)', text)
    if prefix:
        text = '<b>' + prefix.group(0) + '</b>' + text[len(prefix.group(0)):]
    text = re.sub(r'(https?://[^\s<]+)', r'<link href="\1" color="#174d80">\1</link>', text)
    return text


def paper_table():
    df = pd.read_csv(ROOT / 'results/complementary_analysis_summary.csv')
    headers = ['Feature set (n)', 'Raw<br/>gain', 'p*', 'Within-person<br/>gain', 'p*', 'Within-person<br/>rho', 'Control<br/>rho', 'p*']
    rows = [[Paragraph('<b>'+s+'</b>', styles['table']) for s in headers]]
    for row in df.itertuples():
        values = [f'{row.feature_set} ({row.n_features})', f'{row.raw_mae_gain:+.3f}', f'{row.p_raw_mae_gain:.2f}', f'{row.within_person_mae_gain:+.3f}', f'{row.p_within_person_mae_gain:.2f}', f'{row.within_person_spearman_rho:+.3f}', f'{row.null_mean_rho:+.3f}', f'{row.p_rho:.2f}']
        rows.append([Paragraph(html.escape(s), styles['table']) for s in values])
    table = Table(rows, colWidths=[151,43,29,75,29,75,48,29], repeatRows=1, hAlign='LEFT')
    table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.5,colors.black),('LINEBELOW',(0,-1),(-1,-1),.5,colors.black),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    return table


def figure(filename, caption):
    im = Image(str(ROOT / 'figures' / filename))
    width = 498
    im.drawHeight *= width / im.drawWidth
    im.drawWidth = width
    return KeepTogether([im, Spacer(1,6), Paragraph(markup(caption), styles['caption'])])


def footer(canvas, doc):
    canvas.setFont('Body',8)
    canvas.drawCentredString(A4[0]/2,27,str(doc.page))


def main():
    output = ROOT / 'paper/Team14_HABS_paper.pdf'
    doc = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=48, rightMargin=48, topMargin=46, bottomMargin=45,
                            title=TEXT['title'], author=TEXT['authors'])
    story = [Paragraph(markup(TEXT['title']),styles['title']), Paragraph(markup(TEXT['authors']),styles['author']), Paragraph(markup(TEXT['affiliation']),styles['author']), Spacer(1,7)]
    for item in TEXT['items']:
        kind=item['type']
        if kind=='table':story.extend([paper_table(),Spacer(1,7)])
        else:story.append(Paragraph(markup(item['text']),styles.get(kind,styles['body'])))
    story.append(Paragraph('References',styles['heading']))
    for ref in TEXT['references']:
        story.append(Paragraph(markup(ref),styles['reference']))
    story.extend([PageBreak(),Paragraph('Figures',styles['heading'])])
    for i,filename in enumerate(['figure1_study_design.png','figure2_primary_evaluation.png','figure3_complementary_analysis.png']):
        if i==2:story.append(PageBreak())
        story.append(figure(filename,TEXT['figure_captions'][i]))
        story.append(Spacer(1,8))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(output)


if __name__=='__main__':
    main()
