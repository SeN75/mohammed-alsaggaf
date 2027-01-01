(function(){'use strict';
var $=function(s,c){return(c||document).querySelector(s)},$$=function(s,c){return[].slice.call((c||document).querySelectorAll(s))},A=window.ACT,calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.documentElement.classList.add('js');
function cl(v){return Math.max(0,Math.min(1,v))}function ez(v){return 1-Math.pow(1-v,3)}
/* الديكور يكبر من إطار صغير، وبعده كل ديكور يغطي اللي قبله */
var reel=$('.reel'),fr=$$('.fr'),big=$('.big'),hp=$('.ph');
function run(){var y=scrollY,H=innerHeight;if(y<H*1.2&&!calm)hp.style.translate='0 '+y*.18+'px';
  if(!reel)return;var b=reel.getBoundingClientRect();if(b.top>H||b.bottom<0)return;var p=-b.top/(b.height-H)*fr.length,pre=cl(1-b.top/H);
  fr.forEach(function(f,i){var q=i?cl((p-i+.35)/.6):cl(p/.55),v=i?q>0:true,cov=i<fr.length-1&&p>i+1.25;f.style.visibility=v&&!cov?'visible':'hidden';if(!v||cov)return;
    if(!i){var k=1-ez(q);f.style.clipPath='inset('+(30*k+8*(1-pre))+'% '+(innerWidth>820?33:20)*k+'%)'}else f.style.clipPath='inset('+(1-ez(q))*100+'% 0 0)';
    if(!calm)f.firstChild.style.transform='scale('+(1.18-.13*cl((p-i+.4)/1.6))+')';f.lastChild.style.opacity=i?cl((q-.55)/.4):cl((q-.7)/.3)});
  big.style.opacity=1-cl(p/.38);big.style.scale=calm?1:1+p*.5}
var t=false;function tick(){if(!t){t=true;requestAnimationFrame(function(){t=false;run()})}}addEventListener('scroll',tick,{passive:true});addEventListener('resize',tick);run();
fr.forEach(function(f){f.addEventListener('click',function(){A.play('switch');A.open(+f.dataset.w)})});
/* قبل وبعد */
if($('.cmp'))(function(){var c=$('.cmp'),r=$('input',c),raf,used=false;function set(v){c.style.setProperty('--p',v+'%')}
r.addEventListener('input',function(){used=true;cancelAnimationFrame(raf);set(r.value)});
function sweep(){if(calm)return;cancelAnimationFrame(raf);var s=performance.now();(function go(n){var k=cl((n-s)/2600),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2,v=6+e*60;r.value=v;set(v);if(k<1)raf=requestAnimationFrame(go)})(s)}
new IntersectionObserver(function(e,o){if(e[0].isIntersecting){o.disconnect();if(!used)sweep()}},{threshold:.5}).observe(c);
var bt=$$('.ba .tabs button'),bn=0;bt.forEach(function(b){b.addEventListener('click',function(){A.play('switch');bt.forEach(function(x){x.setAttribute('aria-pressed',x===b)});var n=++bn;c.classList.add('sw');var i0=$('.i0',c),i1=$('.i1',c);
  setTimeout(function(){if(n!==bn)return;i0.src=b.dataset['0'];i1.src=b.dataset['1'];$('.t0',c).textContent=tr('قبل');$('.t1',c).textContent=tr(b.dataset.b);Promise.all([i0,i1].map(function(i){return i.decode().catch(function(){})})).then(function(){if(n!==bn)return;c.classList.remove('sw');used=false;sweep()})},280)})});
})();
/* الجدار */
var ul=$('.cols'),li=ul?$$('li',ul):[],fb=$$('.wall .tabs button'),ft;
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('see');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});li.concat($$('.sk li')).forEach(function(l){io.observe(l)});
fb.forEach(function(b){b.addEventListener('click',function(){A.play('switch');fb.forEach(function(x){x.setAttribute('aria-pressed',x===b)});ul.classList.add('sw');clearTimeout(ft);ft=setTimeout(function(){li.forEach(function(l){l.hidden=!!b.dataset.f&&l.dataset.c!==b.dataset.f});ul.classList.remove('sw')},300)})});
li.forEach(function(l){var b=l.firstChild;b.addEventListener('click',function(){view(window.PROJ[+b.dataset.p],0)})});
/* الفيديو: ملف على الموقع أو يوتيوب. يوتيوب ما يشتغل داخل صفحة مفتوحة كملف، فنعطي رابط */
function player(v,t){var b=document.createElement('div');b.className='vbox';b.style.setProperty('--va',v.ar||1.7778);
  if(v.src){var d=document.createElement('video');d.src=v.src;d.controls=d.autoplay=d.playsInline=true;d.poster=v.th||'';b.append(d);var pr=d.play();if(pr)pr.catch(function(){})}
  else if(location.protocol==='file:'){b.classList.add('ext');if(v.th)b.style.backgroundImage='url('+v.th+')';var a=document.createElement('a');a.className='btn';a.target='_blank';a.rel='noopener';a.href='https://www.youtube.com/watch?v='+v.yt;a.textContent=tr('افتحه في YouTube');var n=document.createElement('p');n.textContent=tr('يشتغل هنا داخل الصفحة بعد النشر.');b.append(a,n)}
  else{var i=document.createElement('iframe');i.src='https://www.youtube-nocookie.com/embed/'+v.yt+'?autoplay=1&rel=0&playsinline=1';i.title=tr('فيديو ')+t;i.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';i.allowFullscreen=true;i.referrerPolicy='strict-origin-when-cross-origin';b.append(i)}
  A.music(false);return b}
/* شاهد: النور يطفي والشاشة تشتغل */
var wa=$('.watch');if(wa){var sc=$('.scr',wa),pl=$('.pl',sc),off=$('.off',wa),vn=0,vb=$$('.vl button',wa);
  var stop=function(){if(!wa.classList.contains('on'))return;wa.classList.remove('on');off.hidden=true;$$('.vbox',sc).forEach(function(x){x.remove()});pl.hidden=false;A.music(true)};
  var start=function(n){vn=n;var x=window.VIDS[n];vb.forEach(function(b,i){if(i===n)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')});$('.now b',wa).textContent=x.t;$('.now span',wa).textContent=x.s;$('img',pl).src=x.v.th||'';pl.setAttribute('aria-label',tr('شغّل ')+x.t);A.play('switch');$$('.vbox',sc).forEach(function(q){q.remove()});pl.hidden=true;sc.append(player(x.v,x.t));wa.classList.add('on');off.hidden=false};
  pl.addEventListener('click',function(){start(vn)});vb.forEach(function(b,i){b.addEventListener('click',function(){start(i);sc.scrollIntoView({block:'center',behavior:calm?'auto':'smooth'})})});off.addEventListener('click',function(){A.play('switch');stop();pl.focus({preventScroll:true})});
  new IntersectionObserver(function(e){if(!e[0].isIntersecting)stop()},{threshold:0}).observe(sc)}
/* العارض */
var lb=$('.lb'),im=$('img',lb),cur,at=0,lt;
function put(){var h=cur.ph[at];im.width=h[1];im.height=h[2];im.src=h[0];im.alt=tr('صورة من ')+cur.t;$('b',lb).textContent=cur.t;$('p span',lb).textContent=cur.y+tr('، صورة ')+(at+1)+tr(' من ')+cur.ph.length;$$('[data-l]',lb).forEach(function(b){b.hidden=cur.ph.length<2})}
function clr(){$$('.vbox',lb).forEach(function(x){x.remove()});if(lb.classList.contains('vid')){lb.classList.remove('vid');A.music(true)}}
function film(w,i){cur=w;at=i;lb.classList.add('vid');im.removeAttribute('src');$$('.vbox',lb).forEach(function(x){x.remove()});$('.vx',lb).append(player(w.v[i],w.t));$('b',lb).textContent=w.t;$('p span',lb).textContent=w.y+(w.v.length>1?tr('، فيديو ')+(i+1)+tr(' من ')+w.v.length:tr('، البرومو'));$$('[data-l]',lb).forEach(function(b){b.hidden=w.v.length<2});if(!lb.open)up()}
function view(w,i){cur=w;at=i;put();up()}
function up(){lb.showModal();document.body.classList.add('wait');requestAnimationFrame(function(){lb.classList.add('in')})}
function mv(d){if(lb.classList.contains('vid')){if(cur.v.length>1)film(cur,(at+d+cur.v.length)%cur.v.length);return}if(cur.ph.length<2)return;at=(at+d+cur.ph.length)%cur.ph.length;lb.classList.add('sw');clearTimeout(lt);lt=setTimeout(function(){put();im.decode().catch(function(){}).then(function(){lb.classList.remove('sw')})},230)}
function shut(){if(!lb.classList.contains('in'))return;lb.classList.remove('in');setTimeout(function(){lb.close()},380)}
$$('[data-l]',lb).forEach(function(b){b.addEventListener('click',function(){mv(+b.dataset.l)})});im.addEventListener('click',function(){mv(1)});$('.lx').addEventListener('click',shut);
lb.addEventListener('cancel',function(e){e.preventDefault();shut()});lb.addEventListener('close',function(){clr();lb.classList.remove('in','sw');if(!$('.wd').open)document.body.classList.remove('wait')});
lb.addEventListener('keydown',function(e){if(e.key=='ArrowLeft')mv(1);if(e.key=='ArrowRight')mv(-1)});
var x0=null;lb.addEventListener('pointerdown',function(e){x0=e.clientX});lb.addEventListener('pointerup',function(e){if(x0!==null&&e.pointerType!='mouse'&&Math.abs(e.clientX-x0)>50)mv(e.clientX>x0?1:-1);x0=null});
window.GAL=function(w){var pv=$('.pv');pv.hidden=!w.v.length;pv.onclick=function(){film(w,0)};var g=$('.gal');g.textContent='';(w.ph||[]).forEach(function(h,i){var b=document.createElement('button'),m=new Image();b.type='button';b.setAttribute('aria-label',tr('كبّر صورة ')+(i+1));m.src=h[3];m.alt='';b.append(m);b.addEventListener('click',function(){view(w,i)});g.append(b)})};
})();
