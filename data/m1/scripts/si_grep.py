import sys,re
f=sys.argv[1]; keys=sys.argv[2:]
t=open(f,errors='ignore').read()
t=re.sub(r'<[^>]{0,2000}>',' ',t); t=' '.join(t.split())
for k in keys:
    i=0;n=0
    while n<3:
        j=t.find(k,i)
        if j<0: break
        print(f'[{f}] ...{t[max(0,j-150):j+300]}...'); i=j+len(k); n+=1
