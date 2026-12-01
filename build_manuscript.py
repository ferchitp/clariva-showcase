"""Render the editable manuscript text and vector figures as a paginated PDF."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.graphics import renderPDF
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.colors import white
from build_figures import build, read, GREEN, IVORY, CORAL, SAGE, INK, RUST

ROOT=Path(__file__).resolve().parent
W,H=letter
LEFT=66
WIDTH=480
styles={
    'body': ParagraphStyle('body',fontName='Times-Roman',fontSize=11.1,leading=14.4,spaceAfter=8,textColor=INK),
    'title': ParagraphStyle('title',fontName='Times-Bold',fontSize=27,leading=29,spaceAfter=14,textColor=GREEN),
    'author': ParagraphStyle('author',fontName='Helvetica-Bold',fontSize=12,leading=15,spaceAfter=3,textColor=GREEN),
    'meta': ParagraphStyle('meta',fontName='Helvetica',fontSize=9,leading=12,spaceAfter=3,textColor=INK),
    'h': ParagraphStyle('header',fontName='Helvetica-Bold',fontSize=13,leading=17,spaceBefore=7,spaceAfter=5,textColor=GREEN),
    'small': ParagraphStyle('small',fontName='Helvetica',fontSize=8.7,leading=11.5,spaceAfter=8,textColor=INK),
    'ref': ParagraphStyle('reference',fontName='Times-Roman',fontSize=9.5,leading=12,spaceAfter=4,textColor=INK),
}

def metrics():
    result=[['Condition','Accuracy','FPR','FNR','Uncertain','Coverage','FP yield','Wrong yield']]
    for r in read('conditions'):
        ratios=[f"{r[a]}/{r[b]}" for a,b in [('accuracy_num','accuracy_den'),('fpr_num','fpr_den'),
            ('fnr_num','fnr_den'),('uncertainty_num','uncertainty_den'),('coverage_num','coverage_den'),
            ('fp','fp_yield_den'),('wrong_yield_num','wrong_yield_den')]]
        result.append([r['condition'],*ratios])
    return result

def paired():
    rows=[['Contrast','Outcome','Pairs','Change (pp)','Exploratory 95% interval (pp)']]
    for r in read('paired_comparisons'):
        rows.append([r['contrast'],'Wrong yield' if r['metric']=='wrong_yield' else 'FP yield',
                     r['pairs'],f"{float(r['delta_pp']):+.1f}",f"[{float(r['lower_pp']):.1f}, {float(r['upper_pp']):.1f}]"])
    return rows

def main():
    pdf=canvas.Canvas(str(ROOT/'Clariva_Research_Manuscript.pdf'),pagesize=letter, invariant=True)
    pdf.setTitle('Clariva: An Exploratory Study of Visual Hallucinations in Vision-Language Models Under Image Degradation and Misleading Textual Cues')
    pdf.setAuthor('Cinthia Terceros Perez')
    figs=build()
    page=0
    y=0
    for text in (ROOT/'manuscript.txt').read_text().splitlines():
        if not text.strip(): continue
        if text.startswith('@page '):
            if page: pdf.showPage()
            page+=1
            pdf.setFillColor(white);pdf.rect(0,0,W,H,fill=1,stroke=0)
            pdf.setFillColor(GREEN);pdf.rect(LEFT,H-51,WIDTH,1,fill=1,stroke=0)
            pdf.setFillColor(CORAL);pdf.rect(LEFT,H-51,28,2,fill=1,stroke=0)
            pdf.setFillColor(GREEN);pdf.setFont('Helvetica-Bold',8)
            pdf.drawString(LEFT,H-39,'CLARIVA  /  RESEARCH MANUSCRIPT')
            pdf.drawRightString(LEFT+WIDTH,H-39,text.split(' ',1)[1])
            pdf.setFont('Helvetica',8)
            pdf.drawString(LEFT,33,'Independent undergraduate research  |  December 2026')
            pdf.drawRightString(LEFT+WIDTH,33,str(page))
            y=H-69
            continue
        if text.startswith('@fig '):
            fig=figs[int(text.split()[1])-1]
            scale=0.85 if page in (4,5) else 0.95
            y-=fig.height*scale+1
            pdf.saveState()
            pdf.translate(LEFT+(WIDTH-fig.width*scale)/2,y)
            pdf.scale(scale,scale)
            renderPDF.draw(fig,pdf,0,0)
            pdf.restoreState()
            y-=6
        elif text.startswith('@table '):
            rows=metrics() if text.endswith('metrics') else paired()
            cols=[57,58,55,55,63,62,60,70] if text.endswith('metrics') else [67,87,50,91,185]
            table=Table(rows,colWidths=cols,rowHeights=[18]+[16]*(len(rows)-1))
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),GREEN),('TEXTCOLOR',(0,0),(-1,0),white),
                ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),8.5),
                ('ALIGN',(0,0),(-1,-1),'CENTER'),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[IVORY,white]),('LINEBELOW',(0,-1),(-1,-1),0.6,GREEN)]))
            _,h=table.wrap(WIDTH,700)
            y-=h+1; table.drawOn(pdf,LEFT,y); y-=6
        else:
            kind,text=(text[1:].split(' ',1) if text.startswith('@') else ('body',text))
            s=styles[kind]; y-=s.spaceBefore
            para=Paragraph(text,s);_,h=para.wrap(WIDTH,710)
            y-=h;para.drawOn(pdf,LEFT,y);y-=s.spaceAfter
        if y<49: raise ValueError(f'page {page} overflow at {text[:80]}: {y:.1f}')
    pdf.save()

if __name__=='__main__':
    main()
