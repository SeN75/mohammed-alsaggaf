/* اللغة: نصوص السكربت، وزر التبديل يرجعك لنفس القسم بدون ما يعيد الكلاكيت */
window.LTR=document.documentElement.dir==='ltr';window.tr=function(s){return (window.TR||{})[s]||s};
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a.lg');if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return;
  if(a.classList.contains('lg0'))return;e.preventDefault();var id='top';document.querySelectorAll('main section[id],#last').forEach(function(s){if(s.getBoundingClientRect().top<innerHeight*.5)id=s.id});
  try{sessionStorage.setItem('sw',id)}catch(x){}location.href=a.getAttribute('href')+'#'+id});
window.SW=null;try{SW=sessionStorage.getItem('sw');sessionStorage.removeItem('sw')}catch(x){}
if(SW)addEventListener('load',function(){setTimeout(function(){history.replaceState(null,'',location.pathname+location.search)},3000)});
