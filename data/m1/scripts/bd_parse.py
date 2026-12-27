import pandas as pd, re
R='data/raw/'
def _isyr(v):
    return isinstance(v,(int,float)) and not pd.isna(v) and 1990<v<2100 and float(v).is_integer()
def parse_sheet(f, sheet, has_code):
    x=pd.read_excel(R+f,sheet_name=sheet,header=None)
    hdr=None
    for i in range(0,14):
        if any(_isyr(v) for v in x.iloc[i,1:]):
            hdr=i;break
    assert hdr is not None,(f,sheet)
    yrcols={j:int(v) for j,v in enumerate(x.iloc[hdr]) if j>0 and _isyr(v)}
    out=[]
    for i in range(hdr+1,len(x)):
        a=x.iloc[i,0]
        if pd.isna(a): continue
        if has_code:
            code=str(a).strip(); name=str(x.iloc[i,1]).strip()
            if not re.match(r'^[A-Z]\d{8}$',code): continue
        else:
            code=None; name=str(a).strip()
        for j,y in yrcols.items():
            v=x.iloc[i,j]
            out.append((code,name,y,v if isinstance(v,(int,float)) else float('nan')))
    return pd.DataFrame(out,columns=['code','name','year','value'])
