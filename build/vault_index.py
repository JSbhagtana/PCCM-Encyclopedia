import os,re
W=os.path.expanduser("~/mnt/Claude/wiki")
NAMES={"01-Obstructive":("Obstructive lung disease","17.5%"),"02-Critical-Care":("Critical care medicine","15%"),"03-DPLD":("Diffuse parenchymal lung disease","10%"),"04-Sleep-Neuromuscular":("Sleep, neuromuscular and skeletal","10%"),"05-Infections":("Infections","12%"),"06-Neoplasia":("Neoplasia","9.5%"),"07-Vascular":("Vascular diseases","6%"),"08-Pleural":("Pleural disease","5%"),"09-Quality-Safety":("Quality, safety and complications","5%"),"10-Physiology-Symptoms":("Respiratory physiology and symptoms","4%"),"11-Epidemiology":("Epidemiology","2%"),"12-Transplantation":("Transplantation","2%"),"13-Occupational":("Occupational and environmental","2%")}
def meta(p):
    s=open(p).read(); h=re.search(r"^# (.+)$",s,re.M); m=re.search(r"\*\*Summary:\*\* (.+)",s); d=re.search(r"\*\*Topic of the day:\*\*\s*(\d{4}-\d{2}-\d{2})",s)
    return (h.group(1) if h else os.path.basename(p)), (m.group(1).strip() if m else ""), (d.group(1) if d else "")
def listing(d):
    p=os.path.join(W,d); 
    if not os.path.isdir(p): return []
    return [f"- [{meta(os.path.join(p,f))[0]}]({d}/{f}): {meta(os.path.join(p,f))[1]}" for f in sorted(os.listdir(p)) if f.endswith(".md")]
out=["# Index: Jag's second brain","","> **Summary:** The front door of the wiki. Medical topics are organized by the ABIM Pulmonary Disease blueprint (with exam weights); every page is listed with its one-line summary.","",
"**Start here:** [How to use](how-to-use.md) · [Blueprint map](Boards/pulmonary-blueprint.md) · [Pulmonary boards 2027](Boards/pulmonary-boards-2027.md) · [To-do](../To-do.md) · [Needs attention](needs-attention.md) · [Library of PDFs](library.md)",""]
n=0
for d,(name,pct) in NAMES.items():
    items=listing(f"Medicine/{d}"); n+=len(items)
    out.append(f"## {d[:2]} · {name} ({pct} of exam)")
    out+=items if items else ["- *(no pages yet: see the [blueprint map](Boards/pulmonary-blueprint.md) for what to add)*"]
    out.append("")
arts=[]
ap=os.path.join(W,"Articles")
for f in sorted(os.listdir(ap)):
    if f.endswith(".md"):
        t,s,dt=meta(os.path.join(ap,f)); arts.append((dt,f"- [{t}](Articles/{f}): {dt}. {s}"))
out.append("## Articles (topic of the day)"); out+= [a for _,a in sorted(arts,reverse=True)] or ["- *(none yet)*"]; out.append("")
for title,d in [("Boards","Boards"),("Presentations","Presentations"),("Research","Research"),("People","People"),("Personal (private, never published)","Personal")]:
    items=listing(d)
    if d=="Boards": items+=["  "+x for x in listing("Boards/guide")]
    n+=len(items); out.append(f"## {title}"); out+=items; out.append("")
out+=["## Maintenance pages","- [How to use this second brain](how-to-use.md)","- [How to publish with GitHub](how-to-github.md)","- [Library](library.md): big PDFs left in Documents, with clickable links.","- [Log](log.md): what was done and when.","- [Needs attention](needs-attention.md): the latest nightly report and open decisions.","- [Cleanup list](../_review/cleanup-list.md): clutter and decisions waiting on you.",""]
open(os.path.join(W,"index.md"),"w").write("\n".join(out)); print("indexed pages:",n+len(arts))
