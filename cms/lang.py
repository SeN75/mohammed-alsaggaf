"""النسخة الإنجليزية: تترجم صفحة عربية جاهزة نصًا نصًا، وأي نص بلا ترجمة ينكتب في التنبيهات"""
import copy,json,re
AR=re.compile('[\u0600-\u06ff]')
K={'فيلم':'Film','فيلم قصير':'Short film','فيلم روائي':'Feature film','مسلسل':'Series','إعلان':'Commercial','برنامج':'TV show','جلسات':'Music sessions','مشروع':'Project','تلفزيون':'TV','مسلسل قصير':'Miniseries'}
RAW=[('التوريد <bdi lang="en">Sourcing</bdi>','Sourcing'),('</bdi> (مخزن 7)</strong>','</bdi></strong>')]
SAY='He is exceptionally good at stretching the budget and the schedule, finding solutions out of nothing, and still landing the beautiful, considered touch the space needs.'
TX={
'محمد السقاف Mohammed Alsaggaf | Set Decorator':'Mohammed Alsaggaf | Set Decorator, Riyadh and Jeddah','محمد حسن السقاف (Mohammed Alsaggaf)، Set Decorator سعودي للسينما والتلفزيون والإعلانات بين الرياض وجدة. من أعماله: أولاد رزق، ناقة، أحلام العصر، شمس المعارف.':'Mohammed Alsaggaf, Saudi Set Decorator for film, TV and commercials in Riyadh and Jeddah. Work includes Welad Rizk III, Naga, Fever Dream and The Book of Sun.','المكان عليّا،':"I've got the set,",'والكاميرا عليكم':"you've got the camera",'الآن':'Now','2022 إلى 2026':'2022 to 2026',
'محمد حسن السقاف، Set Decorator':'Mohammed Alsaggaf, Set Decorator','محمد السقاف، Set Decorator':'Mohammed Alsaggaf, Set Decorator',
'محمد حسن السقاف، Set Decorator للسينما والتلفزيون والإعلانات بين الرياض وجدة.':'Mohammed Alsaggaf, Set Decorator for film, TV and commercials in Riyadh and Jeddah.',
'ديكور للسينما والتلفزيون والإعلانات، الرياض وجدة.':'Set decoration for film, TV and commercials, Riyadh and Jeddah.',
'اضغط الكلاكيت وادخل الموقع':'Hit the clapperboard to enter','اضغط الكلاكيت':'Hit the clapperboard','الاسم':'Name','محمد السقاف':'Mohammed Alsaggaf','محمد حسن السقاف':'Mohammed Hassan Alsaggaf','الدور':'Role','المدينة':'City','الرياض وجدة':'Riyadh and Jeddah','الرياض / جدة':'Riyadh / Jeddah',
'أقسام الموقع':'Site sections','أقسام الصفحة':'Page sections','تنقل ثابت':'Fixed navigation','الأعمال':'Work','شاهد':'Watch','قبل وبعد':'Before & after','مخزن 7':'Makzan7','عن محمد':'About','تواصل':'Contact','الصوت':'Sound','صوت الموقع':'Site sound','الاعتمادات':'Credits',
'محمد':'Mohammed','السقاف':'Alsaggaf','ولّع النور':'Light on','للسينما والتلفزيون والإعلانات، خبرة 16 سنة':"for film, TV and commercials, 16 years' experience",'شوف الأعمال':'See the work',
'محمد من الخلف في موقع التصوير':'Mohammed from behind on set','وش يمسك في الموقع':'What he runs on set','إدارة الميزانية':'Budget management','إدارة المشاريع':'Project management','الإشراف على الفرق':'Leading crews','يتكلم العربية بطلاقة، والإنجليزية جيدة جدًا.':'Fluent Arabic, very good English.',
'افتح الستارة أو سكّرها':'Open or close the blinds','محمد جالس على كرسي خشب':'Mohammed sitting on a wooden chair','عندك مشهد':'Got a scene','يحتاج ديكور؟':'that needs a set?','راسل محمد على':'Message Mohammed on',
'البوسترات حقوقها لشركات الإنتاج، وصور الديكورات من مخزن 7. معروضة للتعريف بالأعمال.':'Posters belong to their production companies. Set photos are from Makzan7. Shown to present the work.',
'شاهد البرومو':'Watch the promo','صور من موقع التصوير':'Photos from set','السابق':'Previous','التالي':'Next','السابقة':'Previous','التالية':'Next','إغلاق':'Close','صور وفيديو':'Photos and video',
'تخطَّ إلى قائمة الأعمال':'Skip to the credits','محمد حسن السقاف بنظارة شمسية، ومن عدستها يبان ديكور محل فيديو':'Mohammed Alsaggaf in sunglasses, a video shop set showing through the lens','انزل، وادخل من العدسة':'Scroll, and go in through the lens','ديكور محل فيديو قديم مبني على ستيج مظلم ومضاء بالأحمر':'An old video shop set built on a dark stage, lit in red',
'مشهد':'Scene','القسم':'Department','ديكور':'Set','ديكور للسينما':'Sets for film,','والتلفزيون والإعلانات':'TV and commercials','المشهد تصوّر ثلاثي الأبعاد':'This scene is a 3D visualisation','تواصل مع محمد على Instagram':'Contact Mohammed on Instagram','الرؤية':'Vision','أبرز الأعمال':'Selected work','شريط الأعمال، مرّر أفقيًا':'Film strip of work, scroll sideways',
'قبل: واجهة فاضية بلا دهان ولا أثاث':'Before: an empty shopfront, no paint or furniture','بعد: بقالة شعبية مكتملة وأمامها سيارة، تحت إضاءة حمراء':'After: a finished corner shop with a car outside, under red light','قبل':'Before','بعد':'After','وقت التركيب':'During the build','من موقع فاضي إلى ديكور':'From empty space to set','موقع فاضي':'Empty space','بناء ودهان':'Build and paint','توريد وفرش':'Source and dress','السيارة في مكانها':'Car in place','إضاءة':'Light','تصوّر ثلاثي الأبعاد':'3D visualisation','بُني لهذه الصفحة، وليس من مواقع محمد.':"made for this page, not one of Mohammed's locations.",
'قائمة الاعتمادات':'Full credits','كات':'Cut','كات!':'Cut!','ورقة الطاقم':'Crew sheet','محمد حسن السقاف، صورة جانبية بنظارة شمسية مطبوعة بالأحمر والأسود':'Mohammed Alsaggaf in profile with sunglasses, printed in red and black','2022 حتى الآن':'2022 to now','2014 إلى 2021':'2014 to 2021','عمل حر':'Freelance','اللغات':'Languages','العربية بطلاقة، الإنجليزية جيدة جدًا':'Arabic fluent, English very good','له اعتماد باسم':'Credited as','المهارات':'Skills',
'مشهد أخير':'Last scene','سيفيك 1999':'1999 Civic','آخر كت: تواصل مع محمد السقاف':'Last cut: contact Mohammed Alsaggaf','محمد السقاف بنظارته، بنقاط حمراء على أسود':'Mohammed Alsaggaf in his glasses, red dots on black','آخر كت':'Last cut','تواصل مع محمد':'Contact Mohammed',
'من داخل الديكورات':'Inside the sets','من داخل الديكور':'Inside the set','والحين من مواقع حقيقية':'Now from real sets','اختر المكان':'Choose a place','المكان بعد الديكور':'The place after set dressing','المكان قبل الديكور':'The place before set dressing','اسحب بين قبل وبعد':'Drag between before and after','شغّل':'Play','أوقف وولّع النور':'Stop, lights up',
'من مشاريع مخزن 7':'From Makzan7 projects','فلتر المشاريع':'Filter projects','الكل':'All','أفلام':'Films','إعلانات':'Commercials','برامج وجلسات':'Shows and sessions','البرومو':'Promo','برومو':'promo','صورة':'1 photo','صورتين':'2 photos','فيديو':'Video'}
RE=[(r'الاستوديو اللي كان محمد في فريق ديكوره لين 2026\. .*','The studio where Mohammed was in the set team until 2026.'),(r'مشهد (\d+)',r'Scene \1'),(r'(\d+) (?:صور|صورة)',r'\1 photos'),(r'(\d+)، شوف صور العمل',r'\1, see the photos'),(r'، شوف صور العمل','See the photos'),
(r'(\d+) (?:أعمال|عملًا) بين (\d+) و(\d+)',r'\1 works, \2 to \3'),(r'الاستوديو اللي يشتغل محمد في فريق ديكوره\. (\d+) (?:مشروع|مشاريع) فيها تنسيق ديكور\.',r'The studio where Mohammed works in the set team. \1 projects with set decoration.'),(r'الاستوديو اللي يشتغل محمد في فريق ديكوره\. .*','The studio where Mohammed works in the set team.'),
(r'البوسترات ملك لشركات الإنتاج، وصور الديكورات من مخزن 7، ومعروضة للتعريف بالأعمال\. صورة الافتتاحية ومشهد (\d+) تصوّر ثلاثي الأبعاد وليست من مواقع محمد\.',r"Posters belong to their production companies and set photos are from Makzan7, shown to present the work. The opening image and scene \1 are 3D visualisations, not Mohammed's locations.")]
PRE=[(r'شوف (.+)',r'See {}'),(r'افتح (.+)','Open {}'),(r'ديكور من (.+)','Set from {}'),(r'صور (.+)','Photos of {}'),(r'برومو (.+)','Promo for {}'),(r'شغّل (.+)','Play {}'),(r'بوستر (.+)','Poster for {}')]
JS={k:v for k,v in {'طفّ النور':'Lights off','ولّع النور':'Light on','بوستر ':'Poster for ','السنة':'Year','النوع':'Type','دور محمد':'Role','الإخراج':'Director','قبل':'Before','بعد':'After','وقت التركيب':'During the build','افتحه في YouTube':'Open on YouTube','يشتغل هنا داخل الصفحة بعد النشر.':'Plays right here once the site is online.','فيديو ':'Video: ','شغّل ':'Play ','صورة من ':'Photo from ','، صورة ':', photo ',' من ':' of ','، فيديو ':', video ','، البرومو':', promo','كبّر صورة ':'Enlarge photo ','مشهد':'Scene','القسم':'Department','ديكور':'Set','المدينة':'City','الرياض / جدة':'Riyadh / Jeddah','أكشن!':'Action!','اضغط وابدأ التصوير':'Press to roll camera','ثلاثة':'Three','اثنين':'Two','واحد':'One'}.items()}
def data(D):
    D=copy.deepcopy(D);g=lambda x:x.get('en') or x['t']
    for w in D['W']:
        w['t'],w['en']=g(w),'';w['k']=w.get('k_en') or K.get(w['k'],w['k']);w['by']=w.get('by_en') or w['by']
    for p in D['P']:p['t']=g(p);p['k']=K.get(p['k'],p['k'])
    D['B']=[(e or t,a,b,l,e) for t,a,b,l,e in D['B']]
    n=len(D['V'])-sum(len(w['v']) for w in D['W']+D['P'])
    D['V']=[{**x,'t':x.get('en') or x['t']} for x in D['V'][:n]]+[dict(t=w['t'],s=', '.join(x for x in(w['k'],w['y']) if x),v=v) for w in D['W']+D['P'] for v in w['v']]
    D['T']['SAY']=D['T'].get('SAY_EN') or 'Set Decorator between Riyadh and Jeddah.';return D
def one(s,own):
    if not AR.search(s) or s in own:return s
    if s in TX:return TX[s]
    for p,r in RE:
        if re.fullmatch(p,s):return re.sub(p,r,s)
    if '، ' in s:
        q=[one(x,own) for x in s.split('، ')]
        if not any(AR.search(x) for x in q):return ', '.join(q)
    for p,r in PRE:
        if m:=re.fullmatch(p,s):return r.format(one(m[1],own))
    return s
def english(h,own,note):
    for a,b in RAW:h=h.replace(a,b)
    ws=' '.join('<span class="w w--madd">streeetching</span>' if w=='stretching' else f'<span class="w">{w}</span>' for w in SAY.split())
    h=re.sub(r'(<p class="say">)<span class="sr">.*?</p>',lambda m:f'{m[1]}<span class="sr">{SAY}</span><span aria-hidden="true">{ws}</span></p>',h,flags=re.S)
    left=set();out=[];skip=False
    def t(s):
        c=s.strip();r=one(c,own)
        if AR.search(r) and c not in own:left.add(c)
        return s.replace(c,r) if c else s
    for x in re.split(r'(<[^>]+>)',h):
        if x.startswith('<'):
            if re.match('<(script|style)',x):skip=True
            elif re.match('</(script|style)',x):skip=False
            x=re.sub(r'((?:aria-label|alt|title|content)=")([^"]*)"',lambda m:m[1]+t(m[2])+'"',x)
        elif not skip:x=t(x)
        out.append(x)
    h=''.join(out).replace('<html lang="ar" dir="rtl">','<html lang="en" dir="ltr">').replace('content="ar_SA"','content="en_US"').replace('class="bye-n" lang="ar"','class="bye-n"')
    for x in sorted(left):
        if x!='عربي':note('English: بلا ترجمة «'+x[:50]+'»')
    return h
