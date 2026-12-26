"""Sir Dee greeting reels: cartoon skit + real photo reveal. 1080x1920, 30 fps. Free tools only (cairo + ffmpeg).
python3 render_greeting.py single|monthly out.mp4 people.json   (add --stills 1.5,4 to write PNGs only)"""
import cairocffi as C, math, json, sys, subprocess, random, os, numpy as np
from scipy.io import wavfile
W,H,FPS,SR=1080,1920,30,44100
NAVY=(20,26,46);INK=(243,241,234);AMB=(245,184,74);CARD=(34,42,68);RED=(232,93,84);TEAL=(2,131,53);PINK=(240,130,160);DK=(26,24,34)
c=None
def col(k,a=1): c.set_source_rgba(k[0]/255,k[1]/255,k[2]/255,a)
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=cl(x); return 1-(1-x)**3
def back(x):
    x=cl(x); s=1.9; return 1+(s+1)*(x-1)**3+s*(x-1)**2
def rr(x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def ell(x,y,rx,ry): c.save(); c.translate(x,y); c.scale(rx,ry); c.new_path(); c.arc(0,0,1,0,2*math.pi); c.restore()
def font(sz,b=True): c.select_font_face('Poppins',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if b else C.FONT_WEIGHT_NORMAL); c.set_font_size(sz)
def tw(s): return c.text_extents(s)[4]
def text(s,x,y,sz,k,b=True,maxw=None):
    font(sz,b)
    if maxw and tw(s)>maxw: sz*=maxw/tw(s); font(sz,b)
    col(k); c.move_to(x-tw(s)/2,y); c.show_text(s)
def wrap(s,mw):
    L=[];q=''
    for w in s.split():
        t=(q+' '+w).strip()
        if tw(t)<=mw: q=t
        else: L.append(q); q=w
    return L+[q]
def moon(x,y,r,bg):
    ell(x,y,r,r); col(AMB); c.fill(); ell(x+r*.45,y-r*.25,r,r); col(bg); c.fill()

def office(t,label):
    col(NAVY); c.paint()
    col((28,36,62)); c.rectangle(0,0,W,1330); c.fill()
    # window with city
    rr(110,300,860,330,24); col((14,18,36)); c.fill()
    moon(850,400,44,(14,18,36))
    R=random.Random(4)
    for i in range(16):
        x=130+i*52; h=R.randint(50,170); col((40,50,84)); c.rectangle(x,614-h,46,h); c.fill()
        for j in range(h//34):
            if R.random()<.6: col(AMB,.55+.35*math.sin(t*1.3+i+j)); c.rectangle(x+(9 if R.random()<.5 else 26),614-h+12+j*32,10,13); c.fill()
    col((52,62,98)); c.set_line_width(12); rr(110,300,860,330,24); c.stroke(); c.move_to(540,300); c.line_to(540,630); c.stroke()
    # desk
    col((112,78,62)); c.rectangle(0,1330,W,40); c.fill(); col((92,62,50)); c.rectangle(0,1370,W,130); c.fill(); col((66,44,40)); c.rectangle(0,1500,W,H-1500); c.fill(); rr(60,1550,960,300,30); col((255,255,255)); c.fill(); pic('smb_logo.png',540,1700,820)
    head(label)
HERE=os.path.dirname(os.path.abspath(__file__)); BL=(0,48,88); CREAM=(250,246,238); AS={}
def pic(f,x,y,w,a=1):
    if f not in AS: AS[f]=C.ImageSurface.create_from_png(os.path.join(HERE,'assets',f))
    s=AS[f]; k=w/s.get_width(); c.save(); c.translate(x-w/2,y-s.get_height()*k/2); c.scale(k,k); c.set_source_surface(s,0,0); c.paint_with_alpha(a); c.restore()
def head(label):
    rr(60,96,520,120,26); col((255,255,255)); c.fill(); pic('smb_logo.png',320,156,460)
    font(34); w=tw(label); z=34*min(1,420/w); font(z); rr(620,96,400,120,26); col(BL); c.fill(); text(label,820,168,34,AMB,maxw=350)
def face(x,y,s,t,mood,talk,look=0,k=DK):
    bl=1 if (t*.37+x*.001)%1>.045 else .1
    for sx in(-1,1):
        ex=x+sx*46*s
        if mood=='happy':
            col(k); c.set_line_width(10*s); c.set_line_cap(1); c.new_path(); c.arc(ex,y+8*s,19*s,math.pi,0); c.stroke()
        else:
            r=27 if mood=='shock' else 21
            ell(ex,y,r*s,r*1.15*s*bl); col((255,255,255)); c.fill(); ell(ex+look*8*s,y+2*s,r*.5*s,r*.6*s*bl); col(k); c.fill()
        ell(x+sx*84*s,y+42*s,17*s,10*s); col(PINK,.55); c.fill()
    if mood=='serious':
        col(k); c.set_line_width(9*s); c.set_line_cap(1)
        for sx in(-1,1): c.move_to(x+sx*72*s,y-44*s); c.line_to(x+sx*24*s,y-32*s); c.stroke()
    m=.25+.75*abs(math.sin(t*15)) if talk else (.75 if mood=='shock' else 0)
    if m: ell(x,y+58*s,22*s,(6+20*m)*s); col((120,34,44)); c.fill()
    else: col(k); c.set_line_width(9*s); c.set_line_cap(1); c.new_path(); c.arc(x,y+42*s,26*s,.3,math.pi-.3); c.stroke()
def monitor(x,y,t,mood,talk,screen=None):
    y+=-abs(math.sin(t*8))*10*(1 if talk else 0)
    col((58,64,86)); c.rectangle(x-26,y-60,52,60); c.fill(); rr(x-100,y-20,200,20,10); c.fill()
    rr(x-215,y-370,430,320,34); col((58,64,86)); c.fill(); rr(x-192,y-348,384,276,20); col((150,214,232)); c.fill()
    face(x,y-240,1.15,t,mood,talk,1)
    # headset
    col(DK); c.set_line_width(20); c.new_path(); c.arc(x,y-290,232,math.pi*1.12,math.pi*1.88); c.stroke()
    for sx in(-1,1): rr(x+sx*222-26,y-290,52,96,22); col(RED); c.fill()
    if screen: rr(x-150,y-150,300,58,12); col(DK); c.fill(); text(screen,x,y-108,34,AMB,maxw=280)
def mug(x,y,t,mood,talk):
    y+=-abs(math.sin(t*9))*12*(1 if talk else 0)
    for i in range(3):
        col(INK,.3); c.set_line_width(12); c.set_line_cap(1); xx=x-56+i*56; c.move_to(xx,y-300)
        for q in range(1,13): c.line_to(xx+math.sin(q*.6+t*3+i)*12,y-300-q*9)
        c.stroke()
    col(AMB); c.set_line_width(32); c.new_path(); c.arc(x+142,y-140,56,-math.pi/2,math.pi/2); c.stroke()
    c.new_path(); c.move_to(x-140,y-275); c.line_to(x+140,y-275); c.line_to(x+122,y-24); c.curve_to(x+118,y,x+100,y,x+90,y); c.line_to(x-90,y); c.curve_to(x-100,y,x-118,y,x-122,y-24); c.close_path(); col(AMB); c.fill()
    ell(x,y-275,140,26); col((226,160,54)); c.fill(); ell(x,y-273,118,18); col((74,44,34)); c.fill()
    face(x,y-170,1.05,t,mood,talk,-1)
def cake(x,y,t):
    ell(x,y,190,20); col((210,214,226)); c.fill()
    rr(x-160,y-120,320,120,20); col((250,226,200)); c.fill(); rr(x-160,y-140,320,58,26); col(PINK); c.fill()
    for i in range(6): ell(x-133+i*53,y-84,24,28+8*(i%2)); c.fill()
    for i,k in enumerate((TEAL,AMB,RED)):
        cx=x-70+i*70; rr(cx-9,y-215,18,78,6); col(k); c.fill(); f=1+.15*math.sin(t*17+i*2)
        ell(cx,y-236,13,24*f); col((255,190,70)); c.fill(); ell(cx,y-230,6,12*f); col((255,245,200)); c.fill()
def bubble(s,x,t0,t,k=INK,tail=300,top=700):
    e=back((t-t0)/.35)
    if t<t0: return
    font(58); L=wrap(s,760); h=78*len(L)+80; w=max(tw(l) for l in L)+110
    bx=cl(x-w/2,60,W-60-w)
    c.save(); c.translate(tail,top+h); c.scale(max(e,.01),max(e,.01)); c.translate(-tail,-top-h)
    rr(bx,top,w,h,44); col(k); c.fill(); c.new_path(); c.move_to(tail-34,top+h-4); c.line_to(tail+34,top+h-4); c.line_to(tail,top+h+52); c.fill()
    n=int((t-t0-.15)*30); y=top+92
    for l in L:
        font(58); col(DK); c.move_to(bx+w/2-tw(l)/2,y); c.show_text(l[:max(0,n)]); n-=len(l); y+=78
    c.restore()
IMG={}
def photo(p,x,y,w,h,rot=0,sc=1):
    """Photo is used exactly as submitted: centre-cropped and framed, never retouched."""
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(sc,sc)
    rr(-w/2-26,-h/2-26,w+52,h+52,30); col(INK); c.fill(); rr(-w/2,-h/2,w,h,16); c.save(); c.clip()
    f=p.get('photo')
    if f:
        if f not in IMG:
            png='/tmp/g_%d.png'%len(IMG); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-vf',"scale='min(1600,iw)':-2",png],check=True); IMG[f]=C.ImageSurface.create_from_png(png)
        s=IMG[f]; k=max(w/s.get_width(),h/s.get_height()); c.scale(k,k); c.set_source_surface(s,-s.get_width()/2,-s.get_height()/2*1.0); c.paint()
    else:
        col(p.get('bg',BL)); c.paint(); pic('smb_emblem.png',0,0,w*.95,.3); font(h*.5); text(p['name'][:1].upper(),0,h*.18,h*.5,INK)
    c.restore(); c.restore()
def confetti(t,t0):
    if t<t0: return
    R=random.Random(9)
    for i in range(110):
        x=R.random()*W; v=R.uniform(260,520); y=-60-R.random()*900+(t-t0+.9)*v
        c.save(); c.translate(x+math.sin(t*2+i)*30,y); c.rotate(t*R.uniform(-4,4)+i); col(R.choice((AMB,RED,TEAL,PINK,INK))); c.rectangle(-11,-7,22,14); c.fill(); c.restore()
def end(t):
    col(NAVY); c.paint(); moon(W/2,560,110,NAVY)
    text('Sir Dee',540,900,96,INK); text('Kasama mo sa puyat.',540,980,46,(201,204,216),False); text('I-follow ang @sirdee.ph',540,1070,50,AMB); rr(190,1170,700,190,30); col((255,255,255)); c.fill(); pic('smb_logo.png',540,1265,600)
def rays(t,k,cy=620):
    col(CREAM); c.paint(); c.save(); c.translate(540,cy)
    for i in range(12):
        c.rotate(math.pi/6); c.new_path(); c.move_to(0,0); c.line_to(1700,-170); c.line_to(1700,170); c.close_path(); col(AMB,.13); c.fill()
    c.restore(); pic('smb_emblem.png',540,cy+60,1060,.42)

# ---------- skits: (speaker, line, mood of monitor, mood of mug, screen text) ----------
# M = monitor, K = mug. The last line always brings in the cake. {Y} = years with the team.
BDAY=[
 [('M','URGENT! May tumanda sa team natin!','shock','shock',None),('K','Hala! Ilang taon na siya?','serious','shock',None),('M','Confidential. Naka-NDA ang edad niya.','serious','normal','EDAD: ???'),('K','Okay. Cake na lang ang pag-usapan!','happy','happy',None)],
 [('K','Bakit may 100 tabs na bukas?','normal','shock',None),('M','Naghahanap ako ng birthday gift.','serious','normal','SEARCHING...'),('K','May nahanap ka ba?','normal','normal',None),('M','Wala. Cake na lang at malakas na bati!','happy','happy',None)],
 [('M','System update available!','shock','normal','UPDATE'),('K','Ano ang bago sa version na ito?','normal','shock',None),('M','Mas wais, mas masaya, kape pa rin ang fuel.','happy','normal','VERSION: BEST'),('K','I-install na natin with cake!','happy','happy',None)],
 [('K','Bakit ka naka-headset? Wala namang call.','normal','normal',None),('M','Nag-aabang ako ng mga bati.','serious','shock','ON QUEUE: 1'),('K','Para kanino?','normal','shock',None),('M','Sa may birthday ngayon. Priority queue!','happy','happy','PRIORITY')],
 [('M','Error: masyadong maraming birthday wishes!','shock','shock','ERROR 1000'),('K','I-restart mo na lang kaya?','normal','normal',None),('M','Hindi puwede. Isang beses lang ito sa isang taon.','serious','normal',None),('K','Sige, cake muna bago troubleshoot!','happy','happy',None)],
 [('K','May meeting ba? Bakit kumpleto tayo?','normal','shock',None),('M','Oo. Isang agenda lang.','serious','normal','AGENDA: 1'),('K','Performance? Report? Deadline?','normal','shock',None),('M','Cake. Meeting adjourned!','happy','happy','APPROVED')],
]
WIV=[
 [('M','May mas tumagal pa kaysa sa charger ko!','shock','shock',None),('K','Hala! Gaano na katagal?','normal','shock',None),('M','{Y} na! Fully charged pa rin.','happy','normal','100%'),('K','Deserve niya ng cake!','happy','happy',None)],
 [('K','Sino iyong laging gising dito?','normal','normal',None),('M','Siya. {Y} nang hindi sumusuko.','serious','shock',None),('K','Mas matibay pa sa WiFi natin?','normal','shock',None),('M','Oo. Zero disconnection!','happy','happy','SIGNAL: FULL')],
 [('M','Loading loyalty... 100 percent.','serious','normal','LOADING'),('K','Wow, {Y} na pala siya rito?','normal','shock',None),('M','Oo. Kabisado na pati ugali ng keyboard.','happy','normal',None),('K','Palakpakan natin with cake!','happy','happy',None)],
 [('K','Bakit may confetti sa kape ko?','normal','shock',None),('M','May anniversary sa team!','happy','normal','CELEBRATE'),('K','Kasal?','normal','shock',None),('M','Hindi. {Y} sa team, at in love pa rin sa puyat!','happy','happy',None)],
]
T0=[.4,3.3,6.3,9.3]; TE=[3.1,6.1,9.1,11.6]; REVEAL=11.6
def yrs(n): return 'Isang taon' if n==1 else f'{n} taon'
def skit(p):
    L=(BDAY if p['kind']=='birthday' else WIV); return L[p.get('skit',0)%len(L)]
def say(l,p):
    y=yrs(p.get('years') or 1); return l.replace('{Y}',y if l.startswith('{Y}') else y.lower())
def bub(line,who,t0,t):
    font(58); h=78*len(wrap(line,760))+80
    bubble(line,400 if who=='M' else 700,t0,t,tail=300 if who=='M' else 800,top=940-h)
def talking(line,t0,t): return t0+.1<t<t0+.3+len(line)/26
def birthday(t,P):
    p=P['people'][0]; bd=p['kind']=='birthday'
    if t<REVEAL:
        office(t,'BIRTHDAY ALERT' if bd else 'WORK ANNIVERSARY')
        i=max(j for j in range(4) if j==0 or t>=T0[j]-.1); who,l,mm,mk,scr=skit(p)[i]; l=say(l,p); tk=talking(l,T0[i],t)
        monitor(320,1335,t,mm,tk and who=='M',scr); mug(810,1335,t,mk,tk and who=='K')
        if i==0: col(RED if bd else AMB,.10*(.5+.5*math.sin(t*6))); c.paint()
        if i==3: cake(540,1486+700*(1-ease((t-9.2)/.6)),t)
        if T0[i]<=t<TE[i]: bub(l,who,T0[i],t)
    elif t<17.2:
        u=t-REVEAL; rays(t,None); head('HAPPY BIRTHDAY' if bd else 'HAPPY WORKIVERSARY')
        confetti(t,REVEAL+.1); photo(p,540,640,650,650,-.035,max(.01,back(u/.5)))
        if u>.5: text('HAPPY BIRTHDAY,' if bd else 'HAPPY WORKIVERSARY,',540,1140,82,BL,maxw=920); text(p['name'].upper()+'!',540,1262,124,RED,maxw=920)
        if u>1.5:
            font(50)
            for i,l in enumerate(wrap(say(p['line'],p),860)): text(l,540,1350+i*66,50,BL)
    else: end(t)
def mstep(n): return 2.7 if n<=8 else max(1.8,21.6/n)
def monthly(t,P):
    N=P['people']; t1=6.2; d=mstep(len(N)); t2=t1+d*len(N); t3=t2+4
    if t<t1:
        office(t,P['month'].upper()+' CELEBRANTS'); mug(810,1335,t,'normal' if t<3.4 else 'happy',.4<t<2.6); monitor(320,1335,t,'serious',3.6<t<5.4)
        if t<3.3: bubble('Attendance check! Sino ang mga tumanda ngayong buwan?',700,.4,t,tail=800,top=680)
        else: bubble('Lahat sila, present. Walang nakatakas.',400,3.5,t)
    elif t<t2:
        i=int((t-t1)/d); u=t-t1-i*d; p=N[i]; rays(0,((44,52,92),(30,78,84),(88,48,78))[i%3]); head(P['month'].upper()+' CELEBRANTS')
        photo(p,540+900*(1-ease(u/.4)),630,600,660,(-.03,.03)[i%2])
        k=RED if p['kind']=='birthday' else TEAL; s='BIRTHDAY' if p['kind']=='birthday' else f"{p['years']} YEAR{'S' if p['years']>1 else ''} SA TEAM"
        font(44); w=tw(s)+80; rr(540-w/2,1040,w,84,42); col(k); c.fill(); text(s,540,1098,44,(255,255,255))
        text(p['name'],540,1250,116,BL,maxw=900)
        if u>.6:
            font(52)
            for j,l in enumerate(wrap(say(p['line'],p),860)): text(l,540,1345+j*70,52,BL)
    elif t<t3:
        u=t-t2; rays(0,(44,52,92)); head(P['month'].upper()+' CELEBRANTS'); n=len(N); cols=2 if n<5 else 3 if n<10 else 4; w=330 if cols==2 else 250 if n<10 else 170; confetti(t,t2+.1); rows=-(-n//cols)
        for i,p in enumerate(N):
            r,q=divmod(i,cols); m=min(cols,n-r*cols); photo(p,540+(q-(m-1)/2)*(w+90),450+r*(w+80),w,w,(-.04,.04)[i%2],max(.01,back((u-i*.12)/.45)))
        y=450+(rows-1)*(w+80)+w/2+115; k={p['kind'] for p in N}; A,B=('Happy Birthday at','Happy Workiversary!') if len(k)==2 else ('Isang malaking','Happy Birthday!' if 'birthday' in k else 'Happy Workiversary!'); text(A,540,y+20,64,BL); text(B,540,y+110,80,RED,maxw=940); text('Salamat sa puyat, tawa at tiyaga.',540,y+190,48,BL)
    else: end(t)

def audio(D,talks,pops,party,path):
    n=int(D*SR); a=np.zeros(n+SR*2); rng=np.random.default_rng(3)
    def add(t,s): i=int(t*SR); s=s[:max(0,len(a)-i)]; a[i:i+len(s)]+=s
    def pl(m,d=.35,v=.13): q=np.arange(int(d*SR))/SR; f=440*2**((m-69)/12); return v*np.exp(-q*11)*(np.sin(2*np.pi*f*q)+.4*np.sin(4*np.pi*f*q)+.15*np.sin(8*np.pi*f*q))
    b=60/112/2; ch=[(48,[60,64,67]),(45,[60,64,69]),(41,[60,65,69]),(43,[59,62,67])]; mel=[4,None,2,4,None,5,4,None]; sc=[72,74,76,79,81,84]
    i=0
    while i*b<D-1.2:
        r,k=ch[(i//8)%4]; t=i*b; loud=1.5 if party[0]<t<party[1] else .8
        if i%4==0: add(t,pl(r,.5,.22*loud))
        if i%2: [add(t,pl(m,.2,.05*loud)) for m in k]
        if mel[i%8] is not None: add(t,pl(sc[(mel[i%8]+(i//8)*2)%6],.4,.07*loud))
        q=np.arange(int(.05*SR))/SR; add(t,rng.standard_normal(len(q))*np.exp(-q*90)*.03*loud); i+=1
    for t0,t1,f in talks:   # cartoon babble, not a real voice
        t=t0
        while t<t1:
            q=np.arange(int(.075*SR))/SR; g=f*rng.uniform(.85,1.25); add(t,.12*np.sin(np.pi*q/.075)*np.sign(np.sin(2*np.pi*g*q+.0))*.6+.0); t+=rng.uniform(.085,.13)
    for t in pops: q=np.arange(int(.12*SR))/SR; add(t,.3*np.exp(-q*30)*np.sin(2*np.pi*(300*q+2400*q*q)))
    for j,m in enumerate((72,76,79,84)): add(party[0]+j*.09,pl(m,.9,.2))
    a=a[:n]; f=int(.8*SR); a[-f:]*=np.linspace(1,0,f); a/=abs(a).max(); wavfile.write(path,SR,(a*.75*32767).astype(np.int16))

def main():
    kind,out,js=sys.argv[1:4]; P=json.load(open(js)); people=P['people']
    if kind=='single':
        p=people[0]; D=19.4; fn=birthday; party=(REVEAL,17.2)
        talks=[(T0[i]+.1,T0[i]+.3+len(say(l,p))/26,190 if w=='M' else 330) for i,(w,l,*_) in enumerate(skit(p))]; pops=T0
    else:
        d=mstep(len(people)); t2=6.2+d*len(people); D=t2+6.2; fn=monthly; talks=[(.5,2.6,330),(3.6,5.4,190)]; pops=[.4,3.5]+[6.2+d*i for i in range(len(people))]; party=(t2,t2+4)
    def frame(t):
        global c
        s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); fn(t,P); return s
    if '--stills' in sys.argv:
        for t in sys.argv[-1].split(','): frame(float(t)).write_to_png(f'{out}_{t}.png')
        return
    wav=out+'.wav'; audio(D,talks,pops,party,wav); tmp=out[:-4]+'.part.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-af','loudnorm=I=-16:TP=-1.5','-ar','44100','-shortest','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    for i in range(int(D*FPS)): ff.stdin.write(bytes(frame(i/FPS).get_data()))
    ff.stdin.close()
    if ff.wait()==0: os.replace(tmp,out); os.remove(wav)
    else: sys.exit('ffmpeg failed')
if __name__=='__main__': main()
