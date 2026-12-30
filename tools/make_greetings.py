"""Nightly greeting reels for Sir Dee. Run by .github/workflows/greetings.yml through the day (Manila time).
Asks the SMB portal who celebrates TOMORROW, renders their reels, and writes greetings/today.json for the 12MN Make run.
This repo is public: never print names, and never write anything about dates further ahead than tomorrow.
Test with a local feed file: python3 tools/make_greetings.py --feed feed.json --out DIR"""
import datetime as dt, hashlib, json, os, subprocess, sys, tempfile, time, urllib.parse, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
PORTAL='https://time-tracker-app-95fe.onrender.com/api/greetings/feed?date='
RAW='https://raw.githubusercontent.com/RenGPro1985/sirdee-content/main/greetings/'
MONTHS='Enero Pebrero Marso Abril Mayo Hunyo Hulyo Agosto Setyembre Oktubre Nobyembre Disyembre'.split()
B_LINES=['Mas gising pa sa kape. Mas maaasahan pa sa WiFi.','Edad: 404 Not Found.','Fresh pa rin. Source: siya mismo.','Upgraded version. Walang bug.','Level up! Bagong taon, bagong buff.',
 'Hindi tumatanda. Nag-a-update lang.','Certified puyat. Certified pogi o ganda. Verified!','Battery: 100%. Tulog: pending.','May bagong candle. Same good vibes.','Wish granted: isang mahabang tulog!',
 'Birthday mode: ON. Notifications: puno ng bati.','Isang taong mas wais. Isang kapeng mas matapang.']
W_LINES=['{Y} nang puyat. Blooming pa rin!','{Y} ng tiyaga, tawa at kape.','Loyalty level: legendary.','{Y} na. Kilala na siya pati ng buwan.','{Y} ng galing. Zero ghosting.','Strong pa sa kape. Steady pa sa WiFi.']
B_CAPS=['Happy Birthday, {N}! 🎂 Confidential ang edad, pero hindi ang galing. Batiin natin siya sa comments! 🎉','May birthday sa team! 🎂 Happy Birthday, {N}! Drop your wish sa comments. 🎉',
 'System update complete: mas wais at mas masaya na si {N}! 🎂 Happy Birthday! Bati na sa comments. 🥳','Priority queue muna tayo ngayon: Happy Birthday, {N}! 🎂 Ano ang wish mo para sa kanya? 💛']
W_CAPS=['Happy Workiversary, {N}! 🏆 {Y} ng puyat, tawa at tiyaga. Salamat! Batiin natin siya sa comments. 🎉','{Y} na si {N} sa team! 🏆 Mas matibay pa sa WiFi. Happy Workiversary! 💛','Saludo sa\'yo, {N}! 🏆 {Y} ng sipag at malasakit. Drop a ❤️ para sa kanya.']
TAGS={'birthday':'#HappyBirthday #fyp #viral #BuhayVA #NightShiftPH #BuhayPuyat #SirDee #KasamaSaPuyat','workiversary':'#Workiversary #fyp #viral #BuhayVA #NightShiftPH #BuhayPuyat #SirDee #KasamaSaPuyat','monthly':'#Celebrants #HappyBirthday #fyp #viral #BuhayVA #NightShiftPH #BuhayPuyat #SirDee #KasamaSaPuyat'}
def h(*a): return int(hashlib.sha256('|'.join(map(str,a)).encode()).hexdigest(),16)
def yrs(n): return 'Isang taon' if n==1 else f'{n} taon'
def get(url,headers=None,tries=4,timeout=90):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=headers or {}),timeout=timeout) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400,401,403,404) or i==tries-1: raise SystemExit(f'Request failed: HTTP {e.code}')
        except Exception as e:
            if i==tries-1: raise SystemExit(f'Request failed: {type(e).__name__}')
        time.sleep(20*(i+1))   # the free portal server may be waking up
def token():
    u=os.environ['ACTIONS_ID_TOKEN_REQUEST_URL']+'&audience=smb-portal-greetings'
    return json.loads(get(u,{'Authorization':'bearer '+os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN']}))['value']
def photo(p,tmp,i):
    u=p.get('photo')
    if not u: return None
    if os.path.isfile(u) and '--feed' in sys.argv: return u
    host=urllib.parse.urlparse(u).hostname or ''
    if not u.startswith('https://') or not (host.endswith('.slack-edge.com') or host.endswith('.gravatar.com')): return None
    try: b=get(u,tries=2,timeout=40)
    except SystemExit: return None      # fall back to the initial card rather than skip the greeting
    f=os.path.join(tmp,f'p{i}'); open(f,'wb').write(b)
    return f if subprocess.run(['ffprobe','-v','error',f],capture_output=True).returncode==0 else None
def main():
    a=sys.argv; now=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))); today=os.environ.get('FOR_TODAY')=='true'; day=(now+dt.timedelta(days=0 if today else 1)).date().isoformat()
    if '--feed' not in a and now.hour<2 and not today: print('After midnight: tonight\'s queue is left alone.'); return   # a late GitHub start must not replace it
    out=a[a.index('--out')+1] if '--out' in a else os.path.join(ROOT,'greetings'); os.makedirs(out,exist_ok=True); tj=os.path.join(out,'today.json')
    old=json.load(open(tj)) if os.path.exists(tj) else {}
    # a monthly reel asked for by hand stays in the queue when the backup run comes along
    force=os.environ.get('MONTHLY')=='true' or (old.get('date')==day and old.get('month') is True)
    if '--feed' in a: feed=json.load(open(a[a.index('--feed')+1])); day=feed['date']
    else: feed=json.loads(get(PORTAL+day+('&monthly=1' if force else ''),{'Authorization':'Bearer '+token()}))
    assert feed['date']==day
    sig=hashlib.sha256(json.dumps(feed,sort_keys=True).encode()).hexdigest()[:12]
    if old.get('date')==day and old.get('sig')==sig: print('Already queued for this date.'); return
    items=[]; tmp=tempfile.mkdtemp()
    def render(mode,people,extra,n):
        js=os.path.join(tmp,f'{n}.json'); json.dump({'people':people,**extra},open(js,'w'))
        name=f'{day}-{sig}-{n}.mp4'; subprocess.run([sys.executable,os.path.join(HERE,'render_greeting.py'),mode,os.path.join(out,name),js],check=True); return RAW+name
    for i,p in enumerate(feed['occasions']):
        k,N,y=p['kind'],p['name'],p.get('years') or 1; s=h(N,k)+int(day[:4]); bd=k=='birthday'
        q={'name':N,'kind':k,'years':y,'photo':photo(p,tmp,i),'skit':s+i,'line':(B_LINES if bd else W_LINES)[(s//7+i)%len(B_LINES if bd else W_LINES)]}
        cap=(B_CAPS if bd else W_CAPS)[(s//11+i)%len(B_CAPS if bd else W_CAPS)]
        Y=yrs(y) if cap.startswith('{Y}') or '. {Y}' in cap or '🏆 {Y}' in cap else yrs(y).lower()
        items.append({'kind':k,'video':render('single',[q],{},i),'caption':cap.replace('{N}',N).replace('{Y}',Y)+' '+TAGS[k]})
    m=feed.get('monthly')
    if m:
        col=[[2,131,53],[240,130,160],[21,66,151],[232,93,84]]; ps=[]; cb=cw=0
        for i,p in enumerate(m):
            bd=p['kind']=='birthday'; L=B_LINES if bd else W_LINES; j=cb if bd else cw; cb+=bd; cw+=not bd
            ps.append({'name':p['name'],'kind':p['kind'],'years':p.get('years') or 1,'photo':photo(p,tmp,f'm{i}'),'bg':col[i%4],'line':L[(int(day[5:7])*5+j)%len(L)]})
        mon=MONTHS[int(day[5:7])-1]
        items.append({'kind':'monthly','video':render('monthly',ps,{'month':mon},'m'),'caption':f'Attendance check! 📋 Lahat ng celebrants ng {mon}, present! 🎂🏆 Sino ang babatiin mo? Tag mo na sa comments. 🎉 '+TAGS['monthly']})
    for f in os.listdir(out):            # keep only what tonight's run needs; Facebook keeps its own copy
        if f.endswith('.mp4') and not f.startswith(day): os.remove(os.path.join(out,f))
    json.dump({'date':day,'sig':sig,'month':force,'items':items},open(tj,'w'),ensure_ascii=False,indent=1)
    print(f'Queued {len(items)} greeting reel(s).')
if __name__=='__main__': main()
