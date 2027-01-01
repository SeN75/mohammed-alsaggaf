/* النسخة 4. الحركة نفسها، بثلاث قراءات: شاشة عريضة، جوال، وتقليل الحركة (صفحة ثابتة كاملة). */
(function(){
  'use strict';
  var root=document.documentElement;
  var $=function(s,c){return (c||document).querySelector(s)}, $$=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
  if(!window.gsap||!window.ScrollTrigger) return;
  gsap.registerPlugin(ScrollTrigger);
  ScrollTrigger.config({ignoreMobileResize:true});
  var WIDE='(min-width: 821px)', CALM='(prefers-reduced-motion: reduce)', HOVER='(hover: hover) and (pointer: fine)';
  var calm=matchMedia(CALM).matches, small=!matchMedia(WIDE).matches;

  /* الشريط الثابت: يظهر بعد الافتتاحية، ويعلّم القسم الحالي */
  (function(){var b=document.querySelector('.topbar'),m=document.querySelector('main'),l=[].slice.call(b.querySelectorAll('nav a')),t=false;b.hidden=false;
    var f=function(){t=false;b.classList.toggle('is-on',m.getBoundingClientRect().top<innerHeight*.3);
      l.forEach(function(a){var r=document.querySelector(a.hash).getBoundingClientRect(),on=r.top<innerHeight*.5&&r.bottom>innerHeight*.5;if(on)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')})};
    addEventListener('scroll',function(){if(!t){t=true;requestAnimationFrame(f)}},{passive:true});addEventListener('resize',f);f()})();
  if('scrollRestoration' in history&&!location.hash) history.scrollRestoration='manual';

  var cover=null;
  /* الأصوات: تسجيلات حقيقية (المصادر في s/CREDITS.csv). المتصفح يسمح بها بعد أول ضغطة */
  var sfx=(function(){
    var vol={clap:.9,frame:.28,'switch':.55,tube:.4,reel:.07,stick:.6},pool={},turn={},on=true,live=false,reel,fade;
    try{on=localStorage.getItem('snd')!=='off'}catch(e){}
    Object.keys(vol).forEach(function(k){pool[k]=[0,1].slice(0,k==='reel'?1:2).map(function(){var a=new Audio('s/'+k+'.mp3');a.preload='auto';a.volume=vol[k];return a});turn[k]=0});
    reel=pool.reel[0];reel.loop=true;
    var go=function(a){var p=a.play();if(p)p.catch(function(){})};
    var hush=function(){gsap.to(reel,{volume:0,duration:.3,overwrite:true,onComplete:function(){reel.pause()}})};
    var btn=$('.snd');btn.hidden=false;btn.setAttribute('aria-pressed',on);
    btn.addEventListener('click',function(){on=!on;btn.setAttribute('aria-pressed',on);try{localStorage.setItem('snd',on?'on':'off')}catch(e){}if(on){api.play('switch');api.music(true)}else{reel.pause();api.music(false)}});
    ['pointerdown','keydown','click'].forEach(function(n){document.addEventListener(n,function(){var first=!live;live=true;if(first&&!cover)api.music(true)},true)});
    document.addEventListener('visibilitychange',function(){if(document.hidden){reel.pause();song.forEach(function(a){a.pause()})}else if(playing)go(song[cur])});
    /* موسيقى الخلفية: نسختين من المقطع، الثانية تبدأ وآخر نوتة من الأولى ترن، فما ينسمع قطع */
    var song=[0,1].map(function(){var a=new Audio('s/music.mp3');a.preload='auto';a.volume=0;return a}),cur=0,playing=false,MUS=.11,LV=1,MIX=2;
    song.forEach(function(a,i){a.addEventListener('timeupdate',function(){
      if(!playing||i!==cur||!a.duration||a.currentTime<a.duration-MIX) return;
      cur=1-i;var b=song[cur];b.currentTime=0;gsap.killTweensOf(b);b.volume=MUS*LV;go(b)})});
    var api={music:function(v,quick){
        if(v){LV=quick>0&&quick!==true?quick:1;if(!on||!live)return;if(!playing){playing=true;go(song[cur])}gsap.to(song[cur],{volume:MUS*LV,duration:2.2,overwrite:true})}
        else{if(!playing)return;playing=false;song.forEach(function(a){gsap.to(a,{volume:0,duration:quick?.12:.5,overwrite:true,onComplete:function(){if(!playing)a.pause()}})})}},
      play:function(k){if(!pool[k])return;if(!on||!live)return;var a=pool[k][turn[k]++%pool[k].length];a.currentTime=0;go(a)},
      /* البروجكتور يدور ما دام الفيلم يتحرك */
      roll:function(){if(!on||!live)return;if(reel.paused){reel.volume=0;go(reel)}gsap.to(reel,{volume:vol.reel,duration:.2,overwrite:true});clearTimeout(fade);fade=setTimeout(hush,220)}};
    return api;
  })();window.SFX=sfx;

  /* كل ضغطة: كلاكيت صغير يطق عند المؤشر. باللمس على الروابط والأزرار فقط */
  document.addEventListener('pointerdown',function(e){
    if(e.button||(e.target.closest&&e.target.closest('.cover,.snd'))) return;
    var link=e.target.closest&&e.target.closest('a,button');
    if(e.pointerType==='touch'&&!link) return;
    sfx.play(link&&link.classList.contains('btn')?'clap':'switch');
    if(calm) return;
    var d=document.createElement('div');d.className='snap';d.setAttribute('aria-hidden','true');d.innerHTML='<i></i><i></i><b></b>';
    d.style.left=e.clientX+'px';d.style.top=e.clientY+'px';document.body.appendChild(d);
    gsap.timeline({onComplete:function(){d.remove()}}).fromTo(d.firstChild,{rotation:32,transformOrigin:'100% 100%'},{rotation:0,duration:.09,ease:'power4.in'})
      .fromTo(d,{y:3},{y:0,duration:.16,ease:'elastic.out(1.4,.3)'}).to(d,{opacity:0,duration:.16},'+=.12');
  });

  /* الكلاكيت يغطي الشاشة مفتوحًا وينتظر الضغطة. لو ما ضغط الزائر يطق وحده */
  if(!calm&&scrollY<40&&!location.hash){
    cover=document.createElement('div');cover.className='cover';
    cover.innerHTML='<div class="cover-up"></div><div class="cover-board"><div><i>'+tr('مشهد')+'</i><b>01</b></div><div><i>'+tr('القسم')+'</i><b>'+tr('ديكور')+'</b></div><div><i>'+tr('المدينة')+'</i><b>'+tr('الرياض / جدة')+'</b></div></div><p class="act" aria-hidden="true">'+tr('أكشن!')+'</p><div class="sticks"><b></b><b></b></div><button class="cover-go" type="button"><span>'+tr('اضغط وابدأ التصوير')+'</span></button><a class="lg lg0" href="'+(LTR?'index.html" lang="ar">عربي':'en.html" lang="en">EN')+'</a>';
    document.body.appendChild(cover);
  }
  var wait=function(p,ms){return Promise.race([p,new Promise(function(r){setTimeout(r,ms)})]).catch(function(){})};
  var heroImg=$('.eye img');
  Promise.all([wait(document.fonts.ready,1500),wait(cover&&heroImg.decode?heroImg.decode():Promise.resolve(),1800)]).then(start);

  function start(){
    if(cover) opening();
    var mm=gsap.matchMedia();
    mm.add({wide:WIDE,small:'(max-width: 820px)',calm:CALM,hover:HOVER},function(ctx){
      var c=ctx.conditions, undo=[];
      if(c.wide&&c.hover) undo.push(credits(c.calm));
      if(c.calm){undo.push(still());return function(){undo.forEach(function(f){f&&f()})}}
      root.classList.add('moving');root.classList.toggle('wide',c.wide);
      undo.push(lens());
      undo.push(vision(c.small));
      undo.push(c.wide?film():swipe());
      dressing(c.small);headings();undo.push(cut());undo.push(leave());tail();
      return function(){root.classList.remove('moving','wide');undo.forEach(function(f){f&&f()})};
    });
    ScrollTrigger.refresh();
    /* رابط مباشر لقسم: الأطوال تغيرت بعد التثبيت، فنرجع للقسم نفسه */
    var to=location.hash.length>1&&document.getElementById(location.hash.slice(1));if(to) setTimeout(function(){to.scrollIntoView()},60);
  }

  /* حدود الحروف بعد التشكيل: الكلمة تبقى نصًا متصلًا، والقناع يمشي عليها حرفًا حرفًا من اليمين */
  function letterEdges(el){
    var t=el.firstChild,r=document.createRange(),b=el.getBoundingClientRect(),out=[];
    for(var i=0;i<t.length;i++){ if(t.data[i]===' ')continue; r.setStart(t,i);r.setEnd(t,i+1);
      var q=r.getBoundingClientRect();out.push(Math.max(0,(LTR?b.right-q.right:q.left-b.left)/b.width*100)); }
    return out;
  }
  function paintName(sel){
    var tl=gsap.timeline(),at=0,step=small?.07:.088,clip=function(l){return LTR?'inset(-20% '+l+'% -35% -3%)':'inset(-20% -3% -35% '+l+'%)'};
    $$(sel||'.name .ln').forEach(function(n){
      tl.set(n,{clipPath:clip(100)},0);
      letterEdges(n).forEach(function(l,i,a){tl.to(n,{clipPath:clip(i===a.length-1?-3:l),duration:.085,ease:'power2.out'},at);at+=step});
      tl.set(n,{clearProps:'clipPath'},at+.1);
    });
    return tl;
  }
  function opening(){
    var tl=gsap.timeline({id:'open'}),top=$('.sticks b',cover),head=$('.sticks--head'),wide=innerWidth>820;
    var rest=wide?10:17;gsap.set(top,{transformOrigin:'100% 100%',rotation:rest});
    var idle=gsap.to(top,{rotation:rest+1.6,duration:.9,ease:'sine.inOut',repeat:-1,yoyo:true}),fired=false,btn=$('.cover-go',cover);
    var fire=function(e){if(fired)return;fired=true;idle.kill();btn.style.pointerEvents='none';cover.style.pointerEvents='none';['wheel','touchmove','keydown'].forEach(function(n){removeEventListener(n,fire)});clearTimeout(auto);/* اللي مستعجل ونزل بالسكرول ما ينتظر العد */if(e&&e.type&&e.type!=='click'&&e.type!=='keydown')tl.play('act');else tl.play()};
    var auto=setTimeout(fire,7000);tl.pause();
    btn.addEventListener('click',fire);['wheel','touchmove','keydown'].forEach(function(n){addEventListener(n,fire,{passive:true})});
    gsap.set(head,{autoAlpha:0});gsap.set('.eye-tx .ln',{clipPath:LTR?'inset(0 100% 0 0)':'inset(0 0 0 100%)'});
    /* العد على اللوح نفسه، على سرعة الموسيقى (92)، وكل كلمة ترفع العصا شوي */
    var act=$('.act'),BEAT=60/92,up=wide?[3,6,9,13]:[6,11,16,21];
    var say=function(w,i,at){tl.set(act,{autoAlpha:1},at).add(function(){act.textContent=w;act.dataset.n=i},at+.001)
      .fromTo(act,{'--k':1.14},{'--k':1,duration:.2,ease:'power4.out'},at).to(top,{rotation:up[i],duration:.12,ease:'power3.out'},at)};
    tl.set('.cover-go span',{autoAlpha:0},0);
    [tr('ثلاثة'),tr('اثنين'),tr('واحد')].forEach(function(w,i){say(w,i,i*BEAT);tl.add(function(){sfx.play('stick')},i*BEAT+.002)});
    tl.addLabel('act',3*BEAT).set('.cover-go span',{autoAlpha:0},'act');say(tr('أكشن!'),3,3*BEAT);
    /* لو سجّل محمد «أكشن» و«كات» بصوته: ضيف action و cut في vol، وملفاتها في s */
    tl.add(function(){sfx.play('action')},'act').addLabel('drop',4*BEAT-.1);
    tl.to(top,{rotation:0,duration:.1,ease:'power4.in'},'drop')
      .addLabel('clap')
      .add(function(){sfx.play('clap');sfx.music(true)},'clap-=.02')
      .fromTo(cover,{y:9},{y:0,duration:.22,ease:'elastic.out(1.4,.3)'},'clap')
      .addLabel('open','clap+=.24')
      .to('.act',{yPercent:130,duration:.8,ease:'expo.inOut'},'open')
      .to('.cover-board',{yPercent:100,duration:.8,ease:'expo.inOut'},'open')
      .to('.cover-up',{yPercent:-100,duration:.8,ease:'expo.inOut'},'open')
      .to('.cover .sticks',{y:function(){return -innerHeight*.34},duration:.8,ease:'expo.inOut'},'open')
      .fromTo('.eye',{scale:1.09,transformOrigin:'50% 48%'},{scale:1,duration:1.7,ease:'expo.out',clearProps:'transform'},'open+=.15')
      .add(paintName('.eye-tx .ln'),'open+=.45')
      .from('.eye-tx p,.eye-nav',{autoAlpha:0,duration:.4,clearProps:'opacity,visibility'},'open+=1.3')
      .set(head,{autoAlpha:1},'open+=.82')
      .add(function(){cover.remove();cover=null},'open+=.84');
  }

  /* وجه محمد يغطي الموقع، والسكرول يدخل من عدسته اليسرى إلى المشهد، وبعدها ينكتب اسمه */
  /* العدسة: نفس الحساب للدخول من النظارة والخروج منها. L=0 الصورة كاملة، L=1 داخل العدسة */
  var cl=function(x){return x<0?0:x>1?1:x},smo=function(x){x=cl(x);return x*x*(3-2*x)},mix=function(a,b,t){return a+(b-a)*t};
  function optic(frame,eye,inner){
    var im=$('img',eye),re=eye.parentNode.querySelector('.reel'),rg=$('.reel-g',re),m;
    return {
      size:function(){var w=frame.clientWidth,h=frame.clientHeight,tall=w/h<=1,iw=tall?1300:3200,ih=tall?2600:1800,q=Math.max(w/iw,h/ih);m={w:w,h:h,o:inner.offsetHeight-h,iw:iw*q,ih:ih*q,x:(w-iw*q)*(tall?.5:.12),y:(h-ih*q)*(tall?.62:.5),lx:tall?.533:.3529,ly:tall?.58:.483,lw:(tall?.17:.095)*iw*q};im.style.width=m.iw+'px';im.style.height=m.ih+'px';
        var S=(tall?1300:1800)*q;m.rx=(tall?0:170)*q+S*50/512;m.ry=(tall?880:0)*q-S*22/512;re.style.width=re.style.height=S*412/512+'px'},
      draw:function(L){
        var ox=m.x+m.lx*m.iw,oy=m.y+m.ly*m.ih,e=L*L*(1.6-.6*L),z=Math.pow(Math.max(m.w,m.h*1.3)*3.4/m.lw,e),k=smo(L*1.15),tx=mix(ox,m.w/2,k),ty=mix(oy,m.h/2,k),h=cl(m.lw*1.5*z/m.w);
        im.style.transform='translate('+(tx-m.lx*m.iw*z)+'px,'+(ty-m.ly*m.ih*z)+'px) scale('+z+')';eye.style.visibility=L>=1?'hidden':'visible';
        re.style.visibility=L>.8?'hidden':'inherit';re.style.transform='translate('+(tx-(m.lx*m.iw-m.rx)*z)+'px,'+(ty-(m.ly*m.ih-m.ry)*z)+'px) scale('+z+')';rg.setAttribute('transform','rotate('+(-L*300).toFixed(2)+' 256 184)');
        inner.style.transform=h>=1?'':'translate('+(tx-m.w/2*h)+'px,'+(m.o+ty-(m.o+m.h/2)*h)+'px) scale('+h+')'},
      kill:function(){[im,eye,inner,re].forEach(function(n){n.removeAttribute('style')});rg.removeAttribute('transform')}};
  }
  /* تقليل الحركة: البكرة ثابتة في مكانها خلف الراس */
  function still(){
    var put=function(){$$('.reel').forEach(function(re){var b=re.parentNode.querySelector('.eye img'),w=b.clientWidth,h=b.clientHeight,tall=innerWidth/innerHeight<=1,iw=tall?1300:3200,ih=tall?2600:1800,q=Math.max(w/iw,h/ih),S=(tall?1300:1800)*q;
      re.style.width=re.style.height=S*412/512+'px';re.style.transform='translate('+((w-iw*q)*.12+(tall?0:170)*q+S*50/512)+'px,'+((h-ih*q)*.5+(tall?880:0)*q-S*22/512)+'px)'})};
    put();addEventListener('resize',put);return function(){removeEventListener('resize',put);$$('.reel').forEach(function(r){r.removeAttribute('style')})};
  }
  function lens(){
    root.classList.add('lensing');
    var box=$('.lens'),st=$('.lens-st'),eye=$('.eye'),go=$('.eye-tx'),nav=$('.eye-nav'),hero=$('.hero'),shown=null,ink;
    var op=optic(st,eye,hero),size=op.size;
    var name=function(v){if(v===shown)return;shown=v;if(ink)ink.kill();
      if(v){gsap.set('.bar',{autoAlpha:0});ink=gsap.timeline().add(paintName(),0).to('.bar',{autoAlpha:1,duration:.4,clearProps:'opacity,visibility'},.6)}
      else{gsap.set('.name .ln',{clipPath:LTR?'inset(0 100% 0 0)':'inset(0 0 0 100%)'});gsap.set('.bar',{autoAlpha:0})}};
    var draw=function(L){
      op.draw(L);
      go.style.transform='translateX('+L*50+'vw) scale('+(1+L*2.4)+')';go.style.opacity=1-smo(L*2.8);go.style.visibility=nav.style.visibility=L<.4?'visible':'hidden';nav.style.opacity=1-cl(L*3);name(L>.86)};
    size();
    var t=ScrollTrigger.create({trigger:box,start:'top top',end:'bottom bottom',scrub:true,onUpdate:function(s){draw(s.progress)},onRefresh:function(s){size();draw(s.progress)}});draw(t.progress||0);
    return function(){t.kill();if(ink)ink.kill();root.classList.remove('lensing');op.kill();go.removeAttribute('style');nav.removeAttribute('style');gsap.set('.name .ln,.bar',{clearProps:'all'})};
  }

  /* الرؤية: الكلمات تُضاء، و«مدّ» تتمدد بالكشيدة. على الجوال بلا تثبيت */
  /* الخروج: «مشهد أخير» يصغر لين يصير داخل العدسة، ويطلع محمد بالأسود والنقاط الحمراء */
  function leave(){
    var box=$('.out'),st=$('.out-st'),last=$('.last'),bye=$('.bye'),tx=$('.eye-tx',bye),go=$('.bye-go'),op=optic(bye,$('.eye',bye),last),shown=null,ink;
    root.classList.add('leaving');
    var size=function(){st.style.top=Math.min(0,bye.offsetHeight-last.offsetHeight)+'px';box.style.height=last.offsetHeight+bye.offsetHeight*1.7+'px';op.size()};
    var name=function(v){if(v===shown)return;shown=v;if(ink)ink.kill();tx.style.pointerEvents=v?'auto':'none';
      if(v)ink=gsap.timeline().set(tx,{autoAlpha:1}).add(paintName('.bye .ln'),0).fromTo(go,{autoAlpha:0,y:18},{autoAlpha:1,y:0,duration:.35,ease:'power3.out'},.55);
      else ink=gsap.timeline().to(tx,{autoAlpha:0,duration:.15}).set('.bye .ln',{clipPath:LTR?'inset(0 100% 0 0)':'inset(0 0 0 100%)'})};
    var draw=function(p){var L=1-smo((p-.12)/.74);op.draw(L);bye.style.visibility=L>=1?'hidden':'visible';name(L<.12)};
    size();gsap.set('.bye .ln',{clipPath:LTR?'inset(0 100% 0 0)':'inset(0 0 0 100%)'});gsap.set(tx,{autoAlpha:0});
    var t=ScrollTrigger.create({trigger:box,start:function(){return 'top+='+last.offsetHeight+' bottom'},end:'bottom bottom',invalidateOnRefresh:true,onUpdate:function(s){draw(s.progress)},onRefreshInit:size,onRefresh:function(s){op.size();draw(s.progress)}});draw(t.progress||0);
    return function(){t.kill();if(ink)ink.kill();root.classList.remove('leaving');op.kill();[box,st,bye].forEach(function(n){n.removeAttribute('style')});gsap.set('.bye .ln,.bye .eye-tx,.bye-go',{clearProps:'all'})};
  }

  function vision(sm){
    var words=$$('.vision .w'),madd=$('.w--madd'),orig=madd.textContent,full=LTR?(sm?3:5):sm?4:8;
    var word=function(n){return LTR?'str'+new Array(n+2).join('e')+'tching':'يم'+new Array(n+1).join('ـ')+'دّ'};
    madd.textContent=word(full);madd.style.width=Math.ceil(madd.getBoundingClientRect().width)+'px';
    var tl=gsap.timeline({scrollTrigger:sm?{trigger:'.say',start:'top 78%',end:'bottom 62%',scrub:.3}:{trigger:'.vision',start:'center center',end:'+=60%',pin:true,scrub:.4}});
    words.forEach(function(w,i){tl.fromTo(w,{opacity:.62},{opacity:1,duration:1,ease:'none'},i)});
    var k={n:0};madd.textContent=word(0);
    tl.to(k,{n:full,duration:sm?4:7,ease:'none',onUpdate:function(){var s=word(Math.round(k.n));if(madd.textContent!==s)madd.textContent=s}},words.indexOf(madd));
    if(!sm) tl.to({}, {duration:3});
    return function(){madd.textContent=orig;madd.style.width=''};
  }

  function safelight(){ return $$('.fr article').map(function(a){var d=document.createElement('div');d.className='dev';a.appendChild(d);return d}) }
  function wheels(car,make){ $$('[id^=wheel],[data-id^=wheel]',car).forEach(function(w){make(w,w.dataset.cx+' '+w.dataset.cy)}) }

  /* الشريط العريض: التمرير يسحب الفيلم، والإطار يتحمّض وهو داخل */
  function film(){
    var track=$('.track'),car=$('.road .car'),strip=$('.strip'),dist=function(){return track.scrollWidth-root.clientWidth},devs=safelight(),at=0;
    strip.scrollLeft=0;
    var base=function(){return {trigger:'.works-pin',start:'top top',end:function(){return '+='+dist()*.62},scrub:.6,invalidateOnRefresh:true}};
    var run=gsap.to(track,{x:function(){return LTR?-dist():dist()},ease:'none',scrollTrigger:Object.assign(base(),{pin:true,onUpdate:function(t){sfx.roll();var i=Math.round(t.progress*($$('.fr').length-1));if(i!==at){at=i;sfx.play('frame')}}})});
    $$('.fr').forEach(function(f,i){
      gsap.to(devs[i],{opacity:0,ease:'none',scrollTrigger:i===0?{trigger:'.works-pin',start:'top 75%',end:'top 10%',scrub:true}:{trigger:f,containerAnimation:run,start:LTR?'left 88%':'right 12%',end:LTR?'left 38%':'right 62%',scrub:true}});
    });
    gsap.to(car,{x:function(){return -($('.road').clientWidth*.94-car.getBoundingClientRect().width)},ease:'none',scrollTrigger:base()});
    wheels(car,function(w,o){gsap.to(w,{rotation:-1440,svgOrigin:o,ease:'none',scrollTrigger:base()})});
    /* لوحة المفاتيح: الأسهم تسحب الشريط بمقدار إطار */
    var key=function(e){var d=(e.key==='ArrowLeft'?1:e.key==='ArrowRight'?-1:0)*(LTR?-1:1);if(!d)return;e.preventDefault();scrollBy({top:d*.62*$('.fr').offsetWidth,behavior:'smooth'})};
    strip.addEventListener('keydown',key);
    return function(){devs.forEach(function(d){d.remove()});strip.removeEventListener('keydown',key)};
  }
  /* الجوال: سحب طبيعي بالإصبع، والسيارة تتبع السحب */
  function swipe(){
    var strip=$('.strip'),car=$('.road .car'),devs=safelight(),fr=$$('.fr'),tick=false,at=0;
    var go=gsap.quickTo(car,'x',{duration:.3,ease:'power2'}),spin=[];
    wheels(car,function(w,o){gsap.set(w,{svgOrigin:o});spin.push(gsap.quickTo(w,'rotation',{duration:.3,ease:'power2'}))});
    var move=function(){tick=false;var max=strip.scrollWidth-strip.clientWidth,p=max?Math.abs(strip.scrollLeft)/max:0;
      go(-p*($('.road').clientWidth*.94-car.getBoundingClientRect().width));spin.forEach(function(s){s(-1080*p)});
      if(p>0)sfx.roll();var i=Math.round(p*(fr.length-1));if(i!==at){at=i;sfx.play('frame')}};
    var on=function(){if(!tick){tick=true;requestAnimationFrame(move)}};
    strip.addEventListener('scroll',on,{passive:true});
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);gsap.to(devs[fr.indexOf(e.target)],{opacity:0,duration:.7,ease:'power1.out'})}})},{threshold:.45});
    fr.forEach(function(f){io.observe(f)});
    return function(){strip.removeEventListener('scroll',on);io.disconnect();devs.forEach(function(d){d.remove()})};
  }

  /* قبل وبعد: البناء يطلع من الأرض، الفرش يدخل من الجنب، السيارة توصل، الإضاءة ترمش وتشتغل */
  function dressing(sm){
    var ticks=$$('.list li path'),li=$$('.list li');
    /* الطبقات تُحمّل قبل الوصول بشاشتين، حتى لا يظهر فراغ */
    ScrollTrigger.create({trigger:'.dress',start:'top 300%',once:true,onEnter:function(){$$('.l img').forEach(function(i){i.loading='eager'})}});
    ticks.forEach(function(p){var n=p.getTotalLength();gsap.set(p,{strokeDasharray:n+1,strokeDashoffset:n+1})});
    gsap.set('.l1',{clipPath:'inset(100% 0 0 0)'});gsap.set('.l2',{clipPath:'inset(0 0 0 100%)'});
    gsap.set('.l3',{clipPath:'inset(0 100% 0 0)'});gsap.set('.l4',{clipPath:'none',opacity:0});
    gsap.set('.ba--a',{autoAlpha:0});gsap.set(li,{opacity:.68});
    var tl=gsap.timeline({defaults:{ease:'none'},scrollTrigger:{trigger:'.stage',start:'top top',end:sm?'+=150%':'+=210%',pin:true,scrub:sm?.3:.5}});
    var tick=function(i,at){tl.to(ticks[i],{strokeDashoffset:0,duration:.18},at).to(li[i],{opacity:1,duration:.1},at)};
    var hit=function(k,at){tl.add(function(){if(tl.scrollTrigger.direction>0)sfx.play(k)},at)};
    hit('switch',3.86);hit('tube',3.92);
    tick(0,.05);
    tl.to('.ba--b',{autoAlpha:0,duration:.25},.45).to('.l1',{clipPath:'inset(0% 0 0 0)',duration:1},.4);tick(1,1.35);
    tl.to('.l2',{clipPath:'inset(0 0 0 0%)',duration:1},1.6);tick(2,2.55);
    tl.to('.l3',{clipPath:'inset(0 0% 0 0)',duration:.8},2.8);tick(3,3.55);
    [.5,.08,.7,.2,.9,.6,1].forEach(function(o,i){tl.to('.l4',{opacity:o,duration:.07},3.9+i*.09)});tick(4,4.55);
    tl.to('.ba--a',{autoAlpha:1,duration:.15},4.55).to({}, {duration:.8});
  }

  /* الاعتمادات: الصورة تتبع المؤشر. مع تقليل الحركة تظهر بجانبه بلا انزلاق */
  function credits(still){
    var p=$('.peek'),im=$('img',p),cap=$('figcaption',p),w=$('.credits .wrap'),list=$('.cr-list'),last=0,loaded=false;
    root.classList.add('hov','wide');
    gsap.set(p,{xPercent:-50,yPercent:-50,left:0,top:0,opacity:0,scale:still?1:.85});
    var d=still?0:.45;
    var x=still?gsap.quickSetter(p,'x','px'):gsap.quickTo(p,'x',{duration:d,ease:'power3'}),y=still?gsap.quickSetter(p,'y','px'):gsap.quickTo(p,'y',{duration:d,ease:'power3'}),r=still?function(){}:gsap.quickTo(p,'rotation',{duration:.5,ease:'power2'});
    var load=function(){if(loaded)return;loaded=true;$$('.cr[data-p]').forEach(function(c){(new Image()).src=c.dataset.p})};
    var mv=function(e){var b=w.getBoundingClientRect(),h=p.offsetHeight/2+10;x(gsap.utils.clamp(120,b.width-120,e.clientX-b.left));y(gsap.utils.clamp(h,innerHeight-h,e.clientY)-b.top);r(gsap.utils.clamp(-9,9,(e.clientX-last)*.6));last=e.clientX};
    var over=function(e){var c=e.target.closest('.cr');if(!c)return;p.classList.toggle('is-raw',!c.dataset.p);
      if(c.dataset.p) im.src=c.dataset.p; else cap.textContent=$('.cr-t',c).textContent;
      gsap.to(p,{opacity:1,scale:1,duration:still?0:.25,ease:'power2.out',overwrite:'auto'})};
    var out=function(){gsap.to(p,{opacity:0,scale:still?1:.85,duration:still?0:.2,overwrite:'auto'})};
    list.addEventListener('mouseenter',load);list.addEventListener('mousemove',mv);list.addEventListener('mouseover',over);list.addEventListener('mouseleave',out);
    return function(){root.classList.remove('hov');list.removeEventListener('mouseenter',load);list.removeEventListener('mousemove',mv);list.removeEventListener('mouseover',over);list.removeEventListener('mouseleave',out)};
  }

  function headings(){
    gsap.from('.mug img',{opacity:0,duration:1.8,ease:'power1.inOut',scrollTrigger:{trigger:'.mug',start:'top 78%'}});
    $$('.works h2,.credits h2,.sheet h2').forEach(function(h){
      gsap.fromTo(h,{clipPath:LTR?'inset(-10% 100% -30% 0%)':'inset(-10% 0% -30% 100%)'},{clipPath:LTR?'inset(-10% -4% -30% 0%)':'inset(-10% 0% -30% -4%)',duration:.8,ease:'power2.inOut',clearProps:'clipPath',scrollTrigger:{trigger:h,start:'top 88%',once:true}});
    });
    gsap.from('.ham',{rotation:-38,svgOrigin:'207 194',duration:.5,ease:'bounce.out',scrollTrigger:{trigger:'.skills',start:'top 70%',once:true}});
  }

  /* مشهد أخير: السيارة توصل وتوقف، والكلاكيت يطق مرة ثانية في آخر الصفحة */
  /* سكشن «كات»: العصا ترتفع وهو يدخل، وتطق لما يملى الشاشة، والموسيقى تسكت لحظة وترجع أوطى */
  function cut(){
    var sec=$('.cutsec'),top=$('.sticks b',sec),w=$('.cut-w'),open=innerWidth>820?13:21,back,shut=false;
    gsap.set(top,{transformOrigin:'100% 100%',rotation:open*.3});
    var lift=gsap.quickTo(top,'rotation',{duration:.25,ease:'power2.out'});
    ScrollTrigger.create({trigger:sec,start:'top bottom',end:'top 22%',onUpdate:function(t){if(!shut)lift(open*(.3+.7*t.progress))},
      onLeave:function(){shut=true;lift.tween.pause();gsap.killTweensOf(top);
        var seen=sec.getBoundingClientRect().bottom>0;
        gsap.timeline().to(top,{rotation:0,duration:.1,ease:'power4.in',onComplete:function(){if(seen)sfx.play('clap')}})
          .fromTo(w,{fontSize:'min(43vw,65vh)'},{fontSize:'min(36vw,54vh)',duration:.35,ease:'power4.out',clearProps:'fontSize'}).fromTo(sec,{y:8},{y:0,duration:.22,ease:'elastic.out(1.4,.3)',clearProps:'transform'},'<');
        if(seen){sfx.music(false,true);sfx.play('cut');clearTimeout(back);back=setTimeout(function(){sfx.music(true,.55)},1900)}},
      onEnterBack:function(){shut=false;lift=gsap.quickTo(top,'rotation',{duration:.25,ease:'power2.out'});clearTimeout(back);sfx.music(true)}});
    return function(){clearTimeout(back)};
  }
  function tail(){
    var c=$('.parked .car');
    gsap.from('.last h2',{clipPath:LTR?'inset(-10% 100% -30% 0%)':'inset(-10% 0% -30% 100%)',duration:1,ease:'power2.inOut',clearProps:'clipPath',scrollTrigger:{trigger:'.out',start:'top 60%',once:true}});
    var tl=gsap.timeline({scrollTrigger:{trigger:'.parked',start:'top 92%',once:true}});
    tl.from(c,{x:function(){return innerWidth},duration:1.9,ease:'power3.out'},0);
    wheels(c,function(w,o){tl.from(w,{rotation:900,svgOrigin:o,duration:1.9,ease:'power3.out'},0)});
    tl.from('.tag',{rotation:-60,autoAlpha:0,transformOrigin:'0% 50%',duration:.9,ease:'elastic.out(1,.4)'},1.4);
    var b=$('.sticks--tail b');gsap.set(b,{transformOrigin:'100% 100%',rotation:innerWidth>820?7:14});
    gsap.to(b,{rotation:0,duration:.11,ease:'power4.in',onStart:function(){gsap.delayedCall(.09,function(){sfx.play('clap')})},scrollTrigger:{trigger:'.out',start:function(){return 'top+='+$('.last').offsetHeight+' bottom+=6'},toggleActions:'play none none reverse'},onComplete:function(){gsap.fromTo('.last-tx',{y:7},{y:0,duration:.25,ease:'elastic.out(1.4,.3)'})}});
  }
})();
