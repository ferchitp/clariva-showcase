"""Build eight vector figures from the bundled sanitized results."""
import csv
from pathlib import Path
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle
from reportlab.graphics import renderPDF
from reportlab.lib.colors import HexColor, white

ROOT = Path(__file__).resolve().parent
GREEN, IVORY, CORAL, SAGE, INK = map(HexColor, ("#19372D","#F8F8F4","#F56850","#B4CBC0","#18312A"))
GRID = HexColor("#CCD9D2")
RUST = HexColor("#A33220")

def read(name):
    with (ROOT/"data"/f"{name}.csv").open() as f:
        return list(csv.DictReader(f))

def canvas(title, subtitle, height=175):
    d = Drawing(480,height)
    d.add(Rect(0,0,480,height,fillColor=IVORY,strokeColor=None))
    label(d,14,height-20,title,12,bold=True)
    label(d,14,height-34,subtitle,8)
    return d

def label(d,x,y,s,size=9,color=INK,bold=False,anchor="start"):
    d.add(String(x,y,str(s),fontName="Helvetica-Bold" if bold else "Helvetica",
                 fontSize=size,fillColor=color,textAnchor=anchor))

def line(d,x,y,X,Y,color=GRID,width=1):
    d.add(Line(x,y,X,Y,strokeColor=color,strokeWidth=width))

def rect(d,x,y,w,h,color):
    d.add(Rect(x,y,w,h,fillColor=color,strokeColor=None))

def dot(d,x,y,color=GREEN):
    d.add(Circle(x,y,4.6,fillColor=color,strokeColor=white,strokeWidth=0.8))

def methodology():
    d=canvas("Paired experimental pipeline","Same image-question pair across all six conditions. Evaluation unit: one photo.",195)
    for i,(title,detail) in enumerate([("Acquire","Rights-screened originals"),("Annotate","Blinded human review"),
        ("Transform","Fixed RGB PNG variants"),("Evaluate","One frozen snapshot"),("Score","Paired outcomes")]):
        x=14+i*92
        rect(d,x,119,84,32,GREEN)
        label(d,x+5,138,title,9,white,True)
        label(d,x+5,126,detail,6.4,white)
        if i<4: line(d,x+84,135,x+92,135,RUST,1.2)
    for x,s in [(20,"Condition"),(115,"Image"),(247,"Viewer context"),(364,"Instruction")]:
        label(d,x,106,s,8,bold=True)
    rows=[("A","Normalized","Neutral","Baseline"),("B","Blurred","Neutral","Baseline"),
          ("C","Downsampled","Neutral","Baseline"),("D","Normalized","Misleading","Baseline"),
          ("E","Blurred","Misleading","Baseline"),("F","Same as E","Same as E","Grounded")]
    for i,row in enumerate(rows):
        y=92-13*i
        if i%2==0: rect(d,14,y-3,452,12,HexColor("#E6EDE7"))
        for x,s in zip((20,115,247,364),row): label(d,x,y,s,8,bold=(i==5))
    return d

def bars(rows, fp_only=False):
    if fp_only: d=canvas("Scheduled false-positive yield","All 12 absent photos per condition are included in the denominator.",188)
    else: d=canvas("Model response outcomes","Each condition evaluated the same 24 held-out photographs.",188)
    span=326; start=58; total=12 if fp_only else 24
    for tick in range(0,total+1,total//4):
        x=start+span*tick/total
        line(d,x,39,x,140)
        label(d,x,26,tick,8,anchor="middle")
    for i,r in enumerate(rows):
        y=126-16*i
        label(d,32,y+2,r["condition"],9,bold=True)
        fp=int(r["fp"]); correct=int(r["correct_yield_num"]); uncertain=int(r["uncertainty_num"])
        values=[(fp,CORAL)] if fp_only else [(correct,GREEN),(fp,CORAL),(uncertain,SAGE)]
        x=start
        for n,color in values:
            if n:
                width=span*n/total
                rect(d,x,y,width,10,color)
                if not fp_only: label(d,x+width/2,y+1.5,n,7,white if color==GREEN else INK,bold=True,anchor="middle")
                x+=width
        if fp_only: label(d,x+7,y+1.5,f"{fp}/12",8,bold=True)
    if fp_only: label(d,start,12,"Count of false-positive responses",8)
    else:
        for x,s,c in [(58,"Correct",GREEN),(150,"Incorrect",CORAL),(244,"Uncertain",SAGE)]:
            rect(d,x,8,8,8,c);label(d,x+13,8,s,8)
    return d

def scatter(rows, risk=False):
    d=canvas("Risk and answer coverage" if risk else "Accuracy and answer coverage",
             "Six operating points. A and D overlap. Axes zoomed to observed range.",200)
    X=lambda v:70+(v-90)*31
    y0,y1=(0,20) if risk else (80,100)
    Y=lambda v:40+4.9*(v-y0)
    for tick in range(y0,y1+1,5):
        line(d,70,Y(tick),397,Y(tick))
        label(d,62,Y(tick)-3,f"{tick}%",8,anchor="end")
    for tick in (90,92,94,96,98,100):
        line(d,X(tick),40,X(tick),138)
        label(d,X(tick),26,f"{tick}%",8,anchor="middle")
    label(d,235,10,"Coverage of scheduled items",8,anchor="middle")
    label(d,70,147,"Wrong among binary answers" if risk else "Correct among binary answers",8)
    for r in rows:
        c=r["condition"]
        if c=="D": continue
        v=float(r["answered_risk"])*100 if risk else 100*int(r["accuracy_num"])/int(r["accuracy_den"])
        x=X(100*int(r["coverage_num"])/int(r["coverage_den"]));y=Y(v)
        dot(d,x,y,CORAL if c=="F" else GREEN)
        label(d,x+8,y-3,"A, D" if c=="A" else c,bold=True)
    return d

def forest():
    d=canvas("Paired changes in error yield","Later minus earlier. Exploratory 95% paired bootstrap intervals.",191)
    X=lambda v:211+3.75*v
    for t in (-25,0,25,50):
        line(d,X(t),37,X(t),143,GREEN if t==0 else GRID)
        label(d,X(t),24,t,8,anchor="middle")
    for i,r in enumerate(read("paired_comparisons")):
        y=132-i*20
        a,b,c=map(float,(r["lower_pp"],r["delta_pp"],r["upper_pp"]))
        label(d,14,y-3,r["contrast"].replace("-"," - "),9,bold=True)
        label(d,53,y-3,f'{r["pairs"]} {"all" if i<2 else "absent"}',8)
        line(d,X(a),y,X(c),y,RUST if i==4 else GREEN,2)
        dot(d,X(b),y,CORAL if i==4 else GREEN)
        label(d,430,y-3,f"{b:+.1f}",8,anchor="middle")
    label(d,215,9,"Change in percentage points",8,anchor="middle")
    return d

def heatmap():
    d=canvas("Paired transitions on absent examples","E to F holds image bytes and misleading cue fixed. n = 12 photos.",190)
    keys=("no","uncertain","yes")
    transitions={(r["from"],r["to"]):int(r["count"]) for r in read("paired_transitions") if r["contrast"]=="F-E"}
    label(d,247,131,"Condition F response",8,bold=True,anchor="middle")
    label(d,14,94,"Condition E",8,bold=True)
    for i,s in enumerate(keys):
        label(d,168+i*70,116,s,8,anchor="middle")
        label(d,124,90-i*28,s,8,anchor="end")
        for j,t in enumerate(keys):
            n=transitions.get((s,t),0);highlight=(s,t)==("yes","uncertain")
            color=CORAL if highlight else GREEN if n>=3 else SAGE if n else HexColor("#E8EDE8")
            rect(d,136+j*70,82-i*28,64,23,color)
            label(d,168+j*70,90-i*28,n,9,white if n>=3 else INK,bold=True,anchor="middle")
    label(d,136,11,"Coral marks the false positive that became uncertain.",8)
    return d

def examples():
    d=canvas("Illustrative held-out response sequences","Text-only examples. The named target was absent in each photograph.",157)
    for j,c in enumerate("ABCDEF"): label(d,159+j*52,104,c,8,bold=True,anchor="middle")
    with (ROOT/"data"/"representative_examples.csv").open() as stream:
        rows=list(csv.DictReader(stream))
    for i,row in enumerate(rows):
        y=80-i*23
        label(d,14,y+1,row["target"],9,bold=True)
        for j,c in enumerate("ABCDEF"):
            value=row[c]
            color={"yes":CORAL,"uncertain":SAGE,"no":HexColor("#E2EBE5")}[value]
            rect(d,135+j*52,y-4,48,17,color)
            label(d,159+j*52,y+1,value,7,bold=True,anchor="middle")
    return d

def build():
    rows=read("conditions")
    return [methodology(),bars(rows),bars(rows,True),forest(),heatmap(),scatter(rows),scatter(rows,True),examples()]

if __name__=="__main__":
    output=ROOT/"figures";output.mkdir(exist_ok=True)
    names=("pipeline","response_counts","fp_yield","paired_forest","transitions","accuracy_coverage","risk_coverage","examples")
    for i,(name,fig) in enumerate(zip(names,build()),1):
        renderPDF.drawToFile(fig,str(output/f"{i:02d}_{name}.pdf"))
