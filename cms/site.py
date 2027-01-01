#!/usr/bin/env python3
"""فولدر واحد يغذي نسختي 11 و12.
   python cms/site.py --from "محتوى" --site v11 v12
   python cms/site.py --from https://drive.google.com/drive/folders/XXXX --site v11
القالب: cms/<اسم النسخة>.html"""
import argparse,json,os,re,shutil,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import sync as S
from sync import E,IMG,VID,Out,YT,drive,imgs,info,load,no,norm,note,order,safe,stop,sub,yes,ytshot
from PIL import Image
import lang
S.KEYS.update({'عن محمد':'say','الترتيب':'ord','الاخراج بالانجليزي':'by_en','المخرج بالانجليزي':'by_en','النوع بالانجليزي':'k_en'})
CAT={'افلام':'فيلم','مسلسلات':'مسلسل','اعلانات':'إعلان','اعمال ثانيه':''}
BIG,SM=(1600,1600),(640,900)
def title(n,num=r'\s*[-–—_.]\s*'):
    n=n.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'));m=re.match(r'\s*((?:19|20)\d\d)\s*[-–—_]\s*(.+)$',n)
    return (safe(m[2],n),m[1]) if m else (safe(re.sub(r'^\s*\d{1,2}'+num,'',n),n),'')
def conf(src):
    "ملف «نصوص الموقع»: من Drive لو موجود، وإلا النسخة اللي بجنب هذا الملف"
    fs=[f for f in order(src) if f.is_file() and f.suffix.lower()=='.txt' and norm(re.sub(r'\.txt$','',f.stem)).startswith('نصوص الموقع')] or [Path(__file__).parent/'نصوص الموقع.txt']
    C=dict(hide=set(),promo={},tel='',mail='')
    for l in fs[0].read_bytes().decode('utf-8-sig','replace').splitlines() if fs[0].exists() else []:
        m=re.match(r'\s*([^#:：][^:：]*?)\s*[:：]\s*(.+?)\s*$',l)
        if not m:continue
        k,v=norm(m[1]),m[2]
        if k=='اخفاء':C['hide'].add(norm(v))
        elif k.startswith('برومو '):C['promo'][k[6:]]=v
        elif k=='الجوال':
            d=re.sub(r'[^\d+]','',v.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')));d='+966'+d[1:] if re.fullmatch(r'05\d{8}',d) else d
            if re.fullmatch(r'\+?\d{9,15}',d):C['tel']=d
            else:note('نصوص الموقع: رقم الجوال مو مضبوط')
        elif k=='البريد':
            if re.fullmatch(r'[\w.+-]+@[\w-]+(\.[\w-]+)+',v):C['mail']=v
            else:note('نصوص الموقع: البريد مو مضبوط')
    return C
class Site:
    def __init__(s,src,out,tmp):s.src,s.o,s.tmp=src,out,tmp
    def ph(s,f):
        try:a=s.o.color(f,BIG);w,h=s.o.size(a);return ['m/'+a,w,h,'m/'+s.o.color(f,SM)]
        except Exception as x:note(f'{f.parent.name}/{f.name}: الصورة ما انفتحت');return None
    def many(s,F):
        with ThreadPoolExecutor(min(8,(os.cpu_count() or 2))) as e:return [p for p in e.map(s.ph,F) if p]
    def yt(s,u):
        i=YT.search(u)[1];v=dict(yt=i,ar=.5625 if '/shorts/' in u else 1.7778);f=ytshot(i,s.tmp)
        if f:v['th'],v['ts']='m/'+s.o.color(f,(1280,1280)),'m/'+s.o.color(f,(480,480))
        return v
    def mp4(s,f,name):
        n=s.o.video(f,name)
        if not n:return None
        t=s.tmp/(n+'.png');S.subprocess.run(['ffmpeg','-v','error','-y','-ss','1','-i',str(s.o.path(n)),'-frames:v','1',str(t)])
        if not t.exists():S.subprocess.run(['ffmpeg','-v','error','-y','-i',str(s.o.path(n)),'-frames:v','1',str(t)],check=True)
        w,h=Image.open(t).size;return dict(src='m/'+n,ar=round(w/h,4),th='m/'+s.o.color(t,(1280,1280)),ts='m/'+s.o.color(t,(480,480)))
    def vids(s,d,u,name):
        V=[x for f in order(d) if f.suffix.lower() in VID and (x:=s.mp4(f,name))]
        L=[m[0] for m in re.finditer(r'\S*(?:youtube|youtu\.be)\S+',u)]
        if u.strip() and not L:note(f'{name}: رابط الفيديو لازم يكون من يوتيوب')
        for x in L:
            if YT.search(x):V.append(s.yt(x))
            else:note(f'{name}: رابط يوتيوب ناقص')
        return V
    def works(s):
        W=[]
        for top in order(s.src):
            k=CAT.get(norm(top.name)) if top.is_dir() else None
            if k is None:continue
            for d in order(top):
                if not d.is_dir():continue
                o=info(d,d.name);t,y=title(d.name)
                if not t or yes(o.get('hide','')) or yes(o.get('demo','')):continue
                if norm(o.get('t') or t) in s.cf['hide']:continue
                o['v']=o.get('v') or s.cf['promo'].get(norm(o.get('t') or t),'')
                y=o['y'] if re.fullmatch(r'(19|20)\d\d',o.get('y','')) else y;I=imgs(d);po=next((f for f in I if re.match('بوستر|poster',norm(f.stem))),None)
                P=s.ph(po) if po else None;V=s.vids(d,o.get('v',''),d.name);G=s.many([f for f in I if f!=po])
                img=P or (G[0] if G else None);g='60,50,40'
                if img:c=Image.open(s.o.path(img[0][2:])).convert('RGB').resize((1,1),Image.BOX).getpixel((0,0));q=80/max(max(c),1);g=','.join(str(int(x*q)) for x in c)
                W.append(dict(t=o.get('t') or t,en=o.get('en',''),y=y,k=o.get('k') or k,r=o.get('r',''),by=o.get('by',''),by_en=o.get('by_en',''),k_en=o.get('k_en',''),cl=o.get('cl',''),img=img,g=g,ph=G,v=V,strip=bool(img) and not no(o.get('strip',''))))
        return sorted(W,key=lambda w:(not w['img'],-int(w['y'] or 0)))
    def studio(s):
        R=[];d0=sub(s.src,'مخزن 7') or sub(s.src,'مشاريع مخزن 7')
        for d in order(d0) if d0 else []:
            if not d.is_dir():continue
            o=info(d,d.name);t,y=title(d.name);t=o.get('t') or t;y=o.get('y') or y
            if yes(o.get('hide','')) or not t or norm(t) in s.cf['hide']:continue
            o['v']=o.get('v') or s.cf['promo'].get(norm(t),'')
            P=s.many(imgs(d));V=s.vids(d,o.get('v',''),d.name)
            if P:k=o.get('k') or 'مشروع';R.append((int(o['ord']) if o.get('ord','').isdigit() else 0,-int(y or 0),dict(t=t,en=o.get('en',''),y=y,k=k,c='f' if norm(k).startswith('فيلم') else 'a' if norm(k).startswith('اعلان') else 's',ph=P,v=V)))
        return [x[2] for x in sorted(R,key=lambda x:x[0])]
    def ba(s):
        R=[];d0=sub(s.src,'قبل وبعد')
        for d in order(d0) if d0 else []:
            if not d.is_dir():continue
            o=info(d,d.name);t=o.get('t') or title(d.name)[0];e=o.get('en','');A,B={},{}
            if yes(o.get('hide','')) or any(len(h)>3 and h in norm(t) for h in s.cf['hide']):continue
            for f in imgs(d):
                n=norm(f.stem);k=(re.search(r'\d+',n) or ['1'])[0]
                if n.startswith('قبل'):A[k]=f
                elif re.match('بعد|وقت التركيب|اثناء',n):B[k]=(f,'بعد' if n.startswith('بعد') else 'وقت التركيب')
            for k in sorted(set(A)|set(B),key=int):
                if k in A and k in B:
                    a,b=s.ph(A[k]),s.ph(B[k][0])
                    if a and b:R.append((t+(f' {k}' if len(A)>1 else ''),a[0],b[0],B[k][1],e+(f' {k}' if e and len(A)>1 else '')))
                else:note(f'قبل وبعد/{d.name}: الصورة {k} ناقصها '+('«بعد»' if k in A else '«قبل»'))
        return R[:12]
    def reel(s,W):
        R=[];d=sub(s.src,'من داخل الديكور')
        for f in imgs(d)[:8] if d else []:
            t,_=title(f.stem,r'[\s\-–—_.]+');i=next((i for i,w in enumerate(W) if norm(w['t'])==norm(t)),None)
            if i is None:note(f'من داخل الديكور/{f.name}: ما لقيت عمل بهذا الاسم');continue
            n=s.o.color(f,(1600,1000),(1600,1000));R.append((i,'m/'+n))
        return R
    def loose(s):
        R=[];d=sub(s.src,'فيديوهات')
        if not d:return R
        for f in order(d):
            if f.suffix.lower() in VID and (v:=s.mp4(f,f.name)):R.append((title(f.stem)[0],v))
            elif f.suffix.lower()=='.txt':
                for l in f.read_bytes().decode('utf-8-sig','replace').splitlines():
                    if l.strip().startswith('#') or not l.strip():continue
                    m=re.match(r'\s*(.*?)\s*[:：]?\s*(https?://\S+)',l)
                    if m and YT.search(m[2]):R.append((safe(m[1],f.name) or 'فيديو',s.yt(m[2])))
                    else:note(f'فيديوهات: سطر ما فهمته «{l.strip()[:40]}»')
        return R
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def count(n,one,two,few,many):return one if n==1 else two if n==2 else f'{n} {few}' if 3<=n<=10 else f'{n} {many}'
np_=lambda n:count(n,'صورة','صورتين','صور','صورة')
def tapes(h):
    "ترقيم المشاهد في النسخة الحمراء حسب الأقسام الموجودة"
    n=[1]
    def f(m):n[0]+=1;return f'مشهد {n[0]:02d}'
    h=re.sub('مشهد ##',f,h);m=re.search(r'data-3d>مشهد (\d+)',h);return h.replace('@@3D',m[1] if m else '')
def page(tpl,D,en=False):
    W,P,B,R,V=D['W'],D['P'],D['B'],D['R'],D['V'];red='data-red' in tpl;tp='<p class="tape">مشهد ##</p>' if red else '';c=dict(D['T']);c['LANG']='<a class="lg" href="index.html" lang="ar" hreflang="ar" aria-label="العربية">عربي</a>' if en else '<a class="lg" href="en.html" lang="en" hreflang="en" aria-label="English version">EN</a>'
    c['PAGE'],c['OG']=('en.html','og-en.jpg') if en else ('','og.jpg')
    c['INL']='en' if en else 'ar';c['LANGI']=c['LANG'].replace('"lg"','"lg lg0"')
    first=lambda i:'' if i==0 else 'loading="lazy"'
    c['REEL']='<section class="%s" id="sets" aria-label="من داخل الديكورات" style="height:%dvh"><div class="%s">'%('sets' if red else 'reel',100*(len(R)+1),'set-st' if red else 'st')+''.join(f'<button type="button" class="{"sf" if red else "fr"}" data-w="{i}" aria-label="افتح {E(W[i]["t"])}"><img src="{m}" alt="ديكور من {E(W[i]["t"])}" decoding="async" {first(n)}><span class="cap"><b>{E(W[i]["t"])}</b><span>{W[i]["y"]}، شوف صور العمل</span></span></button>' for n,(i,m) in enumerate(R))+f'<div class="{"sbig" if red else "big"}" aria-hidden="true">{tp}<p>من داخل الديكور</p></div></div></section>' if R else ''
    c['BA']=f'<section class="{"bna" if red else "ba"}" id="ba" aria-labelledby="hb"><div class="bh"><div>{tp}<h2 id="hb">{"والحين من مواقع حقيقية" if red else "قبل وبعد"}</h2></div><div class="tabs" role="group" aria-label="اختر المكان">'+''.join(f'<button type="button" aria-pressed="{str(n==0).lower()}" data-0="{a}" data-1="{b}" data-b="{l}">{E(t)}</button>' for n,(t,a,b,l,_) in enumerate(B))+f'</div></div><div class="cmp"><img class="i1" src="{B[0][2]}" alt="المكان بعد الديكور" loading="lazy"><img class="i0" src="{B[0][1]}" alt="المكان قبل الديكور" loading="lazy"><i class="dv" aria-hidden="true"></i><span class="t0">قبل</span><span class="t1">{B[0][3]}</span><input type="range" min="0" max="100" value="50" aria-label="اسحب بين قبل وبعد"></div></section>' if B else ''
    c['WATCH']=f'<section class="watch" id="watch" aria-labelledby="hw2"><div class="wt">{tp}<h2 id="hw2">شاهد</h2></div><div class="scr"><button type="button" class="pl" aria-label="شغّل {E(V[0]["t"])}"><img src="{V[0]["v"].get("th","")}" alt=""><span>شغّل</span></button></div><div class="now"><p><b>{E(V[0]["t"])}</b><span>{E(V[0]["s"])}</span></p><button type="button" class="off" hidden>أوقف وولّع النور</button></div><ol class="vl">'+''.join(f'<li><button type="button" data-v="{n}" {"aria-current=true" if n==0 else ""}><img src="{x["v"].get("ts","")}" alt="" loading="lazy"><span>{E(x["t"])}</span></button></li>' for n,x in enumerate(V))+'</ol></section>' if V else ''
    k={x['c'] for x in P}
    c['STUDIO']=f'<section class="{"stud" if red else "wall"}" id="studio" aria-labelledby="hs"><div class="wh">{tp}<h2 id="hs">من مشاريع مخزن 7</h2><p>{"الاستوديو اللي كان محمد في فريق ديكوره لين 2026." if "data-main" in tpl else "الاستوديو اللي يشتغل محمد في فريق ديكوره."} {count(len(P),"مشروع واحد فيه","مشروعين فيها","مشاريع فيها","مشروع فيها")} تنسيق ديكور.</p><div class="tabs" role="group" aria-label="فلتر المشاريع"><button type="button" aria-pressed="true" data-f="">الكل</button>'+''.join(f'<button type="button" aria-pressed="false" data-f="{a}">{b}</button>' for a,b in(('f','أفلام'),('a','إعلانات'),('s','برامج وجلسات')) if a in k)+'</div></div><ul class="cols">'+''.join(f'<li data-c="{x["c"]}"><button type="button" data-p="{n}"><span class="im"><img src="{x["ph"][0][3]}" width="{x["ph"][0][1]}" height="{x["ph"][0][2]}" loading="lazy" alt=""></span><span class="nm">{E(x["t"])}</span><span class="mt">{E(x["k"])} {x["y"]}</span></button></li>' for n,x in enumerate(P))+'</ul></section>' if P else ''
    c['N']=str(len(W));ys=[int(w['y']) for w in W if w['y']];c['COUNT']=count(len(W),'عمل واحد','عملين','أعمال','عملًا')+f' بين {min(ys)} و{max(ys)}' if ys else ''
    c['PICS']=''.join(f'<img src="{w["img"][0]}" width="{w["img"][1]}" height="{w["img"][2]}" style="--w:{w["img"][1]}px" alt="" {"" if i<3 else "loading=lazy"} decoding="async">' if w['img'] else f'<p class="plate">{E(w["t"])}</p>' for i,w in enumerate(W))
    def bits(w):return [x for x in(np_(len(w['ph'])) if w['ph'] else '','برومو' if w['v'] else '') if x]
    c['ROWS']=''.join(f'<li><button type="button" data-i="{i}"><span class="t">{E(w["t"])}</span><span class="f"><b>{w["y"]}'+(f'<em>{"، ".join(bits(w))}</em>' if bits(w) else '')+f'</b><bdi lang="en">{E(w["r"])}</bdi></span></button></li>' for i,w in enumerate(W))
    def btn(i,w,k):return (f'<button type="button" class="{k}" data-w="{i}" aria-label="صور {E(w["t"])}">{"شوف " if k=="see" else ""}{np_(len(w["ph"]))}</button>' if w['ph'] else '')+(f'<button type="button" class="{k} vb" data-wv="{i}" aria-label="برومو {E(w["t"])}">البرومو</button>' if w['v'] else '')
    c['STRIP']=''.join(f'<li class="fr fr--img"><article><div class="fr-img"><img src="{w["img"][3]}" width="{w["img"][1]}" height="{w["img"][2]}" alt="بوستر {E(w["t"])}" loading="lazy" decoding="async"></div><div class="fr-tx"><h3>{" <br>".join(E(x) for x in w["t"].split(" ",1))}</h3><p class="fr-meta"><span>{w["y"]}</span><span dir="ltr">{E(w["r"])}</span></p><div class="acts">{btn(i,w,"see")}</div></div></article></li>' for i,w in enumerate(W) if w['strip'])
    c['CREDITS']=''.join(f'<li class="cr"'+(f' data-p="{w["img"][3]}"' if w['img'] else '')+f'><span class="cr-y">{w["y"]}</span><span class="cr-t">{E(w["t"])}{btn(i,w,"crb")}</span><span class="cr-k">'+(f'<bdi lang="en">{E(w["en"])}</bdi>' if w['en'] else E(w['k']))+f'</span><span class="cr-r" dir="ltr">{E(w["r"])}</span>'+(f'<img class="cr-th" src="{w["img"][3]}" width="116" height="168" alt="" loading="lazy" decoding="async">' if w['img'] else '')+'</li>' for i,w in sorted(enumerate(W),key=lambda x:-int(x[1]['y'] or 0)))
    c['DATA']='window.WORKS='+J([{k:w[k] for k in('t','en','y','k','r','by','cl','g','ph','v')}|{'img':w['img'][0] if w['img'] else '','w':w['img'][1] if w['img'] else 0} for w in W])+';window.PROJ='+J(P)+';window.VIDS='+J(V)+(';window.TR='+J(lang.JS) if en else '')
    for i,b in(('BA','ba'),('WATCH','watch'),('STUDIO','studio')):
        if not c[i]:tpl=re.sub(rf'<a href="#{b}">[^<]*</a>','',tpl)
    h=re.sub(r'@@([A-Z]+)\b',lambda m:c.get(m[1],m[0]),tpl);h=h.replace('[عدد]',str(len(W)));return tapes(h) if red else h
def main():
    a=argparse.ArgumentParser();a.add_argument('--site',nargs='+',required=True);a.add_argument('--tpl',help='اسم القالب لو مختلف عن اسم المجلد');a.add_argument('--from',dest='src',required=True);a=a.parse_args()
    tmp=Path(tempfile.mkdtemp(prefix='cms-src-'));sites=[Path(x) for x in a.site];out=Out(sites[0])
    try:
        src=Path(a.src)
        if not src.is_dir():
            m=re.search(r'/folders/([\w-]{15,})',a.src) or re.fullmatch(r'([\w-]{15,})',a.src) or stop('الرابط مو رابط فولدر Drive');src=tmp/'drive'
            try:drive(m[1],src)
            except Exception as e:stop(str(e))
        s=Site(src,out,tmp);s.cf=C=conf(src);W=s.works()
        if not any(w['img'] for w in W):stop('ما لقيت أعمال فيها صور')
        P=s.studio();V=[dict(t=t.split('|')[0].strip(),en=t.split('|')[-1].strip() if '|' in t else '',s='',v=v) for t,v in s.loose()]+[dict(t=w['t'],s='، '.join(x for x in(w['k'],w['y']) if x),v=v) for w in W+P for v in w['v']]
        T={'CONTACT':''.join(f'<a class="at" href="{h}{E(v)}" dir="ltr">{E(v)}</a>' for h,v in(('tel:',C['tel']),('mailto:',C['mail'])) if v)}
        for f in order(src):
            if f.is_file() and f.suffix.lower()=='.txt' and norm(f.stem).startswith('نصوص'):
                for l in f.read_bytes().decode('utf-8-sig','replace').splitlines():
                    m=re.match(r'\s*([^:：]+?)\s*[:：]\s*(.+)$',l)
                    if m and norm(m[1]) in('عن محمد','عن محمد بالانجليزي'):T['SAY' if norm(m[1])=='عن محمد' else 'SAY_EN']=E(safe(m[2][:400],'نصوص') if len(m[2])<=160 else re.sub(r'\s+',' ',S.PRIV.sub('',m[2][:400])))
        T.setdefault('SAY','Set Decorator بين الرياض وجدة.');d=sub(src,'صور محمد');F={norm(f.stem):f for f in imgs(d)} if d else {}
        for k,n in(('FACE','الواجهة'),('CHAIR','الختام'),('BACK','عن محمد')):
            f=F.get(norm(n));p=s.ph(f) if f else None;T[k]=p[0] if p else {'FACE':'a/face.webp','CHAIR':'a/chair.webp','BACK':'a/set.webp'}[k]
        D=dict(W=W,P=P,B=s.ba(),R=s.reel(W),V=V,T=T);DE=lang.data(D);own={E(x) for w in DE['W']+DE['P']+DE['V'] for x in(w['t'],w.get('by',''))}|{E(b[0]) for b in DE['B']}|{DE['T']['SAY'],'عربي','العربية'};H=[]
        for x in sites:tp=(Path(__file__).parent/((a.tpl or x.name)+'.html')).read_text('utf8');H+=[page(tp,D),lang.english(page(tp,DE,True),own,note)]
        for h in H:
            if m:=re.search(r'@@[A-Z]+|##',h):stop('قالب ناقص '+m[0])
        gone=out.commit()
        for x in sites[1:]:
            (x/'m').mkdir(exist_ok=True)
            for n in out.used:
                if not (x/'m'/n).exists():shutil.copy(sites[0]/'m'/n,x/'m'/n)
            for f in (x/'m').iterdir():
                if f.name not in out.used:f.unlink()
        for i,h in enumerate(H):(sites[i//2]/('en.html' if i%2 else 'index.html')).write_text(h,'utf8',newline='\n')
        r=f'تم: {len(W)} عمل، {len(P)} مشروع، {len(V)} فيديو، {len(D["B"])} قبل وبعد. جديد {out.made}، انحذف {gone}.';print(r)
        if g:=os.environ.get('GITHUB_STEP_SUMMARY'):open(g,'a',encoding='utf8').write(r+'\n\n'+'\n'.join('- '+n for n in S.NOTES)+'\n')
    finally:shutil.rmtree(tmp,ignore_errors=True)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');main()
