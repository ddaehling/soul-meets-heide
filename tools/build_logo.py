import re, json, math, os, sys
S="/private/tmp/claude-501/s/759232500682/scratchpad"
V=f"{S}/logo_vec"; OUT=f"{S}/out/logo"
NUM=re.compile(r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')
def paths_of(svgfile, fill):
    s=open(svgfile).read()
    return [m.group(1) for m in re.finditer(r'<path d="([^"]+)" fill="%s"' % fill, s)]
def fmt(v):
    s=f"{v:.1f}"
    if s.endswith('.0'): s=s[:-2]
    if s=='-0': s='0'
    return s
def xform(d, sc, tx, ty):
    """scale+translate an SVG path (commands M m L l C c H h V v Z z)."""
    out=[]; toks=re.findall(r'[MmLlCcHhVvZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?', d)
    i=0; cmd=None
    while i<len(toks):
        t=toks[i]
        if t.isalpha(): cmd=t; out.append(t); i+=1; 
        if cmd in 'Zz': continue
        n={'M':2,'m':2,'L':2,'l':2,'C':6,'c':6,'H':1,'h':1,'V':1,'v':1}[cmd]
        while i<len(toks) and not toks[i].isalpha():
            vals=[float(x) for x in toks[i:i+n]]; i+=n
            res=[]
            for k,v in enumerate(vals):
                v*=sc
                if cmd.isupper():
                    if cmd=='H': v+=tx
                    elif cmd=='V': v+=ty
                    else: v+= tx if k%2==0 else ty
                res.append(fmt(v))
            # join with minimal separators
            seg=''
            for k,r in enumerate(res):
                seg+= r if (k==0 or r.startswith('-')) else ','+r
            out.append(seg)
            if cmd=='M': cmd='L'
            elif cmd=='m': cmd='l'
            if i<len(toks) and not toks[i].isalpha(): out.append(' ')
    return ''.join(out)
# ---------- geometry in "master" space (1254 x 1254) ----------
CX,CY=623.0,689.0
COL=dict(night="#1A032C", peach="#FDD174", pink="#FD0D91", orchid="#A32BA6", hillL="#832290", hillR="#C64AA5", hillF="#6B117E")
hillA=[xform(d,1/6,30,660) for d in paths_of(f"{V}/hillA.svg","#000000")]
hillB=[xform(d,1/6,30,660) for d in paths_of(f"{V}/hillB.svg","#000000")]
hillC=[xform(d,1/6,30,660) for d in paths_of(f"{V}/hillC.svg","#000000")]
jun  =[xform(d,1/6,30,660) for d in paths_of(f"{V}/jun.svg","#000000")]
word =[xform(d,1/6,44,877) for d in paths_of(f"{V}/wordmark_trace.svg","#000000")]
def ray(angle_deg, r0=362, r1=493, w=29):
    a=math.radians(angle_deg); ux,uy=math.cos(a),-math.sin(a); px,py=-uy,ux
    bx,by=CX+ux*r0,CY+uy*r0; ax,ay=CX+ux*r1,CY+uy*r1
    p1=(bx+px*w/2,by+py*w/2); p2=(bx-px*w/2,by-py*w/2)
    return f"M{fmt(p1[0])},{fmt(p1[1])}L{fmt(ax)},{fmt(ay)}L{fmt(p2[0])},{fmt(p2[1])}Z"
RAYS=[12.5,36.75,59.5,90,120.5,143.25,167.5]
rays_d=''.join(ray(a) for a in RAYS)
def star(x,y,R=34,r=6.5):
    pts=[]
    for k in range(4):
        a=math.radians(90*k-90); b=math.radians(90*k-45)
        pts.append((x+R*math.cos(a),y+R*math.sin(a),x+r*math.cos(b)*1.0,y+r*math.sin(b)*1.0))
    d=f"M{fmt(pts[0][0])},{fmt(pts[0][1])}"
    for k in range(4):
        nx,ny=pts[(k+1)%4][0],pts[(k+1)%4][1]; qx,qy=pts[k][2],pts[k][3]
        d+=f"Q{fmt(qx)},{fmt(qy)} {fmt(nx)},{fmt(ny)}"
    return d+"Z"
star_d=star(CX,140)
RINGS=[194,243.5,293,342.5]
def record(body=True, ring_col=None, label_col=None, hole_col=None, body_col=None):
    ring_col=ring_col or COL['orchid']; label_col=label_col or COL['pink']; hole_col=hole_col or COL['night']; body_col=body_col or COL['night']
    s=''
    if body: s+=f'<circle cx="{fmt(CX)}" cy="{fmt(CY)}" r="352" fill="{body_col}"/>'
    s+=f'<g fill="none" stroke="{ring_col}" stroke-width="15">'+''.join(f'<circle cx="{fmt(CX)}" cy="{fmt(CY)}" r="{fmt(r)}"/>' for r in RINGS)+'</g>'
    s+=f'<circle cx="{fmt(CX)}" cy="{fmt(CY)}" r="131" fill="{label_col}"/><circle cx="{fmt(CX)}" cy="{fmt(CY)}" r="25" fill="{hole_col}"/>'
    return s
def hills():
    return (f'<path fill="{COL["hillR"]}" d="{" ".join(hillA)}"/>'
            f'<path fill="{COL["hillL"]}" d="{" ".join(hillB)}"/>'
            f'<path fill="{COL["hillF"]}" d="{" ".join(hillC)}"/>'
            f'<path fill="{COL["night"]}" d="{" ".join(jun)}"/>')
def wordmark(col): return f'<path fill="{col}" d="{" ".join(word)}"/>'
def svg(vb, body, w=None, h=None, title="Soul meets Heide"):
    x,y,ww,hh=vb
    dim=f' width="{w}" height="{h}"' if w else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {ww} {hh}"{dim} role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n'

# ---- clip: record only visible above the hills' top contour (so nothing re-appears below the hills)
from PIL import Image as _I
import numpy as _np
_m=_np.asarray(_I.open(f"{V}/hillA_mask.png").convert('L'))<128   # True = hill
_pts=[]
for xm in range(0,1255,6):
    xi=int((xm-30)*6)
    if 0<=xi<_m.shape[1] and _m[:,xi].any():
        ytop=_np.argmax(_m[:,xi])/6+660
    else: ytop=None
    _pts.append((xm,ytop))
_known=[y for x,y in _pts if y is not None]
_fill=max(_known)
_poly=[(x,(y if y is not None else _fill)+5) for x,y in _pts]
CLIP_D="M0,0H1254V"+fmt(_poly[-1][1])+''.join(f"L{fmt(x)},{fmt(y)}" for x,y in reversed(_poly))+"Z"
CLIP=f'<clipPath id="ah"><path d="{CLIP_D}"/></clipPath>'
def emblem(ray_col, star_col, body=True):
    return (f'<defs>{CLIP}</defs><g clip-path="url(#ah)"><path fill="{ray_col}" d="{rays_d}"/><path fill="{star_col}" d="{star_d}"/>'+record(body)+'</g>'+hills())
files={}
# 1 primary lockup (for dark backgrounds, transparent)
files['logo-primary.svg']=svg((24,86,1206,1058), emblem(COL['peach'],COL['peach'])+wordmark(COL['peach']))
# 2 primary on solid night background (square, for avatars / posters)
files['logo-primary-night.svg']=svg((0,0,1254,1254), f'<rect width="1254" height="1254" fill="{COL["night"]}"/>'+emblem(COL['peach'],COL['peach'])+wordmark(COL['peach']))
# 3 primary for light backgrounds
files['logo-primary-on-light.svg']=svg((24,86,1206,1058), emblem("#E79A1F","#E79A1F")+wordmark(COL['night']))
# 4 wordmark only
files['wordmark-peach.svg']=svg((52,886,1160,228), wordmark(COL['peach']))
files['wordmark-night.svg']=svg((52,886,1160,228), wordmark(COL['night']))
files['wordmark-white.svg']=svg((52,886,1160,228), wordmark("#FFFFFF"))
# 5 one-colour version (single ink)
def mono(col):
    rec=f'<g fill="none" stroke="{col}" stroke-width="15">'+''.join(f'<circle cx="{fmt(CX)}" cy="{fmt(CY)}" r="{fmt(r)}"/>' for r in RINGS)+'</g>'
    rec+=f'<path fill="{col}" fill-rule="evenodd" d="M{fmt(CX-131)},{fmt(CY)}a131,131 0 1,0 262,0a131,131 0 1,0 -262,0ZM{fmt(CX-25)},{fmt(CY)}a25,25 0 1,0 50,0a25,25 0 1,0 -50,0Z"/>'
    # hills as outline-cut silhouette: knock the record out behind the hills with a mask
    body=(f'<defs>{CLIP}</defs><g clip-path="url(#ah)"><path fill="{col}" d="{rays_d}"/><path fill="{col}" d="{star_d}"/>{rec}</g>'
          f'<path fill="{col}" fill-rule="evenodd" d="{" ".join(hillA)} {" ".join(jun)}"/>'+wordmark(col))
    return body
files['logo-onecolour-night.svg']=svg((24,86,1206,1058), mono(COL['night']))
files['logo-onecolour-white.svg']=svg((24,86,1206,1058), mono("#FFFFFF"))

# ---- round icon (avatar / favicon): record + hills in a circle, simplified
ICX,ICY,IR=623.0,672.0,384.0
def icon_body(rings=(210,277,343), sw=26, junipers=False):
    b=f'<defs><clipPath id="ic"><circle cx="{fmt(ICX)}" cy="{fmt(ICY)}" r="{fmt(IR)}"/></clipPath>{CLIP}</defs>'
    b+=f'<g clip-path="url(#ic)"><rect x="200" y="250" width="860" height="860" fill="{COL["night"]}"/>'
    b+=f'<g clip-path="url(#ah)"><g fill="none" stroke="{COL["orchid"]}" stroke-width="{sw}">'+''.join(f'<circle cx="{fmt(CX)}" cy="{fmt(CY)}" r="{fmt(r)}"/>' for r in rings)+'</g>'
    b+=f'<circle cx="{fmt(CX)}" cy="{fmt(CY)}" r="135" fill="{COL["pink"]}"/><circle cx="{fmt(CX)}" cy="{fmt(CY)}" r="27" fill="{COL["night"]}"/></g>'
    b+=f'<rect x="200" y="842" width="860" height="260" fill="{COL["hillF"]}"/>'
    b+=(f'<path fill="{COL["hillR"]}" d="{" ".join(hillA)}"/><path fill="{COL["hillL"]}" d="{" ".join(hillB)}"/><path fill="{COL["hillF"]}" d="{" ".join(hillC)}"/>')
    if junipers: b+=f'<path fill="{COL["night"]}" d="{" ".join(jun)}"/>'
    b+='</g>'
    return b
IVB=(ICX-IR,ICY-IR,2*IR,2*IR)
files['icon.svg']=svg(IVB, icon_body(junipers=True))
files['icon-small.svg']=svg(IVB, icon_body(rings=(232,322), sw=44))
# ---- horizontal lockup: icon + wordmark
def lockup(word_col):
    # icon scaled to 300 px tall at left; wordmark (1160 x 228) to its right
    k=300/(2*IR)
    ic=f'<g transform="translate({fmt(-(ICX-IR)*k)},{fmt(-(ICY-IR)*k)}) scale({k:.5f})">{icon_body(junipers=False)}</g>'
    wm=f'<g transform="translate({fmt(352-52)},{fmt(36-886)})">{wordmark(word_col)}</g>'
    return ic+wm
files['logo-horizontal.svg']=svg((0,0,1520,300), lockup(COL['peach']))
files['logo-horizontal-on-light.svg']=svg((0,0,1520,300), lockup(COL['night']))
json.dump(dict(clip=CLIP_D,hillA=hillA,hillB=hillB,hillC=hillC,jun=jun,word=word,rays=rays_d,star=star_d,colors=COL,center=[CX,CY],rings=RINGS),open(f"{OUT}/logo_data.json","w"))
for k,v in files.items():
    open(f"{OUT}/{k}","w").write(v); print(k,len(v))
