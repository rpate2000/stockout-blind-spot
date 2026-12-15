"""Optional Excel workbook generator (openpyxl). No external links/macros."""
import json
from pathlib import Path
from openpyxl import Workbook,load_workbook
out=Path('holdout-review.xlsx')
data=json.loads(Path('data.js').read_text().removeprefix('const DATA=').strip().removesuffix(';'))
wb=Workbook(); ws=wb.active;ws.title='Holdout Evidence'
ws.append(['Region','Family','Day','Censoring','Rows','Sales units','Truth units','Mean estimate','Weekday estimate','Mean abs errors','Weekday abs errors','Mean missed estimate','Weekday missed estimate'])
for i,(r,c,d,b,n,s,t,eq,v) in enumerate(data['rows'],2):
 ws.append([data['regions'][r],data['families'][c],d,data['severity'][b],n,s,t,v[0][0],v[1][0],v[0][1],v[1][1],f'=H{i}-F{i}',f'=I{i}-F{i}'])
ws.freeze_panes='E2';ws.auto_filter.ref=ws.dimensions
sheet=wb.create_sheet('Portfolio Check')
sheet.append(['Summary','Mean','Weekday'])
sheet.append(['Per-row MAE',"=SUM('Holdout Evidence'!J:J)/SUM('Holdout Evidence'!E:E)","=SUM('Holdout Evidence'!K:K)/SUM('Holdout Evidence'!E:E)"])
sheet.append(['Estimated missed units',"=SUM('Holdout Evidence'!L:L)","=SUM('Holdout Evidence'!M:M)"])
wb.save(out)
check=load_workbook(out,read_only=True)
assert check['Holdout Evidence'].max_row==6049 and check['Holdout Evidence']['L6049'].value=='=H6049-F6049'
assert check['Portfolio Check']['B2'].data_type=='f'
print(out,'verified: 6,048 evidence rows and native Excel formulas; Excel runtime not used')
