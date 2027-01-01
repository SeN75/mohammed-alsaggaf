#!/usr/bin/env python3
"""يقرا فولدر المحتوى (من Google Drive أو من الجهاز) ويحدّث الموقع.
   python cms/sync.py --site v8 --from "محتوى-الموقع"
   python cms/sync.py --site v8 --from https://drive.google.com/drive/folders/XXXX
"""
import argparse,hashlib,html,json,math,os,re,shutil,subprocess,sys,tempfile,time,unicodedata,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
try:
    import pillow_heif;pillow_heif.register_heif_opener()
except ImportError:pass
Image.MAX_IMAGE_PIXELS=120_000_000
Y,K,R=(255,199,0),(13,11,8),(215,25,32)
IMG={'.jpg','.jpeg','.png','.webp','.heic','.heif'};VID={'.mp4','.mov','.m4v','.webm'}
MAXV=400<<20;VER='1'
NOTES=[]
def note(s):NOTES.append(s);print('  !',s)
def stop(s):print('وقفت بدون ما أغيّر شي:',s);sys.exit(2)

# ───── النصوص
def norm(s):
    s=unicodedata.normalize('NFKC',s);s=re.sub('[\u064b-\u0652\u0640\u200e\u200f\u202a-\u202e\ufeff]','',s)
    return re.sub(r'\s+',' ',s.translate(str.maketrans('أإآةى','اااهي'))).strip().lower()
PRIV=re.compile(r'[\w.+-]+@[\w-]+\.\w{2,}|(?:\+|00)?\d(?:[\s().-]?\d){8,}')
def safe(s,where):
    s=re.sub(r'\s+',' ',s.replace('\ufeff','')).strip()
    if PRIV.search(s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))):note(f'{where}: فيه رقم أو إيميل، شلته من الموقع');return ''
    return s[:160]
E=lambda s:html.escape(s,quote=True)
KEYS={'النوع':'k','دور محمد':'r','الدور':'r','الاخراج':'by','المخرج':'by','العميل':'cl','الاسم بالانجليزي':'en','الفيديو':'v','لون الطباعه':'ink','في الشريط':'strip','اخفاء':'hide','تجريبي':'demo','السنه':'y','الاسم':'t'}
INK={'اصفر':'y','احمر':'r','احمر واصفر':'k','ثلاثي':'t'}
yes=lambda s:norm(s) in('نعم','ايه','ايوه','yes');no=lambda s:norm(s) in('لا','no')
def info(d,name):
    o={}
    for f in d.iterdir():
        if f.is_file() and f.suffix.lower()=='.txt' and norm(f.stem).startswith('معلومات'):
            b=f.read_bytes()
            try:t=b.decode('utf-8-sig')
            except UnicodeDecodeError:t=b.decode('utf-16') if b[:2] in(b'\xff\xfe',b'\xfe\xff') else b.decode('cp1256','replace')
            for l in t.splitlines():
                m=re.match(r'\s*([^:：]+?)\s*[:：]\s*(.*)$',l)
                if not m:
                    if l.strip():note(f'{name}: سطر ما فهمته «{l.strip()[:40]}»')
                    continue
                k=KEYS.get(norm(m[1]))
                if k:o[k]=m[2].strip() if k=='v' else safe(m[2],name)
                else:note(f'{name}: ما أعرف «{m[1][:30]}»')
    return o

# ───── الصور: نفس طباعة الموقع بثلاثة ألوان
def screen(h,w,p,ang):
    y,x=np.mgrid[0:h,0:w];a=math.radians(ang);u=(x*np.cos(a)+y*np.sin(a))*np.pi/p;v=(-x*np.sin(a)+y*np.cos(a))*np.pi/p
    return (np.cos(u)*np.cos(v)+1)/2
def ink(im,mode,p):
    g=np.asarray(im.convert('L')).astype(float);a,b=np.percentile(g,[3,97]);g=np.clip((g-a)/(b-a+1e-6),0,1)
    md=float(np.clip(np.median(g),.02,.98));g=g**float(np.clip(math.log(.5)/math.log(md),.5,1))
    h,w=g.shape;s,s2=screen(h,w,p,45),screen(h,w,p,75);o=np.zeros((h,w,3),np.uint8);paper,mid={'y':(Y,None),'r':(R,None),'t':(Y,R),'k':(R,Y)}[mode]
    o[:]=paper
    if mode=='k':o[g>.45+.5*s2]=Y
    elif mid:o[g<.30+.48*s2]=mid
    o[g<.06+(.62 if not mid else .42)*s]=K
    return Image.fromarray(o)
def load(f):return ImageOps.exif_transpose(Image.open(f)).convert('RGB')
class Out:
    def __init__(s,site):s.d=site/'m';s.new=Path(tempfile.mkdtemp(prefix='cms-'));s.used=set();s.made=0;s.sz={}
    def name(s,f,tag,ext):
        h=hashlib.sha1(VER.encode()+tag.encode())
        with open(f,'rb') as x:
            for b in iter(lambda:x.read(1<<20),b''):h.update(b)
        n=h.hexdigest()[:12]+ext;s.used.add(n);return n
    def have(s,n):return (s.d/n).exists() or (s.new/n).exists()
    def path(s,n):return s.d/n if (s.d/n).exists() else s.new/n
    def size(s,n):
        with Image.open(s.path(n)) as i:return i.size
    def color(s,f,box,crop=None):
        n=s.name(f,f'c{box}{crop}','.webp')
        if not s.have(n):im=load(f);im=ImageOps.fit(im,crop,3,centering=(.5,.35)) if crop else im;im.thumbnail(box);im.save(s.new/n,quality=82,method=5,exif=b'');s.made+=1
        return n
    def print(s,f,mode,W=560,p=5.2,crop=None):
        n=s.name(f,f'h{mode}{W}{p}{crop}','.webp')
        if not s.have(n):
            im=load(f);im=ImageOps.fit(im,crop,3,centering=(.5,.35)) if crop else im.resize((W,max(1,round(im.height*W/im.width))),3)
            ink(im,mode,p).save(s.new/n,lossless=True,quality=90,method=5);s.made+=1
        return n
    def video(s,f,name):
        n=s.name(f,'v','.mp4')
        if not s.have(n):
            r=subprocess.run(['ffmpeg','-v','error','-y','-i',str(f),'-map','0:v:0','-map','0:a:0?','-map_metadata','-1','-vf',"scale=w='if(gt(iw,ih),min(1280,iw),min(720,iw))':h=-2",'-c:v','libx264','-preset','medium','-crf','25','-maxrate','3M','-bufsize','6M','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(s.new/n)],capture_output=True,text=True)
            if r.returncode or (s.new/n).stat().st_size>95<<20:
                (s.new/n).unlink(missing_ok=True);s.used.discard(n);note(f'{name}: الفيديو '+('ما انقرا' if r.returncode else 'طويل على الموقع')+'، ارفعه يوتيوب وحط الرابط');return None
            s.made+=1
        return n
    def frame(s,v,mode,name):
        t=s.new/('f-'+v+'.png');d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(s.path(v))],capture_output=True,text=True).stdout or 1)
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{d*.3:.2f}','-i',str(s.path(v)),'-frames:v','1',str(t)],check=True)
        o=s.print(t,mode,640),s.color(t,(1000,1250));t.unlink();return o
    def commit(s):
        s.d.mkdir(exist_ok=True)
        for f in s.new.iterdir():
            if f.name in s.used:shutil.move(str(f),s.d/f.name)
        gone=[f for f in s.d.iterdir() if f.name not in s.used]
        for f in gone:f.unlink()
        shutil.rmtree(s.new,ignore_errors=True);return len(gone)
YT=re.compile(r'(?:youtube(?:-nocookie)?\.com/(?:watch\?(?:[^\s]*&)?v=|embed/|shorts/|live/)|youtu\.be/)([\w-]{11})(?![\w-])')
def ytshot(i,tmp):
    for q in('maxresdefault','hqdefault'):
        try:
            f=tmp/(i+'.jpg');f.write_bytes(get(f'https://i.ytimg.com/vi/{i}/{q}.jpg'));im=load(f);w,h=im.size
            if h/w>.6:im=im.crop((0,int((h-w*9/16)/2),w,int((h+w*9/16)/2)))
            im.save(f,quality=95);return f
        except Exception:pass

# ───── Google Drive: فولدر «أي شخص معه الرابط يقدر يشوف»، بدون مفاتيح
def get(u,limit=MAXV):
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Accept-Language':'en'}),timeout=90) as r:
                b=r.read(limit+1)
                if len(b)>limit:raise ValueError('كبير')
                return b
        except ValueError:raise
        except Exception:
            if t==3:raise
            time.sleep(2*(t+1))
ROOT={norm(x) for x in('أفلام','مسلسلات','إعلانات','أعمال ثانية','صور محمد','فيديوهات','قبل وبعد','مخزن 7','مشاريع مخزن 7','من داخل الديكور')}
def drive(fid,to):
    "يقرا الفولدرات مستوى مستوى وينزّل الملفات بالتوازي"
    def ls(x):
        fid,to,depth=x;h=get(f'https://drive.google.com/embeddedfolderview?id={fid}#list').decode('utf8','replace')
        if 'flip-entries' not in h:raise RuntimeError('فولدر Drive ما انفتح. تأكد إن المشاركة «أي شخص معه الرابط»')
        to.mkdir(parents=True,exist_ok=True);seen=set();D=[];F=[]
        for link,name in re.findall(r'<div class="flip-entry" id="entry-[^"]+".*?<a href="([^"]+)".*?<div class="flip-entry-title">(.*?)</div>',h,re.S):
            name=re.sub(r'[\\/:*?"<>|\x00-\x1f]','_',html.unescape(name)).strip(' .') or '_';link=html.unescape(link)
            if name in seen:note(f'اسم مكرر في Drive: {name}');name='2 '+name
            seen.add(name)
            if m:=re.search(r'/folders/([\w-]+)',link):
                if depth==0 and norm(name) not in ROOT:note(f'فولدر ما أستخدمه: {name}')
                elif depth<3:D.append((m[1],to/name,depth+1))
            else:F.append((link,name,to))
        return D,F
    def pull(x):
        link,name,to=x;ext=Path(name).suffix.lower()
        if m:=re.search(r'/document/d/([\w-]+)',link):
            (to/(name+'.txt')).write_bytes(get(f'https://docs.google.com/document/d/{m[1]}/export?format=txt'))
        elif (m:=re.search(r'/d/([\w-]+)|[?&]id=([\w-]+)',link)) and ext in IMG|VID|{'.txt'}:
            try:b=get(f'https://drive.usercontent.google.com/download?id={m[1] or m[2]}&export=download&confirm=t')
            except ValueError:note(f'{name}: الملف كبير، ارفعه يوتيوب وحط الرابط');return
            if ext!='.txt' and b[:300].lstrip().lower().startswith((b'<!doctype',b'<html')):raise RuntimeError(f'Drive ما رضي ينزّل {name}، جرب بعد شوي')
            (to/name).write_bytes(b)
        elif ext:note(f'{name}: نوع ملف ما أستخدمه')
    with ThreadPoolExecutor(6) as ex:
        L=[(fid,to,0)];files=[]
        while L:
            R=list(ex.map(ls,L));L=[d for D,_ in R for d in D];files+=[f for _,F in R for f in F]
        list(ex.map(pull,files))

# ───── قراءة الفولدر
CAT={'افلام':'film','مسلسلات':'series','اعلانات':'ad','اعمال ثانيه':''}
KIND={'film':'فيلم','series':'مسلسل','ad':'إعلان','':''}
order=lambda d:sorted((p for p in d.iterdir() if not p.name.startswith(('.','~','desktop.ini'))),key=lambda p:[int(x) if x.isdigit() else x for x in re.split(r'(\d+)',norm(p.name))])
def imgs(d):return [f for f in order(d) if f.is_file() and f.suffix.lower() in IMG]
def works(src,out,tmp):
    W=[]
    for top in order(src):
        c=CAT.get(norm(top.name)) if top.is_dir() else None
        if c is None:continue
        for d in order(top):
            if not d.is_dir():continue
            n=d.name;o=info(d,n)
            if yes(o.get('hide','')):continue
            m=re.match(r'\s*((?:19|20)\d\d)\s*[-–—_]\s*(.+)$',n.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')))
            t=o.get('t') or safe(m[2] if m else n,n)
            if not t:continue
            y=o.get('y') or (m[1] if m else '');y=y if re.fullmatch(r'(19|20)\d\d',y) else ''
            mode=INK.get(norm(o.get('ink','')),'t');I=[];bad=[]
            for f in imgs(d):
                try:load(f);I.append(f)
                except Exception:note(f'{n}: الصورة {f.name} ما انفتحت')
            po=next((f for f in I if re.match('بوستر|poster',norm(f.stem))),I[0] if I else None)
            w=dict(t=t,en=o.get('en',''),y=y,k=o.get('k') or KIND[c],c=c,r=o.get('r',''),by=o.get('by',''),cl=o.get('cl',''),h='',img='',p=None,ex=[],v=None)
            if po:w['h'],w['img']=out.print(po,mode),out.color(po,(1000,1250))
            w['ex']=['m/'+out.color(f,(900,900)) for f in I if f!=po][:6]
            v=next((f for f in order(d) if f.suffix.lower() in VID),None);u=o.get('v','')
            if v and (x:=out.video(v,n)):
                a,b=out.frame(x,mode,n);W_,H_=out.size(b);w['v']=dict(src='m/'+x,th='m/'+a,ar=round(W_/H_,4))
                if not po:w['h'],w['img']=a,b
            elif u:
                if m:=YT.search(u):
                    w['v']=dict(yt=m[1],ar=.5625 if '/shorts/' in u else 1.7778);f=ytshot(m[1],tmp)
                    if f:
                        w['v']['th']='m/'+out.print(f,mode,640)
                        if not po:w['h'],w['img']=out.print(f,mode,640),out.color(f,(1000,1250))
                else:note(f'{n}: رابط الفيديو لازم يكون من يوتيوب')
            if w['h']:w['p']=out.size(w['img']);w['hs']=out.size(w['h']);w['h'],w['img']='m/'+w['h'],'m/'+w['img']
            w['strip']=not no(o.get('strip','')) and (bool(w['h']) or c=='ad');w['demo']=yes(o.get('demo',''))
            w['id']='w'+hashlib.sha1((c+n).encode()).hexdigest()[:8];W.append(w)
    return sorted(W,key=lambda w:(['film','series','ad',''].index(w['c']),-int(w['y'] or 0),w['t']))
def sub(src,name):return next((p for p in order(src) if p.is_dir() and norm(p.name)==norm(name)),None)

# ───── الكتابة في الصفحة
def im(p,s,alt='',cls='',lazy=True):return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{p}" width="{s[0]}" height="{s[1]}" alt="{E(alt)}"'+(' loading="lazy" decoding="async"' if lazy else '')+'>'
def hit(w):return f'<button class="hit" type="button" data-w="{w["id"]}" aria-label="{E(w["t"])}، افتح التفاصيل"></button>'
SLOT='<span class="slot"><b>إعلان</b><i>المكان محجوز</i></span>'
def count(n):return 'عمل واحد' if n==1 else 'عملان' if n==2 else f'{n} أعمال' if n<11 else f'{n} عملًا'
def build(W,deck,ba):
    # «تجريبي: نعم» مثال للشرح، ما يطلع في الموقع
    W=[w for w in W if not w['demo']]
    S=[w for w in W if w['strip'] and w['c']]
    def frame(w):
        meta=''.join(f'<span{x}>{E(t)}</span>' for t,x in((w['y'],''),(w['cl'],''),(w['r'],' dir="ltr"')) if t) or '<span>ينضاف من محمد</span>'
        return f'<li class="fr fr--img" data-c="{w["c"]}"><article><div class="fr-img">{im(w["h"],w["hs"],"بوستر "+w["t"]) if w["h"] else SLOT}{"<i class=fr-v>فيديو</i>" if w["v"] else ""}</div><div class="fr-tx"><h3>{E(w["t"])}</h3><p class="fr-meta">{meta}</p><span class="fr-cue">{"شوف الإعلان" if w["c"]=="ad" and w["v"] else "افتح العمل"}</span></div>{hit(w)}</article></li>'
    C=sorted((w for w in W),key=lambda w:-int(w['y'] or 0));ys=[int(w['y']) for w in C if w['y']]
    def row(w):
        en=f'<span class="cr-k"><bdi lang="en">{E(w["en"])}</bdi></span>' if w['en'] else f'<span class="cr-k">{E(w["k"])}</span>'
        return f'<li class="cr"{" data-p="+chr(34)+w["h"]+chr(34) if w["h"] else ""}><span class="cr-y">{w["y"]}</span><span class="cr-t">{E(w["t"])}</span>{en}<span class="cr-r" dir="ltr">{E(w["r"])}</span>{im(w["h"],(116,168),cls="cr-th") if w["h"] else ""}{hit(w)}</li>'
    P=[w for w in S if w['h']]
    pick=lambda c,i:(lambda L:L[i%len(L)] if L else P[i%len(P)])([w for w in P if w['c']==c])
    band=''.join(f'<span>{t}</span>{im(w["h"],w["hs"])}' for i in range(4) for t,w in(('أفلام',pick('film',i)),('مسلسلات',pick('series',i)),('إعلانات',P[(i+2)%len(P)])))
    # الشريط يلف على نصه، فالنصف الثاني نسخة من الأول
    half=[im(w['h'],w['hs']) for w in P];half=half*math.ceil(10/len(half))
    def pair(b):
        P=b['pairs'];n=len(P)
        def thumb(i,x):
            old=f'm/{x["bh"]}|m/{x["bc"]}' if x.get('bh') else ''
            on=' class="on"' if i==0 else ''
            return f'<button type="button"{on} aria-label="صورة {i+1} من {E(b["t"])}" data-b="{old}" data-a="m/{x["ah"]}|m/{x["ac"]}"><img src="m/{x["ah"]}" alt="" loading="lazy" decoding="async"></button>'
        th='<div class="cmp-n">'+''.join(thumb(i,x) for i,x in enumerate(P))+'</div>' if n>1 else ''
        many=f' <small>{n} {"صور" if n<11 else "صورة"}</small>' if n>2 else ''
        b={**b,**P[0]}
        l=lambda n,k:''.join(f'<img class="{x}" src="m/{b[n+s]}" alt="{E(k+": "+b["t"]) if s=="h" else ""}" loading="lazy" decoding="async">' for s,x in(('h','pr'),('c','re')))
        return f'<figure class="cmp" style="--ar:{b["ar"]}"><div class="cmp-f"><span class="cmp-l">{l("a","بعد")}</span><span class="cmp-l cmp-b">{l("b","قبل")}</span><i class="cmp-t cmp-t--b">قبل</i><i class="cmp-t cmp-t--a">بعد</i><input type="range" min="0" max="100" value="50" step=".1" dir="ltr" aria-label="اسحب بين قبل وبعد: {E(b["t"])}"><i class="cmp-k" aria-hidden="true"></i></div>{th}<figcaption>{E(b["t"])}{many}</figcaption></figure>'
    J={w['id']:{k:w[k] for k in('t','en','y','k','c','r','by','cl','h','img','p','ex','v')} for w in W}
    return dict(track='\n'.join(map(frame,S)),count=f'{count(len(C))} بين {min(ys)} و{max(ys)}' if len(ys)>1 else count(len(C)),credits='\n'.join(map(row,C)),band=band,film=''.join(half*2),
        deck=''.join(f'<li><button type="button" aria-label="كبّر: {E(a)}">{im("m/"+p,(800,1000),a)}<i aria-hidden="true">{i+1}</i></button></li>' for i,(p,a) in enumerate(deck)),
        ba='\n'.join(map(pair,ba)) if ba else '',works=json.dumps(J,ensure_ascii=False).replace('<','\\u003c').replace('\u2028','').replace('\u2029',''))
def main():
    a=argparse.ArgumentParser();a.add_argument('--site',required=True);a.add_argument('--from',dest='src',required=True);a=a.parse_args()
    site=Path(a.site);page=site/'index.html';h=page.read_text('utf8');tmp=Path(tempfile.mkdtemp(prefix='cms-src-'));out=Out(site)
    # كل نسخة لها ألوان طباعتها
    if (site/'inks.json').exists():
        global Y,K,R,VER
        c=json.loads((site/'inks.json').read_text('utf8'));Y,K,R=(tuple(c[k]) for k in('paper','ink','red'));VER+=str((Y,K,R))
    try:
        src=Path(a.src)
        if not src.is_dir():
            m=re.search(r'/folders/([\w-]{15,})',a.src) or re.fullmatch(r'([\w-]{15,})',a.src) or stop('الرابط مو رابط فولدر Drive')
            src=tmp/'drive'
            try:drive(m[1],src)
            except Exception as e:stop(str(e))
        W=works(src,out,tmp)
        if not any(w['h'] and w['strip'] and w['c'] for w in W):stop('ما لقيت أعمال فيها صور')
        deck=[]
        if d:=sub(src,'صور محمد'):
            F=imgs(d)
            if len(F)>8:note('صور محمد: أخذت أول 8')
            for i,f in enumerate(F[:8]):
                try:deck.append((out.print(f,'tkyyty'[i%6],800,6,(800,1000)),safe(re.sub(r'^\d+\s*[-–_.]?\s*','',f.stem),f.name) or 'محمد السقاف'))
                except Exception:note(f'صور محمد: {f.name} ما انفتحت')
        ba=[]
        if d:=sub(src,'قبل وبعد'):
            for g in order(d):
                if not g.is_dir():continue
                # قبل 1، بعد 1، قبل 2... أو فولدرين داخله: قبل و بعد. أي صورة زيادة تنعرض لحالها
                F={'قبل':[],'بعد':[],'':[]}
                for f in imgs(g):F[next((k for k in('قبل','بعد') if norm(f.stem).startswith(k)),'')].append(f)
                for k in('قبل','بعد'):
                    if s:=sub(g,k):F[k]+=imgs(s)
                b,c=F['قبل'],F['بعد'];n=min(len(b),len(c))
                if not n:note(f'قبل وبعد / {g.name}: لازم صورة قبل وصورة بعد على الأقل');continue
                L=list(zip(b,c))+[(None,f) for f in b[n:]+c[n:]+F['']]
                if len(b)!=len(c):note(f'قبل وبعد / {g.name}: {len(b)} قبل و{len(c)} بعد، الزايد ينعرض لحاله')
                if len(L)>12:note(f'قبل وبعد / {g.name}: أخذت أول 12');L=L[:12]
                try:
                    w,x=load(c[0]).size;ps=[]
                    for q,z in L:
                        o=dict(ah=out.print(z,'t',900,6),ac=out.color(z,(1400,1400)))
                        if q:o.update(bh=out.print(q,'y',900,6),bc=out.color(q,(1400,1400)))
                        ps.append(o)
                    ba.append(dict(t=safe(g.name,g.name) or 'من شغل محمد',ar=round(min(1.78,max(.75,w/x)),3),pairs=ps))
                except Exception:note(f'قبل وبعد / {g.name}: صورة ما انفتحت')
        B=build(W,deck,ba)
        if not deck:B.pop('deck');note('صور محمد: الفولدر فاضي، خليت الصور القديمة');out.used|=set(re.findall(r'm/([\w.-]+)',re.search('<!--cms:deck-->(.*?)<!--/cms-->',h,re.S)[1]))
        if '<!--cms:band-->' not in h:B.pop('band')
        n=h
        for k,v in B.items():
            o,c=('/*cms:works*/','/*end*/') if k=='works' else (f'<!--cms:{k}-->','<!--/cms-->')
            i=n.index(o)+len(o);n=n[:i]+v+n[n.index(c,i):]
        gone=out.commit()
        if n!=h:page.write_text(n,'utf8',newline='\n')
        print(f'تم: {len(W)} عمل، {sum(bool(w["v"]) for w in W)} فيديو، {len(ba)} قبل وبعد، {len(deck)} صور لمحمد. ملفات جديدة {out.made}، انحذف {gone}.','الصفحة تغيّرت.' if n!=h else 'ما فيه تغيير.')
        s=os.environ.get('GITHUB_STEP_SUMMARY')
        if s:open(s,'a',encoding='utf8').write('\n'.join([f'### تم التحديث: {len(W)} عمل']+['- '+x for x in NOTES])+'\n')
    finally:shutil.rmtree(tmp,ignore_errors=True);shutil.rmtree(out.new,ignore_errors=True)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8');main()
