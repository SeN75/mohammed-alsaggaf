(function(){
  var n=0,t=0;
  document.addEventListener('click',function(e){
    if(!e.target.closest||!e.target.closest('.bye-go .tape')){n=0;return}
    n=e.timeStamp-t<900?n+1:1;t=e.timeStamp;
    if(n>2)location.href='cut/';
  });
})();
