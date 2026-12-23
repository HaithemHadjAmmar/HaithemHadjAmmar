"""Redraws the header, pipeline, project cards and skills.
Setup, from this folder: npm i @fontsource-variable/archivo && pip install fonttools brotli
Run: python3 build.py"""
import math,os
from lib3d import *
OUT='../../assets/profile'; os.makedirs(OUT,exist_ok=True)
# Sidi Bou Said: lime-washed white, door blue, noon shade, brass studs
SKY,DEEP,WHITE,SHADE,BRASS,BRASSD,PALE='#1550a8','#0b2f6b','#ffffff','#8fb1e3','#ffb930','#c97a0a','#cfe0fa'
def save(name,svg):
    open(f'{OUT}/{name}.svg','w').write(svg); open(f'{OUT}/{name}-still.svg','w').write(still(svg))
    print(name,len(svg)//1024,'KB')
def svg(w,h,title,style,defs,body,r=20):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>'
     f'<defs>{defs}</defs><style>{style}</style><rect width="{w}" height="{h}" rx="{r}" fill="{SKY}"/>{body}</svg>')

def petals(k,r,wd,col,fill='none',off=0):
    return ''.join(f'<path transform="rotate({360/k*i+off})" d="M0 0C{r*.35} {-r*.45} {r*.35} {-r*.75} 0 {-r}C{-r*.35} {-r*.75} {-r*.35} {-r*.45} 0 0Z" fill="{fill}" stroke="{col}" stroke-width="{wd}"/>' for i in range(k))
def star(r,col): return ''.join(f'<rect x="{-r}" y="{-r}" width="{2*r}" height="{2*r}" transform="rotate({a})" fill="none" stroke="{col}" stroke-width=".045"/>' for a in(0,45))
def border(e,col,w=.05): return f'<rect x="{-e}" y="{-e}" width="{2*e}" height="{2*e}" fill="none" stroke="{col}" stroke-width="{w}"/>'

# ---------------------------------------------------------------- hero
def hero():
    W,H=1000,740; c=Cam(572,628,84,pitch=30,dur=12,steps=12); L=[]
    E=1.5;T=.14
    def slab(pattern): return c.box(0,0,0,2*E,T,2*E,WHITE,WHITE,SHADE)+c.plane(T,border(E-.12,SKY)+pattern)
    corners=[(-1,-1),(1,-1),(-1,1),(1,1)]
    # deploy: shipping containers
    def cont(x,z):
        w,h=.92,.6;o=c.box(x,T,z,w,h,w,'#ffd77d',BRASS,BRASSD);k=''
        for i in range(5):
            u=-.34+i*.17
            k+=c.zq(z+w/2+.004,x+u-.025,x+u+.025,T+.08,T+h-.08,BRASSD)+c.xq(x+w/2+.004,z+u-.025,z+u+.025,T+.08,T+h-.08,'#8f5705')
        return o+k
    dep=slab(star(.42,SKY))+cont(-.8,-.8)+cont(.8,-.8)+cont(-.8,.8)+cont(.8,.8)
    # data: cylinders
    q=.82
    def cy(x,z): return ''.join(c.cyl(x*q,T+i*.2,z*q,.36,.17,WHITE if i<2 else PALE,WHITE,SHADE,'cg') for i in range(3))
    data=slab(petals(8,.62,.035,SKY)+star(.42,SKY))+cy(-1,-1)+cy(1,-1)+cy(-1,1)+cy(1,1)
    # api: blocks, higher at the corners
    def bl(x,z,h,s=.42): return c.box(x,T,z,s,h,s,PALE,WHITE,SHADE)
    api=slab(star(.6,SKY)+petals(4,.95,.035,SKY,off=0))+bl(-.95,-.95,.62)+bl(.95,-.95,.62)+bl(-.95,.95,.62)+bl(.95,.95,.62)
    # web: browser windows standing on each edge
    def win_z(z,s,front):
        w,h=1.7,.86; o=c.box(0,T,z,w,h,.07,WHITE,WHITE,SHADE)
        if front:
            f=z+.036;y=T
            o+=c.zq(f,-w/2+.06,w/2-.06,y+.06,y+h-.2,SKY)+''.join(c.zq(f,-w/2+.1+i*.11,-w/2+.17+i*.11,y+h-.13,y+h-.06,[BRASS,SKY,SHADE][i]) for i in range(3))
            o+=c.zq(f,-w/2+.16,-.05,y+.4,y+.56,WHITE)+c.zq(f,-w/2+.16,-.25,y+.28,y+.34,PALE)+c.zq(f,-w/2+.16,-w/2+.5,y+.13,y+.22,BRASS)+c.zq(f,.12,w/2-.14,y+.13,y+.56,PALE)
        return o
    def win_x(x,s,front):
        w,h=1.7,.86; o=c.box(x,T,0,.07,h,w,WHITE,WHITE,SHADE)
        if front:
            f=x+.036;y=T; Q=lambda a,b,u,v,col:c.xq(f,-b,-a,u,v,col)
            o+=Q(-w/2+.06,w/2-.06,y+.06,y+h-.2,SKY)+''.join(Q(-w/2+.1+i*.11,-w/2+.17+i*.11,y+h-.13,y+h-.06,[BRASS,SKY,SHADE][i]) for i in range(3))
            o+=Q(-w/2+.16,-.05,y+.4,y+.56,WHITE)+Q(-w/2+.16,-.25,y+.28,y+.34,PALE)+Q(-w/2+.16,-w/2+.5,y+.13,y+.22,BRASS)+Q(.12,w/2-.14,y+.13,y+.56,PALE)
        return o
    e=1.12
    web=slab(petals(8,.8,.035,SKY))+win_z(-e,0,0)+win_x(-e,0,0)+win_z(e,0,1)+win_x(e,0,1)
    # mobile: phones
    def ph(z=None,x=None,front=False):
        w,h,d=.62,1.12,.09
        if z is not None:
            o=c.box(0,T,z,w,h,d,PALE,WHITE,SHADE)
            if front:
                f=z+d/2+.002;o+=c.zq(f,-.25,.25,T+.07,T+h-.07,DEEP)+c.zq(f,-.18,.18,T+.72,T+.94,BRASS)+''.join(c.zq(f,-.18,.18-.07*i,T+.5-.13*i,T+.58-.13*i,WHITE) for i in range(3))
        else:
            o=c.box(x,T,0,d,h,w,PALE,WHITE,SHADE)
            if front:
                f=x+d/2+.002;Q=lambda a,b,u,v,col:c.xq(f,-b,-a,u,v,col)
                o+=Q(-.25,.25,T+.07,T+h-.07,DEEP)+Q(-.18,.18,T+.72,T+.94,BRASS)+''.join(Q(-.18,.18-.07*i,T+.5-.13*i,T+.58-.13*i,WHITE) for i in range(3))
        return o
    p=.92
    mob=slab(petals(4,1.05,.035,SKY,off=45)+petals(8,.5,.035,SKY,fill=PALE))+ph(z=-p)+ph(x=-p)+ph(z=p,front=True)+ph(x=p,front=True)
    layers=[('Deploy','GitHub Actions, OVH',dep),('Data','MySQL, MongoDB',data),('API','Laravel, NestJS, REST',api),('Web','React, Next.js, Vue.js',web),('Mobile','Flutter, React Native',mob)]
    lift=[0,-94,-188,-282,-380]; squeeze=[0,-80,-158,-236,-318]
    st='.pk{opacity:0}/*anim*/.pk{animation:pk 6s linear infinite}@keyframes pk{0%{opacity:0;transform:none}6%,88%{opacity:1}100%{opacity:0;transform:translateY(-390px)}}'
    c2=Cam(362,618,84,pitch=30,dur=5,steps=8)
    pk=''.join(f'<g class="pk" style="animation-delay:{-d}s">{c2.box(0,0,0,.2,.2,.2,"#ffd77d",BRASS,BRASSD)}</g>' for d in(0,1.5,3,4.5))
    pk=f'<path d="M362 610V226" stroke="{BRASS}" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round" opacity=".7"/>'+pk
    body=''
    for i,(a,b,g) in enumerate(layers):
        st+=f'@keyframes l{i}{{0%,100%{{transform:translateY({lift[i]-squeeze[i]}px)}}45%,65%{{transform:translateY(0)}}}}.l{i}{{animation:l{i} 9s ease-in-out infinite}}'
        ly=606; lab=(f'<path d="M698 {ly}H772" stroke="{BRASS}" stroke-width="2.5"/><circle cx="698" cy="{ly}" r="4.5" fill="{BRASS}"/>'
             +text(a,786,ly+3,27,WHITE,750,110)+text(b,786,ly+27,18,PALE,480,100))
        body+=f'<g transform="translate(0 {lift[i]})"><g class="l{i}">{g}{lab}</g></g>'
    # security: a brass ring that sweeps the whole stack, half behind it and half in front
    e=1.62;t=.1;Z=lambda z,k:c.poly([(-e,0,z),(e,0,z),(e,t,z),(-e,t,z)],k);X=lambda x,k:c.poly([(x,0,-e),(x,0,e),(x,t,e),(x,t,-e)],k)
    st+='@keyframes sc{0%,100%{transform:translateY(14px)}50%{transform:translateY(-460px)}}.sc{animation:sc 11s ease-in-out infinite}'
    back=f'<g transform="translate(0 -47)"><g class="sc">{Z(-e,BRASSD)}{X(-e,BRASSD)}</g></g>'; front=f'<g transform="translate(0 -47)"><g class="sc">{X(e,BRASS)}{Z(e,"#ffd77d")}</g></g>'
    st+='/*end*/'
    name=(''.join(text(t,42,118+i*68,72,WHITE,800,118,track=-2) for i,t in enumerate(['Haithem','Hadj','Ammar']))+text('Security',46,360,27,WHITE,750,110)+text('on every layer',46,386,18,PALE,480,100)+f'<path d="M190 366H362" stroke="{BRASS}" stroke-width="2.5"/><circle cx="362" cy="366" r="4.5" fill="{BRASS}"/>'
      +text('Full-stack developer',46,H-108,27,WHITE,650,104)+text('and DevSecOps',46,H-75,27,WHITE,650,104)+text('Akouda, Tunisia',46,H-40,22,PALE,480,100))
    sh=f'<ellipse cx="572" cy="634" rx="205" ry="66" fill="{DEEP}" opacity=".45"/>'
    save('hero',svg(W,H,'Haithem Hadj Ammar: a turning 3D stack of deploy, data, API, web and mobile layers with a security ring scanning it',st,cylgrad('cg',WHITE,SHADE),sh+pk+back+body+front+name))
hero()

# ---------------------------------------------------------------- skill keyboard
def keys():
    rows=[[('Laravel',1),('React',0),('Next.js',0),('Vue.js',0),('NestJS',0)],
          [('Flutter',1),('React Native',0),('NativePHP',0),('Tailwind',0)],
          [('TypeScript',0),('JavaScript',0),('PHP',0),('Dart',0),('Python',0)],
          [('MySQL',0),('SQLite',0),('Power BI',0),('Shopify',0),('OVH Cloud',0)],
          [('GitLab CI',0),('Ubuntu',0),('Play Console',0),('App Store Connect',0)],
          [('Git',0),('GitHub Actions',1),('Postman',0),('Figma',0),('Scrum',0)]]
    W=900;P=30;gap=12;rh=84;H=P*2+len(rows)*rh-10; b='';i=0
    b+=f'<rect x="12" y="12" width="{W-24}" height="{H-24}" rx="22" fill="{DEEP}"/>'
    for r,row in enumerate(rows):
        ws=[tw(k,25,650,104)+34 for k,_ in row]; ex=(W-2*P-gap*(len(row)-1)-sum(ws))/len(row); x=P;y=P+r*rh
        for (k,hot),w in zip(row,ws):
            w+=ex; top,side,ink=(BRASS,BRASSD,DEEP) if hot else (WHITE,SHADE,DEEP)
            cx=x+w/2; delay=(x/W*1.6+r*.22)
            b+=(f'<path d="M{n(x)} {y+22}h{n(w)}v38q0 12 -12 12h{n(-(w-24))}q-12 0 -12 -12z" fill="{side}"/>'
               f'<g class="k" style="animation-delay:{delay:.2f}s"><rect x="{n(x)}" y="{y}" width="{n(w)}" height="60" rx="12" fill="{mix(top,side,.35)}"/>'
               f'<rect x="{n(x+5)}" y="{y+2}" width="{n(w-10)}" height="50" rx="9" fill="{top}"/>{text(k,cx,y+36,25,ink,650,104,"middle")}</g>')
            x+=w+gap;i+=1
    st='/*anim*/.k{animation:k 5s cubic-bezier(.3,0,.2,1) infinite}@keyframes k{0%,14%,100%{transform:none}6%{transform:translateY(9px)}}/*end*/'
    save('skills',svg(W,H,'Skill keyboard',st,'',b))
keys()

# ---------------------------------------------------------------- pipeline
def pipeline():
    W,H=1000,380;D=130;y0=236;st='';b=''
    q=lambda x,y,z:(x+z*.55,y0-y-z*.42)
    def pg(ps,f): return '<polygon points="'+' '.join(n(a)+','+n(b_) for a,b_ in (q(*p) for p in ps))+f'" fill="{f}"/>'
    def bx(x,y,z,w,h,d,top,fr,sd): return (pg([(x+w,y,z),(x+w,y,z+d),(x+w,y+h,z+d),(x+w,y+h,z)],sd)+pg([(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z)],fr)+pg([(x,y+h,z),(x+w,y+h,z),(x+w,y+h,z+d),(x,y+h,z+d)],top))
    S=[('Commit','Git, GitLab'),('Review','Merge requests'),('Scan','Automated checks'),('Build','GitHub Actions'),('Deploy','OVH Cloud, stores')]
    xs=[62+i*190 for i in range(5)]
    b+=bx(-90,-22,0,1200,22,D,DEEP,'#123f8a',DEEP)
    b+='<g class="bl">'+''.join(pg([(x,0,6),(x+6,0,6),(x+6,0,D-6),(x,0,D-6)],'#1d4f9f') for x in range(-140,1120,40))+'</g>'
    back=front=''
    for i,x in enumerate(xs):
        hot=i==2; T_,F,R=('#ffd77d',BRASS,BRASSD) if hot else (WHITE,WHITE,SHADE); h=112
        back+=bx(x,0,D-12,26,h,14,T_,F,R)
        front+=bx(x,0,-4,26,h,14,T_,F,R)+bx(x,h,-4,26,20,D+6,T_,F,R)
        if hot: front+='<g class="bm">'+f'<polygon points="{" ".join(n(a)+","+n(c_) for a,c_ in (q(x+13,4,10),q(x+13,4,D-12),q(x+13,h,D-12),q(x+13,h,10)))}" fill="{BRASS}"/></g>'
    s=56;z=(D-s)/2;cube=lambda t,f,r_:bx(-s/2,0,z,s,s,s,t,f,r_)
    sx=xs[2]+13; cl=lambda i,x,w:f'<clipPath id="{i}"><polygon points="'+' '.join(n(a)+','+n(c_) for a,c_ in (q(x,-20,0),q(x+w,-20,0),q(x+w,-20,D+400),q(x,-20,D+400)))+f' {n(x)},-50"/></clipPath>'
    # raw work is white; once through the scan gate it is sealed in brass
    defs=f'<clipPath id="a"><path d="M-300 400V-60H{n(q(sx,0,D/2)[0])}V400Z"/></clipPath><clipPath id="b"><path d="M1400 400V-60H{n(q(sx,0,D/2)[0])}V400Z"/></clipPath>'
    run=lambda g:''.join(f'<g class="cu" style="animation-delay:{-k*3}s" transform="translate({130+k*300} 0)">{g}</g>' for k in range(4))
    lock=lambda:''.join([f'<g transform="translate(0 {y0-s/2-z*.42:.1f}) translate({z*.55:.1f} 0)"><rect x="-11" y="-5" width="22" height="17" rx="3" fill="{DEEP}"/><path d="M-6.500 -5v-5a6.500 6.500 0 0 1 13 0v5" fill="none" stroke="{DEEP}" stroke-width="4"/></g>'])
    b+=back+f'<g clip-path="url(#a)">{run(cube(WHITE,PALE,SHADE))}</g><g clip-path="url(#b)">{run(cube("#ffd77d",BRASS,BRASSD)+lock())}</g>'+front
    for (a,t),x in zip(S,xs): b+=text(a,x-22,y0+66,28,WHITE,750,110)+text(t,x-22,y0+94,19,PALE,480,100)
    st='.bm{opacity:.35}/*anim*/.bl{animation:bl 2.02s linear infinite}@keyframes bl{to{transform:translateX(40px)}}.cu{animation:cu 12s linear infinite}@keyframes cu{from{transform:translateX(-110px)}to{transform:translateX(840px)}}.bm{animation:bm 3s ease-in-out infinite}@keyframes bm{0%,100%{opacity:.2}50%{opacity:.6}}/*end*/'
    st=st.replace('-110px','-110px').replace('840px','1090px').replace('2.02s','.4s')
    save('pipeline',svg(W,H,'A 3D pipeline: commit, review, scan, build, deploy',st,defs,f'<svg width="{W}" height="{H}">{b}</svg>'))
pipeline()

# ---------------------------------------------------------------- project cards
CW,CH=480,270
def card(name,title,tech,obj,style='',defs='',ts=33):
    b=f'<ellipse cx="350" cy="190" rx="105" ry="34" fill="{DEEP}" opacity=".45"/>'+obj
    parts=title.split('\n'); y=58
    for p_ in parts: b+=text(p_,28,y,ts,WHITE,800,112,track=-.5); y+=37
    for i,t in enumerate(tech.split('\n')): b+=text(t,28,CH-28-(len(tech.split(chr(10)))-1-i)*25,20,PALE,500,100)
    save(name,svg(CW,CH,title.replace('\n',' '),style,defs,b,18))
G=cylgrad('cg',WHITE,SHADE); GB=cylgrad('cb',BRASS,BRASSD)
# BudgetPro: coins piling up
c=Cam(350,186,62,30,10,10); q=.72; o=''
hs={(-1,-1):5,(1,-1):5,(-1,1):5,(1,1):5}
def pile(x,z,k,d):
    return ''.join(f'<g class="co" style="animation-delay:{d+i*.18:.2f}s">'+c.cyl(x*q,i*.2,z*q,.52,.15,'#ffd77d',BRASS,BRASSD,'cb')+'</g>' for i in range(k))
o=pile(-1,-1,6,0)+pile(1,-1,6,.3)+pile(-1,1,6,.6)+pile(1,1,6,.9)
card('budgetpro','BudgetPro','Laravel, React, Flutter\nWeb, Android, iOS',o,'/*anim*/.co{animation:co 7s ease-in infinite}@keyframes co{0%{opacity:0;transform:translateY(-60px)}7%{opacity:1;transform:none}88%{opacity:1;transform:none}95%,100%{opacity:0;transform:none}}/*end*/',GB)
# SmartCO: pharmacy cross, extruded, lying flat so it turns like a sign
c=Cam(352,176,62,47,9,12)
def cross():
    a,b_,h=.46,1.4,.5;m=(a+b_)/2;L=b_-a;o=''
    B=lambda x,z,w,d:c.box(x,0,z,w,h,d,WHITE,WHITE,SHADE)
    o=B(0,-m,2*a,L)+B(-m,0,L,2*a)+B(0,0,2*a,2*a)+B(0,m,2*a,L)+B(m,0,L,2*a)
    P=lambda a,b:f'M{-a} {-b}H{a}V{-a}H{b}V{a}H{a}V{b}H{-a}V{a}H{-b}V{-a}H{-a}Z'
    return o+c.plane(h,f'<path d="{P(a,b_)}" fill="{WHITE}"/><path d="{P(.3,1.24)}" fill="{BRASS}"/>')
card('smartco','SmartCO','Laravel, Tailwind, Flutter\nWeb, Android, iOS',f'<g class="fl">{cross()}</g>','/*anim*/.fl{animation:fl 5s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-10px)}}/*end*/')
# JCI: globe
def globe():
    cx,cy,R=370,124,72;p=math.radians(22);N=24;o=f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#gl)"/>'
    for la in(-60,-30,0,30,60):
        a=math.radians(la);r=R*math.cos(a);y=cy-R*math.sin(a)*math.cos(p)
        pts=[]
        for i in range(73):
            t=math.radians(i*5);x3=r*math.cos(t);z3=r*math.sin(t);y3=R*math.sin(a)
            if z3*math.cos(p)+y3*math.sin(p)>=-1: pts.append((t,cx+x3,cy-(y3*math.cos(p)-z3*math.sin(p))))
        # rotate list so the arc is contiguous
        g=[k for k in range(1,len(pts)) if pts[k][0]-pts[k-1][0]>.2]
        if g: pts=pts[g[0]:]+pts[:g[0]]
        o+='<polyline fill="none" stroke="%s" stroke-width="2" points="%s"/>'%(SKY,' '.join(n(a_)+','+n(b_) for _,a_,b_ in pts))
    M=12
    for m in range(M):   # visible half of each meridian, one 30 degree step per loop
        fr=[]
        for f in range(9):
            lon=2*math.pi/M*(m+f/8); P=[]
            for i in range(13):
                a=math.pi*(i/12-.5); x3=R*math.cos(a)*math.sin(lon);z3=R*math.cos(a)*math.cos(lon);y3=R*math.sin(a)
                d=z3*math.cos(p)+y3*math.sin(p); X=cx+x3; Y=cy-(y3*math.cos(p)-z3*math.sin(p))
                if d<0:
                    q_=math.hypot(X-cx,Y-cy) or 1; X=cx+(X-cx)*R/q_; Y=cy+(Y-cy)*R/q_   # pin hidden points to the rim
                P.append(n(X)+','+n(Y))
            fr.append(' '.join(P))
        o+=f'<polyline fill="none" stroke="{SKY}" stroke-width="2" points="{fr[3]}"><animate attributeName="points" dur="2.4s" repeatCount="indefinite" values="{";".join(fr)}"/></polyline>'
    o+=f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{WHITE}" stroke-width="4"/>'
    # orbiting pin
    fr=[];k=24
    orb=lambda rng:' '.join(('M' if j==0 else 'L')+n(cx+86*math.cos(t))+' '+n(cy+28*math.sin(t)-15*math.cos(t)) for j,t in enumerate(rng))
    back=orb([math.pi+math.pi*i/20 for i in range(21)]);front=orb([math.pi*i/20 for i in range(21)])
    full=orb([2*math.pi*i/40 for i in range(41)])
    pre=f'<path d="{back}" fill="none" stroke="{BRASS}" stroke-width="3" opacity=".6"/>'
    post=f'<path d="{front}" fill="none" stroke="{BRASS}" stroke-width="3"/><circle r="9" fill="{BRASS}" cx="0"><animateMotion dur="6s" repeatCount="indefinite" path="{front} {back.replace("M","L",1)}"/><animate attributeName="opacity" dur="6s" repeatCount="indefinite" calcMode="discrete" values="1;0" keyTimes="0;.5"/></circle>'
    return pre+o+post
card('jci','JCI World\nCongress 2025','React, Laravel, NativePHP\nWeb, Android, iOS',globe(),'',f'<radialGradient id="gl" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="{WHITE}"/><stop offset=".55" stop-color="{PALE}"/><stop offset="1" stop-color="{SHADE}"/></radialGradient>',29)
# Petzo: parcel
c=Cam(350,186,62,30,9,12)
def parcel():
    s,h=1.7,1.35;o=c.box(0,0,0,s,h,s,WHITE,WHITE,SHADE);f=s/2+.004;w=.17
    o+=c.zq(f,-w,w,0,h,BRASS)+c.xq(f,-w,w,0,h,BRASS)
    o+=c.plane(h,f'<path d="M{-w} {-s/2}H{w}V{-w}H{s/2}V{w}H{w}V{s/2}H{-w}V{w}H{-s/2}V{-w}H{-w}Z" fill="{BRASS}"/>')
    # paw, same on both visible sides
    def paw(Q):
        return ''
    return o
paw='<g fill="%s"><ellipse cy=".1" rx=".2" ry=".17"/><ellipse cx="-.24" cy="-.1" rx=".08" ry=".11"/><ellipse cx="-.09" cy="-.22" rx=".08" ry=".11"/><ellipse cx=".09" cy="-.22" rx=".08" ry=".11"/><ellipse cx=".24" cy="-.1" rx=".08" ry=".11"/></g>'%SKY
tops=''.join(f'<g transform="rotate({a}) translate(.5 -.5) rotate(0) scale(.8)">{paw}</g>' for a in(0,90,180,270))
card('petzo','Petzo Planet','Shopify, GitHub Actions\nOVH Cloud, UI/UX',f'<g class="hp">{parcel()}{c.plane(1.35,tops)}</g>','/*anim*/.hp{animation:hp 3.2s cubic-bezier(.4,0,.4,1) infinite}@keyframes hp{0%,40%,100%{transform:none}20%{transform:translateY(-22px)}}/*end*/')
# Electro-BS: chip
c=Cam(356,168,50,34,10,10)
def chip():
    o=c.box(0,0,0,3.1,.14,3.1,PALE,WHITE,SHADE)
    tr=''.join(f'<g transform="rotate({a})">'+''.join(f'<path d="M{x} -.95V-1.2L{x*1.35:.2f} -1.38" fill="none" stroke="{SKY}" stroke-width=".05"/><circle cx="{x*1.35:.2f}" cy="-1.38" r=".07" fill="{SKY}"/><path class="tr" pathLength="10" d="M{x} -.8V-1.2L{x*1.35:.2f} -1.38" fill="none" stroke="{BRASSD}" stroke-width=".07" stroke-dasharray="3 20" style="animation-delay:{j*.25+a/200:.2f}s"/>' for j,x in enumerate((-.6,-.2,.2,.6)))+'</g>' for a in(0,90,180,270))
    o+=c.plane(.14,tr)+c.box(0,.14,0,1.75,.42,1.75,DEEP,'#2a62b8',DEEP)
    o+=c.plane(.56,border(.68,SHADE,.04)+f'<rect x="-.3" y="-.3" width=".6" height=".6" rx=".08" fill="{BRASS}"/>')
    return o
card('electro','Electro-BS','Laravel, Flutter\nShop and POS app',chip(),'.tr{stroke-dashoffset:4}/*anim*/.tr{animation:tr 2.4s linear infinite}@keyframes tr{from{stroke-dashoffset:4}to{stroke-dashoffset:-10}}/*end*/')
# Rhouma Decobat: white house with a dome being laid course by course
c=Cam(350,192,62,30,11,12)
def house():
    o='';s=1.9
    for i in range(4): o+=f'<g class="cr" style="animation-delay:{i*.5}s">'+c.box(0,i*.36,0,s,.345,s,WHITE,WHITE,SHADE)+'</g>'
    f=s/2+.004
    def door(Q): return Q(-.24,.24,0,.86,SKY)+Q(-.17,.17,.07,.79,DEEP)+Q(-.75,-.45,.72,1.06,SKY)+Q(.45,.75,.72,1.06,SKY)
    o+=f'<g class="cr" style="animation-delay:2.1s">'+door(lambda a,b,u,v,k:c.zq(f,a,b,u,v,k))+door(lambda a,b,u,v,k:c.xq(f,-b,-a,u,v,k))+'</g>'
    R=.66*62;y=192-62*c.cp*1.43
    o+=f'<g class="cr" style="animation-delay:2.6s"><path d="M{350-R} {y}A{R} {R} 0 0 1 {350+R} {y}A{R} {R*.5} 0 0 1 {350-R} {y}Z" fill="url(#cg)"/><path d="M350 {y-R}v-16" stroke="{BRASS}" stroke-width="4"/><circle cx="350" cy="{y-R-18}" r="6" fill="{BRASS}"/></g>'
    return o
card('rhouma','Rhouma\nDecobat','Laravel, Vue.js, MySQL\nSite and dashboard',house(),'/*anim*/.cr{animation:cr 10s cubic-bezier(.2,.8,.3,1) infinite}@keyframes cr{0%{opacity:0;transform:translateY(-46px)}6%,86%{opacity:1;transform:none}93%,100%{opacity:0;transform:none}}/*end*/',G)
