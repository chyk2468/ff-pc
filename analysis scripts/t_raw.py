import sys,struct,ctypes,time; sys.path.insert(0,sys.argv[1]); import rawmouse
r=rawmouse.RawMouse()
def report(flags,data=0,x=0,y=0):
    b=bytes(24)+struct.pack("<HHHHIiiI",0,0,flags,data,0,x,y,0)
    class U:
        @staticmethod
        def GetRawInputData(h,c,buf,size,hs): ctypes.memmove(buf,b,len(b)); return len(b)
    r.user32=U; r.read(0)
report(1); time.sleep(.01); report(2); report(0x40,1); report(0x80,1); report(3); report(0,0,5,-2)
print(r.take_seen()); c=r.take_clicks(); print(c,r.take()); assert c==[(1,True),(1,False),(1,True),(1,False)]
