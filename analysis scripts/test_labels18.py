"""The hide/show labels switch, with windows that are never shown."""
import sys,json,types,tkinter as tk,tempfile; from pathlib import Path
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); import keymapper as k; import settings
App=next(v for v in vars(k).values() if isinstance(v,type) and hasattr(v,"toggle_labels")); src=Path(sys.argv[1])/"layouts/free-fire.json"
tmp=Path(tempfile.mkdtemp())/"x.json"; tmp.write_text(src.read_text(encoding="utf8"),encoding="utf8"); L=k.load_layout(tmp); L["labels"]=True
a=App.__new__(App); a.camera=True; a.root=tk.Tk(); a.root.withdraw(); a.hud=tk.Toplevel(a.root); a.hud.withdraw(); a.canvas=tk.Canvas(a.hud); a.layout=L; a.path=tmp; a.rect=(0,0,1920,861); a.selected=None; a.mode="play"; a.visible=True
a.labels_button=tk.Button(a.hud); a.debug_button=tk.Button(a.hud); said=[]; a.say=said.append
texts=lambda:[a.canvas.itemcget(i,"text") for i in a.canvas.find_all() if a.canvas.type(i)=="text"]; alpha=lambda: round(float(a.hud.attributes("-alpha")),2)
L["test_log"]=True; a.show_labels(); a.draw(); assert "Shift" in texts() and "W" in texts() and "REC" in texts() and alpha()==round(L["label_opacity"],2),(texts(),alpha())
a.toggle_labels(); assert texts()==["REC"] and alpha()==.85 and json.loads(tmp.read_text(encoding="utf8"))["labels"] is False and "hidden" in a.labels_button.cget("text") and not said,(texts(),alpha())
a.mode="free"; a.draw(); assert len(texts())==2 and "MOUSE UNLOCKED" in texts()[1]          # the warning stays
a.mode="edit"; a.show_labels(); a.draw(); assert "Shift" in texts() and alpha()==.85          # editing always shows them
a.mode="mouse"; a.toggle_labels(); assert said and L["labels"] is True; a.mode="play"; a.show_labels(); a.draw(); assert "Shift" in texts()
assert k.HOTKEYS[117]=="labels" and 117 not in k.VK_NAMES and k.VK_NAMES[116]=="F5"
import queue; a.hotkeys=queue.Queue(); a.hotkeys.put("labels"); a.mode="mouse"; a.root.after=lambda *z:None; App.loop(a); assert L["labels"] is False and a.mode=="mouse"
a.root.destroy(); print("labels ok")
