import re,os
out=['/*.sfz','/LICENSE']
for f in 'ViolinEnsSusVib ViolaEnsSusVib CelloEnsSusVib ContrabassSusVB Harp FluteSusVib FluteExpVib'.split():
    t=open(f'vsco/{f}.sfz',encoding='latin-1').read()
    dp=(re.findall(r'default_path=([^\r\n]*)',t) or [''])[0].strip()
    s=sorted(set(x.strip() for x in re.findall(r'sample=(.*?\.wav)',t,re.I)))
    print(f,repr(dp),len(s),s[:2])
    out+=['/'+(dp+x).replace('\\','/').replace('#','\\#') for x in s]
open('want.txt','w',newline='\n').write('\n'.join(out))
