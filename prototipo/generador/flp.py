import struct
def read(f):
    b=open(f,'rb').read();assert b[:4]==b'FLhd';fmt,nch,ppq=struct.unpack('<HHH',b[8:14]);i=b.index(b'FLdt',14)+8;ev=[]
    while i<len(b):
        e=b[i];i+=1
        if e<64:n=1
        elif e<128:n=2
        elif e<192:n=4
        else:
            n=s=0
            while True:
                c=b[i];i+=1;n|=(c&127)<<s;s+=7
                if c<128:break
        ev.append((e,b[i:i+n]));i+=n
    assert i==len(b);return fmt,nch,ppq,ev
def write(f,fmt,nch,ppq,ev):
    o=bytearray()
    for e,d in ev:
        o.append(e)
        if e<192: assert len(d)==(1 if e<64 else 2 if e<128 else 4),(e,len(d))
        else:
            n=len(d)
            while True:
                c=n&127;n>>=7;o.append(c|(128 if n else 0))
                if not n:break
        o+=d
    open(f,'wb').write(b'FLhd'+struct.pack('<IHHH',6,fmt,nch,ppq)+b'FLdt'+struct.pack('<I',len(o))+o)
txt=lambda d:d.decode('utf-16-le','replace').rstrip('\0')
