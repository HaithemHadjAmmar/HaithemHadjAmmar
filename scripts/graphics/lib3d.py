"""Tiny 3D -> animated SVG engine. Orthographic camera, scene turning about the vertical axis.
Scenes have 4-fold symmetry, so a 90 degree turn loops seamlessly and each box keeps the same
three visible faces (+x, +z, top) for the whole loop: no depth sorting at run time."""
import math
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
SRC='node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2'
_f={}
def font(w,wd):
    if (w,wd) not in _f:
        f=TTFont(SRC); f=instantiateVariableFont(f,{'wght':w,'wdth':wd}); _f[(w,wd)]=(f,f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm)
    return _f[(w,wd)]
def text(s,x,y,size,fill,w=600,wd=100,anchor='start',track=0):
    f,gs,cm,u=font(w,wd); k=size/u
    adv=[gs[cm[ord(c)]].width*k+track for c in s]; W=sum(adv)-track
    if anchor=='end': x-=W
    if anchor=='middle': x-=W/2
    pen=SVGPathPen(gs,ntos=lambda v:('%.1f'%v).rstrip('0').rstrip('.'))
    for c,a in zip(s,adv):
        gs[cm[ord(c)]].draw(TransformPen(pen,(k,0,0,-k,x,y))); x+=a
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'
def tw(s,size,w=600,wd=100,track=0):
    f,gs,cm,u=font(w,wd); return sum(gs[cm[ord(c)]].width*size/u+track for c in s)-track
def mix(a,b,t):
    t=max(0,min(1,t)); A=[int(a[i:i+2],16) for i in(1,3,5)];B=[int(b[i:i+2],16) for i in(1,3,5)]
    return '#%02x%02x%02x'%tuple(round(p+(q-p)*t) for p,q in zip(A,B))
def n(v): return ('%.1f'%v).rstrip('0').rstrip('.').replace('-0','0') if abs(v)<.05 else ('%.1f'%v).rstrip('0').rstrip('.')
class Cam:
    def __init__(s,cx,cy,scale,pitch=30,dur=10,steps=10):
        s.cx,s.cy,s.S,s.dur,s.N=cx,cy,scale,dur,steps; p=math.radians(pitch); s.sp,s.cp=math.sin(p),math.cos(p)
    def th(s): return [math.pi/2*i/s.N for i in range(s.N+1)]
    def pt(s,p,t):
        x,y,z=p; return (s.cx+s.S*(x*math.cos(t)-z*math.sin(t)), s.cy+s.S*(s.sp*(x*math.sin(t)+z*math.cos(t))-s.cp*y))
    def poly(s,pts,fill,extra='',norm=None,dark=None,rest=.33):
        """A flat polygon. norm=(nx,nz) with dark= shades it as it turns away from the light."""
        fr=[' '.join(n(a)+','+n(b) for a,b in (s.pt(p,t) for p in pts)) for t in s.th()]
        i=round(rest*s.N); o=f'<polygon points="{fr[i]}" '
        body=f'<animate attributeName="points" dur="{s.dur}s" begin="{-s.dur*.33:.2f}s" repeatCount="indefinite" values="{";".join(fr)}"/>'
        if norm:
            def sh(t):
                nx=norm[0]*math.cos(t)-norm[1]*math.sin(t); nd=norm[0]*math.sin(t)+norm[1]*math.cos(t)
                return mix(dark,fill,.5+.62*(-.8*nx+.35*nd)-.05)
            fs=[sh(t) for t in s.th()]
            body+=f'<animate attributeName="fill" dur="{s.dur}s" begin="{-s.dur*.33:.2f}s" repeatCount="indefinite" values="{";".join(fs)}"/>'; fill=fs[i]
        return o+f'fill="{fill}"{extra}>{body}</polygon>'
    def box(s,x,y,z,w,h,d,top,side,dark):
        a,b,c,e=x-w/2,x+w/2,z-d/2,z+d/2; H=y+h
        return (s.poly([(b,y,c),(b,y,e),(b,H,e),(b,H,c)],side,norm=(1,0),dark=dark)
               +s.poly([(a,y,e),(b,y,e),(b,H,e),(a,H,e)],side,norm=(0,1),dark=dark)
               +s.poly([(a,H,c),(b,H,c),(b,H,e),(a,H,e)],top))
    def zq(s,z,x0,x1,y0,y1,fill,extra=''): return s.poly([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],fill,extra)
    def xq(s,x,z0,z1,y0,y1,fill,extra=''): return s.poly([(x,y0,z0),(x,y0,z1),(x,y1,z1),(x,y1,z0)],fill,extra)
    def cyl(s,x,y,z,r,h,top,side,dark,gid):
        """Upright cylinder: the outline never changes, so only its position is animated."""
        R=r*s.S; ry=R*s.sp; hh=h*s.S*s.cp
        ps=[s.pt((x,y,z),t) for t in s.th()]; i=round(.33*s.N)
        v=';'.join(n(a)+' '+n(b) for a,b in ps)
        mv='' if x==z==0 else f'<animateTransform attributeName="transform" type="translate" dur="{s.dur}s" begin="{-s.dur*.33:.2f}s" repeatCount="indefinite" values="{v}"/>'
        return (f'<g transform="translate({n(ps[i][0])} {n(ps[i][1])})">{mv}'
          f'<path fill="url(#{gid})" d="M{n(-R)} 0A{n(R)} {n(ry)} 0 0 0 {n(R)} 0V{n(-hh)}H{n(-R)}Z"/><ellipse cy="{n(-hh)}" rx="{n(R)}" ry="{n(ry)}" fill="{top}"/></g>')
    def plane(s,y,inner):
        """Draw inner (2D, world units, x/z) on the horizontal plane at height y; exact under this camera."""
        cy=s.cy-s.S*s.cp*y
        return (f'<g transform="translate({n(s.cx)} {n(cy)}) scale({s.S:.3f} {s.S*s.sp:.3f})"><g transform="rotate(30)">'
          f'<animateTransform attributeName="transform" type="rotate" dur="{s.dur}s" begin="{-s.dur*.33:.2f}s" repeatCount="indefinite" values="0;90"/>{inner}</g></g>')
def cylgrad(gid,side,dark): return f'<linearGradient id="{gid}"><stop offset="0" stop-color="{side}"/><stop offset=".35" stop-color="{side}"/><stop offset="1" stop-color="{dark}"/></linearGradient>'
def still(svg):
    import re
    svg=re.sub(r'<animate(Transform|Motion)?\b[^>]*/>','',svg)
    return re.sub(r'/\*anim\*/.*?/\*end\*/','',svg,flags=re.S)
