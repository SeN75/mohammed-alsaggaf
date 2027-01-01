(function(){'use strict';
var $=function(s,c){return(c||document).querySelector(s)},$$=function(s,c){return[].slice.call((c||document).querySelectorAll(s))},W=window.WORKS,body=document.body;
/* صوت */
var A={};['clap','switch','tube','music'].forEach(function(n){var a=A[n]=new Audio('s/'+n+'.mp3');a.preload=n=='music'?'none':'auto';a.volume=n=='clap'?.5:.35});A.music.loop=true;A.music.volume=.07;
var snd=$('.snd'),on=false;function play(n){if(!on)return;A[n].currentTime=0;A[n].play().catch(function(){})}
function sound(v){on=v;snd.setAttribute('aria-pressed',v);if(v)A.music.play().catch(function(){});else Object.keys(A).forEach(function(k){A[k].pause()})}
snd.addEventListener('click',function(){sound(!on)});
document.addEventListener('visibilitychange',function(){if(document.hidden)A.music.pause();else if(on&&!document.querySelector('.vbox'))A.music.play().catch(function(){})});
/* الكلاكيت */
var sl=$('.slate'),rest=$$('header,main');history.scrollRestoration='manual';scrollTo(0,0);body.classList.add('wait');rest.forEach(function(e){e.inert=true});sl.focus();
sl.addEventListener('click',function(){if(sl.classList.contains('cut'))return;sound(true);sl.classList.add('cut');setTimeout(function(){play('clap')},90);
  setTimeout(enter,1000)});
function enter(){body.classList.remove('wait');rest.forEach(function(e){e.inert=false});lamp(true)}
/* اللمبة */
var hero=$('.hero'),cord=$('.cord');
function lamp(v){hero.classList.toggle('off',!v);hero.classList.remove('fl');if(v){void hero.offsetWidth;hero.classList.add('fl');play('tube')}else A.tube.pause();cord.setAttribute('aria-pressed',v);$('span',cord).textContent=v?tr('طفّ النور'):tr('ولّع النور')}
if(window.SW){sl.style.transition='none';sl.classList.add('cut');enter();var sec=document.getElementById(SW);if(sec)addEventListener('load',function(){sec.scrollIntoView({behavior:'instant'})})}
cord.addEventListener('click',function(){play('switch');lamp(hero.classList.contains('off'))});
hero.addEventListener('pointermove',function(e){var b=$('.ph').getBoundingClientRect();if(!hero.classList.contains('off'))return;hero.classList.add('torch');hero.style.setProperty('--x',e.clientX-b.left+'px');hero.style.setProperty('--y',e.clientY-b.top+'px')});
hero.addEventListener('pointerleave',function(){hero.classList.remove('torch')});
/* الأعمال: اللي قدامك يبان بوستره */
var rows=$$('.wg li button'),pic=$('.pic'),pics=[].slice.call(pic.children),cur=-1,held=false;
function show(i){if(i===cur)return;if(cur>=0){rows[cur].classList.remove('on');pics[cur].classList.remove('on')}cur=i;rows[i].classList.add('on');pics[i].classList.add('on');pics[i].loading='eager';if(pics[i+1])pics[i+1].loading='eager';pic.style.setProperty('--g','rgb('+W[i].g+')')}
function near(){if(held)return;var y=innerHeight*(innerWidth>820?.5:.66),b=0,d=1e9;rows.forEach(function(r,i){var q=r.getBoundingClientRect(),v=Math.abs(q.top+q.height/2-y);if(v<d){d=v;b=i}});show(b)}
rows.forEach(function(r,i){r.addEventListener('pointerenter',function(e){if(e.pointerType=='mouse'){held=true;show(i)}});r.addEventListener('focus',function(){show(i)});r.addEventListener('click',function(){show(i);open(i)})});
$('.wg ol').addEventListener('pointerleave',function(){held=false});addEventListener('wheel',function(){held=false},{passive:true});
/* نافذة العمل */
var dg=$('.wd'),box=$('.dg'),at=0;
function fill(i){at=(i+W.length)%W.length;var w=W[at],p=$('.dp');p.textContent='';if(w.img){var m=new Image();m.src=w.img;m.alt=tr('بوستر ')+w.t;m.style.setProperty('--w',pics[at].getAttribute('width')+'px');p.append(m)}else{var q=document.createElement('p');q.className='plate';q.textContent=w.t;p.append(q)}
  $('#dt').textContent=w.t;$('.en').textContent=w.en;$('.en').hidden=!w.en;var d=$('dl',dg);d.textContent='';[[tr('السنة'),w.y],[tr('النوع'),w.k],[tr('دور محمد'),w.r],[tr('الإخراج'),w.by]].forEach(function(x){if(!x[1])return;var a=document.createElement('dt'),b=document.createElement('dd'),c=document.createElement('bdi');a.textContent=x[0];c.textContent=x[1];b.append(c);d.append(a,b)});
  if(window.GAL)GAL(w);}
function open(i){fill(i);dg.showModal();dg.scrollTop=0;$('#dt').focus();body.classList.add('wait');requestAnimationFrame(function(){dg.classList.add('in')})}
function shut(){if(!dg.classList.contains('in'))return;dg.classList.remove('in');setTimeout(function(){dg.close()},380)}
dg.addEventListener('cancel',function(e){e.preventDefault();shut()});dg.addEventListener('close',function(){dg.classList.remove('in');body.classList.remove('wait');show(at);rows[at].focus({preventScroll:true});var b=rows[at].getBoundingClientRect();if(b.top<80||b.bottom>innerHeight)rows[at].scrollIntoView({block:'center',behavior:'instant'})});
$('.x').addEventListener('click',shut);var tm;function step(d){box.classList.add('sw');clearTimeout(tm);at=(at+d+W.length)%W.length;tm=setTimeout(function(){fill(at);dg.scrollTop=0;box.classList.remove('sw')},230)}
$$('[data-d]').forEach(function(b){b.addEventListener('click',function(){step(+b.dataset.d)})});dg.addEventListener('keydown',function(e){if(e.key=='ArrowLeft')step(1);if(e.key=='ArrowRight')step(-1)});
window.ACT={open:open,play:play,music:function(v){if(!v)A.music.pause();else if(on)A.music.play().catch(function(){})}};
/* الكلام ينوّر مع النزول */
var say=$('.say');say.innerHTML=say.textContent.split(' ').map(function(w){return'<span>'+w+'</span>'}).join(' ');var ws=$$('span',say);
function words(){var b=say.getBoundingClientRect(),n=(innerHeight*.86-b.top)/(innerHeight*.42)*ws.length;ws.forEach(function(w,i){w.classList.toggle('on',i<n)})}
/* الستارة */
var bl=$('.bl'),h=$('span',bl);for(var i=0;i<16;i++){var s=document.createElement('b');s.style.setProperty('--i',i);h.append(s)}
var man=false;bl.addEventListener('click',function(){man=true;play('switch');bl.classList.toggle('open')});new IntersectionObserver(function(e){if(!man)bl.classList.toggle('open',e[0].isIntersecting)},{threshold:.35}).observe(bl);
var q=false;function tick(){q=false;near();words()}addEventListener('scroll',function(){if(!q){q=true;requestAnimationFrame(tick)}},{passive:true});addEventListener('resize',tick);tick();
})();
