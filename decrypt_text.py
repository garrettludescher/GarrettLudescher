import re, random
random.seed(11)
RED="#B3121E"; REDT="#D8323F"
GLYPHS="#%&@$*+=?/\\<>{}[]ΔΣΩΨ§¶01"
def kf(i):
    g=random.sample(GLYPHS,6)
    steps="".join(f'{k*16}%{{content:"{(c if c not in "\\\"" else "#")}"}}' for k,c in enumerate(g))
    return f"@keyframes scr{i}{{{steps}100%{{content:\"\"}}}}"
CSS=("".join(kf(i) for i in range(4))+
".dc{position:relative;display:inline-block;-webkit-text-fill-color:transparent;animation:dcshow .01s step-end var(--r) forwards}"
"@keyframes dcshow{to{-webkit-text-fill-color:currentColor}}"
".dc::after{content:'';position:absolute;left:0;top:0;width:100%;text-align:center;-webkit-text-fill-color:"+REDT+";color:"+REDT+";animation:scr0 var(--t) steps(6,end) var(--s) forwards}"
".dc:nth-child(4n+1)::after{animation-name:scr1}.dc:nth-child(4n+2)::after{animation-name:scr2}.dc:nth-child(4n+3)::after{animation-name:scr3}"
".w{display:inline-block;white-space:nowrap}"
"@keyframes plane{0%,100%{transform:translate(0,0) rotate(0)}50%{transform:translate(10px,-10px) rotate(-6deg)}}"
"@keyframes glow{0%,100%{box-shadow:0 0 0 rgba(30,155,255,0)}50%{box-shadow:0 0 46px rgba(30,155,255,.35)}}"
".plane{animation:plane 2.4s ease-in-out infinite}.pulse{animation:tilt 8s ease-in-out infinite,glow 2.4s ease-in-out infinite}"
"@media (prefers-reduced-motion:reduce){.dc{animation:none;-webkit-text-fill-color:currentColor}.dc::after{display:none}}")
TILT="@keyframes tilt{0%,100%{transform:perspective(1400px) rotateX(3.5deg) rotateY(-4.5deg) translateY(0)}50%{transform:perspective(1400px) rotateX(-2.5deg) rotateY(4.5deg) translateY(-6px)}}"
TOK=re.compile(r'(<[^>]+>)|(&[#a-zA-Z0-9]+;)|(\s+)|([^<&\s])')
def encrypt(inner,t0,step,dur):
    out=[]; t=t0; word=[]
    def flush():
        if word: out.append('<span class="w">'+"".join(word)+'</span>'); word.clear()
    for m in TOK.finditer(inner):
        tag,ent,ws,ch=m.groups()
        if tag:
            if tag.startswith("<br"): flush(); out.append(tag); t+=0.15
            else: flush(); out.append(tag)
        elif ws: flush(); out.append(" ")
        else:
            c=ent or ch
            word.append(f'<span class="dc" style="--s: {t:.2f}s; --t: {dur:.2f}s; --r: {t+dur:.2f}s">{c}</span>'); t+=step
    flush(); return "".join(out), t
def strip_tl(inner):
    parts=re.split(r'(<br\s*/?>)',inner); res=[]
    for p in parts:
        m=re.match(r'<span class="tl[^"]*" style="[^"]*">(.*)</span>$',p,re.S)
        res.append(m.group(1) if m else p)
    return "".join(res)
def glass_ranges(s):
    rs=[]
    for m in re.finditer(r'<div class="(glass|pulse)"',s):
        i=m.start(); depth=0
        for t in re.finditer(r'<(/?)div\b',s[i:]):
            depth+= -1 if t.group(1) else 1
            if depth==0: rs.append((i,i+t.end())); break
    return rs
for n in ["Main","Profile","Menu","Loans","Sponsors","Disclaimer","Follow"]:
    p=f"project/{n}.dc.html"; s=open(p).read()
    s=re.sub(r'@keyframes tilt\{.*?\}\}',TILT,s,count=1)
    s=s.replace("</style>\n</helmet>",CSS+"</style>\n</helmet>",1)
    t=0.25
    def h1(m):
        global t
        inner=strip_tl(m.group(2)); enc,t=encrypt(inner,0.25,0.045,0.32); return m.group(1)+enc+"</h1>"
    s=re.sub(r'(<h1[^>]*>)(.*?)</h1>',h1,s,count=1,flags=re.S)
    tt=t+0.2
    G=glass_ranges(s); offs=[]
    def para(m):
        global tt
        if any(a<=m.start()<b for a,b in G): return m.group(0)
        sz=int(re.search(r'font-size: (\d+)px',m.group(1)).group(1))
        if sz<40: return m.group(0)
        enc,tt=encrypt(m.group(2),tt,0.018,0.26); tt+=0.1
        return f'<p {m.group(1)}>{enc}</p>'
    s=re.sub(r'<p (style="[^"]*")>(.*?)</p>',para,s,flags=re.S)
    if n=="Sponsors":
        s=s.replace('<div class="glass" style=','<div class="glass pulse" style=',1).replace('<svg width="96" height="96"','<svg class="plane" width="96" height="96"',1)
    open(p,"w").write(s)
    print(n,s.count('class="dc"'))
