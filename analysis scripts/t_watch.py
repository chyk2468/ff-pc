import sys,threading,time,types; sys.path.insert(0,sys.argv[1]); import keymapper as K
App=next(v for v in vars(K).values() if isinstance(v,type) and hasattr(v,"_watch_run")); logs=[]
a=types.SimpleNamespace(mode="play",visible=True,rect=(0,0,1920,861),layout={"buttons":[{"name":"Run","x":.1456,"y":.5237}]},mapper=types.SimpleNamespace(auto_run=False),log=types.SimpleNamespace(write=lambda *x:logs.append(x)))
color=[(90,220,230)]; K.runicon.grab=lambda x,y,w,h: None if color[0] is None else bytes([*color[0],0])*(w*h); real=K.runicon.is_on; K.runicon.is_on=lambda r,b: real(r,b,K.runicon.grab)
threading.Thread(target=App._watch_run,args=(a,),daemon=True).start()
time.sleep(.1); assert a.mapper.auto_run; color[0]=(220,220,220); time.sleep(.1); assert not a.mapper.auto_run; color[0]=(90,220,230); time.sleep(.1); color[0]=None; time.sleep(.1); assert a.mapper.auto_run; a.mode="mouse"; time.sleep(.1); assert not a.mapper.auto_run; print("watch ok",logs)
