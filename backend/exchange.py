import csv,io,json,zipfile
from openpyxl import Workbook,load_workbook
from reportlab.lib.pagesizes import landscape,A4
from reportlab.pdfgen import canvas
from .domain import Scenario

TABLES=('students','subjects','registrations','slots','rooms','faculty')
def safe(value):
    if isinstance(value,(list,dict)):value=json.dumps(value)
    if isinstance(value,str) and value.lstrip().startswith(('=','+','-','@')):return "'"+value
    return value
def workbook(s):
    w=Workbook();w.remove(w.active)
    for key in TABLES:
        rows=s.model_dump(mode='json')[key];sheet=w.create_sheet(key);cols=list(rows[0]);sheet.append(cols)
        for row in rows:sheet.append([safe(row[c]) for c in cols])
    out=io.BytesIO();w.save(out);return out.getvalue()
def decode_rows(records):
    result=[]
    for line in records:
        row={}
        for k,v in line.items():
            if k is None:raise ValueError('Unexpected additional CSV column.')
            if v is None or v=='':continue
            if isinstance(v,str) and v.startswith('['):v=json.loads(v)
            row[k]=v
        result.append(row)
    return result
def import_table(s,kind,content,table):
    data=s.model_dump(mode='json')
    if kind=='csv':
        if table not in TABLES:raise ValueError('Choose a valid target table.')
        data[table]=decode_rows(csv.DictReader(io.StringIO(content.decode('utf-8-sig'))))
    elif kind=='xlsx':
        with zipfile.ZipFile(io.BytesIO(content)) as z:
            if sum(i.file_size for i in z.infolist())>25_000_000:raise ValueError('Workbook exceeds expanded size limit.')
        book=load_workbook(io.BytesIO(content),read_only=True,data_only=True)
        try:
            names=set(book.sheetnames)&set(TABLES)
            if not names:raise ValueError('Workbook needs a named university table sheet.')
            for name in names:
                rows=iter(book[name].values);keys=next(rows,())
                data[name]=decode_rows(dict(zip(keys,row)) for row in rows if any(v is not None for v in row))
        finally:book.close()
    else:raise ValueError('Choose CSV or XLSX.')
    return Scenario.model_validate(data)
def report(rows,fmt,heading,columns):
    if fmt=='csv':
        out=io.StringIO();w=csv.writer(out);w.writerow(columns)
        w.writerows([safe(row.get(c,'')) for c in columns] for row in rows)
        return out.getvalue().encode('utf-8-sig'),'text/csv'
    if fmt=='xlsx':
        w=Workbook();ws=w.active;ws.title='Report';ws.append(columns)
        for row in rows:ws.append([safe(row.get(c,'')) for c in columns])
        ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
        for col in ws.columns:ws.column_dimensions[col[0].column_letter].width=min(50,max(len(str(c.value or '')) for c in col)+3)
        out=io.BytesIO();w.save(out);return out.getvalue(),'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    if fmt!='pdf':raise ValueError('Unknown report format.')
    out=io.BytesIO();pdf=canvas.Canvas(out,pagesize=landscape(A4));width,height=landscape(A4)
    for page in range(0,max(1,len(rows)),24):
        pdf.setFont('Helvetica-Bold',17);pdf.drawString(32,height-35,heading)
        pdf.setFont('Helvetica-Bold',9);step=(width-64)/len(columns)
        for i,c in enumerate(columns):pdf.drawString(32+i*step,height-62,c)
        pdf.setFont('Helvetica',9)
        for j,row in enumerate(rows[page:page+24]):
            for i,c in enumerate(columns):pdf.drawString(32+i*step,height-82-j*19,str(row.get(c,''))[:int(step/5)])
        pdf.drawRightString(width-32,22,f'ExamArchitect | {page//24+1}');pdf.showPage()
    pdf.save();return out.getvalue(),'application/pdf'
