(function(){
var calm=matchMedia('(prefers-reduced-motion: reduce)').matches,S=[].slice.call(document.querySelectorAll('.sheet')),H=56,prog=document.getElementById('prog');
if(!calm)document.body.classList.add('stack');
function place(){S.forEach(function(s){if(!s.classList.contains('src'))s.style.setProperty('--top',Math.min(H,innerHeight-s.offsetHeight)+'px')})}
var up=document.getElementById('up');up.onclick=function(){scrollTo({top:0,behavior:calm?'auto':'smooth'})};
function move(){up.hidden=scrollY<innerHeight*.6;var m=document.documentElement.scrollHeight-innerHeight;prog.style.transform='scaleX('+(m>0?scrollY/m:0)+')';
 if(calm)return;S.forEach(function(s){if(!s.classList.contains('iran'))return;var k=Math.max(0,Math.min(1,(s.getBoundingClientRect().top-H-24)/innerHeight));s.style.transform=k?'translateX('+(k*28)+'%)':''})}
/* جای واقعی عنصر در جریان صفحه، بی‌اثر چسبندگی */
function jump(el){document.body.classList.remove('stack');S.forEach(function(s){s.style.transform=''});
 var y=el.getBoundingClientRect().top+scrollY-H-12,sh=el.closest('.sheet'),stick=sh.getBoundingClientRect().top+scrollY+sh.offsetHeight-innerHeight,top=sh.getBoundingClientRect().top+scrollY-H;
 if(!calm){document.body.classList.add('stack');if(!sh.classList.contains('src'))y=Math.min(y,Math.max(top,stick))}scrollTo(0,y);move()}
document.addEventListener('click',function(e){var a=e.target.closest('a[href^="#"]');
 document.querySelectorAll('.top>details[open]').forEach(function(d){if(!d.contains(e.target)||(a&&a.closest('.top ol')))d.open=false});
 if(!a)return;var el=document.getElementById(a.getAttribute('href').slice(1));if(!el)return;e.preventDefault();
 if(a.closest('sup')){var d=document.getElementById('note');d.firstChild.innerHTML='<b>'+el.querySelector('summary').innerHTML+'</b>'+el.querySelector('p').outerHTML;d.showModal()}else jump(el)});
document.querySelectorAll('.rail').forEach(function(r){var o=r.querySelector('ol');r.querySelectorAll('button').forEach(function(b){b.onclick=function(){o.scrollBy({left:b.dataset.d*(o.firstElementChild.offsetWidth+14),behavior:calm?'auto':'smooth'})}})});
document.querySelectorAll('.graph[id^="dag-"]').forEach(function(f){var d=window.BOOK[f.id],n=f.querySelector('.gn');AZG.dag(f.querySelector('.g'),{title:f.querySelector('figcaption').textContent,nodes:d.nodes,onSelect:function(i){n.textContent=i?d.full[i]:'برای خواندن متن هر گام، روی آن بزنید.';place()}})});
addEventListener('keydown',function(e){if(e.target.closest('ol,dialog,input,.graph')||e.altKey||e.ctrlKey||e.metaKey)return;var a=document.querySelector(e.key==='ArrowLeft'?'.top a.next':e.key==='ArrowRight'?'.top a.prev':'x-none');if(a)location.href=a.href});
addEventListener('scroll',move,{passive:true});addEventListener('resize',place);
if(window.ResizeObserver){var ro=new ResizeObserver(place);S.forEach(function(s){ro.observe(s)})}
place();move();
addEventListener('beforeprint',function(){document.querySelectorAll('.src details').forEach(function(d){d.open=true})});
addEventListener('load',function(){place();var el=location.hash&&document.getElementById(location.hash.slice(1));if(el)setTimeout(function(){jump(el)},60)});
})();
