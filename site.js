var yEl=document.getElementById('y');if(yEl)yEl.textContent=new Date().getFullYear();
// Light that follows the pointer across each glass surface
document.querySelectorAll('.glass').forEach(function(el){
  el.addEventListener('pointermove', function(e){
    if(e.pointerType!=='mouse'||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
    var r = el.getBoundingClientRect();
    el.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    el.style.setProperty('--my', (e.clientY - r.top) + 'px');
  });
});

// Sliding glass lens in the nav
(function(){
  var nav=document.querySelector('nav'),lens=nav.querySelector('.lens');
  var links=[].slice.call(nav.querySelectorAll('a'));
  var ids=['top','projects','skills','about','contact'];
  var cur=nav.querySelector('[data-current]')||links[0],at=null,hover=false;

  // Refraction only where backdrop-filter accepts SVG filters (Chromium)
  var uad=navigator.userAgentData;
  if(uad&&uad.brands&&uad.brands.some(function(b){return /Chromium/.test(b.brand)})){
    var svg="<svg xmlns='http://www.w3.org/2000/svg' width='300' height='60' viewBox='0 0 300 60' preserveAspectRatio='none'><defs>"
      +"<linearGradient id='r' x1='0' x2='1' y1='0' y2='0'><stop offset='0' stop-color='rgb(255,0,0)'/><stop offset='.25' stop-color='rgb(128,0,0)'/><stop offset='.75' stop-color='rgb(128,0,0)'/><stop offset='1' stop-color='rgb(0,0,0)'/></linearGradient>"
      +"<linearGradient id='g' x1='0' x2='0' y1='0' y2='1'><stop offset='0' stop-color='rgb(0,255,0)'/><stop offset='.3' stop-color='rgb(0,128,0)'/><stop offset='.7' stop-color='rgb(0,128,0)'/><stop offset='1' stop-color='rgb(0,0,0)'/></linearGradient></defs>"
      +"<rect width='300' height='60' fill='black'/><rect width='300' height='60' fill='url(#r)'/><rect width='300' height='60' fill='url(#g)' style='mix-blend-mode:screen'/></svg>";
    document.getElementById('lgmap').setAttribute('href','data:image/svg+xml,'+encodeURIComponent(svg));
    document.documentElement.classList.add('refract');
  }

  function size(w,h){
    var f=document.getElementById('lg'),i=document.getElementById('lgmap');
    [f,i].forEach(function(el){el.setAttribute('width',w);el.setAttribute('height',h)});
  }
  function place(a,instant){
    if(a===at&&!instant)return;
    lens.style.left=a.offsetLeft+'px';
    lens.style.width=a.offsetWidth+'px';
    size(a.offsetWidth,lens.offsetHeight||40);
    at=a;
  }
  function init(){
    lens.style.transition='none';at=null;place(cur,true);
    requestAnimationFrame(function(){requestAnimationFrame(function(){lens.style.transition=''})});
  }
  function setCur(a){
    if(a===cur)return;
    cur.classList.remove('on');cur=a;cur.classList.add('on');
    if(!hover)place(cur);
    if(nav.scrollWidth>nav.clientWidth)nav.scrollTo({left:a.offsetLeft-24,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'});
  }
  links.forEach(function(a){
    a.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse'){hover=true;place(a)}});
    a.addEventListener('focus',function(){place(a)});
    a.addEventListener('click',function(){setCur(a)});
  });
  nav.addEventListener('pointerleave',function(){hover=false;place(cur)});
  nav.addEventListener('focusout',function(){place(cur)});

  var tick=false;
  function spy(){
    tick=false;var y=window.scrollY,idx=0;
    ids.forEach(function(id,n){
      var el=document.getElementById(id);
      if(id!=='top'&&el&&el.getBoundingClientRect().top<=window.innerHeight*0.4)idx=n;
    });
    if(window.innerHeight+y>=document.documentElement.scrollHeight-4)idx=ids.length-1;
    setCur(links[idx]);
  }
  var home=!!document.getElementById('projects');
  if(home)window.addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(spy)}},{passive:true});
  window.addEventListener('resize',init);
  window.addEventListener('load',function(){init();if(home)spy()});
  cur.classList.add('on');init();
})();

// Project gallery with lightbox
(function(){
  var sec=document.getElementById('gallery-section');
  if(!sec)return;
  var lb,list,i,x0=0;
  function live(){return [].slice.call(sec.querySelectorAll('.shot img'))}
  addEventListener('load',function(){if(!live().length)sec.hidden=true});
  function show(n){
    i=(n+list.length)%list.length;
    var im=lb.querySelector('img');im.src=list[i].src;im.alt=list[i].alt;
  }
  function close(){if(lb){lb.remove();lb=null;document.removeEventListener('keydown',key)}}
  function key(e){
    if(e.key==='Escape')close();
    if(e.key==='ArrowLeft')show(i-1);
    if(e.key==='ArrowRight')show(i+1);
  }
  function open(n){
    list=live();
    lb=document.createElement('div');lb.className='lb';
    lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');lb.setAttribute('aria-label','Photo viewer');
    lb.innerHTML='<img alt=""><button class="lbb x" type="button">Close</button><button class="lbb p" type="button">Previous</button><button class="lbb n" type="button">Next</button>';
    document.body.appendChild(lb);show(n);
    lb.addEventListener('click',function(e){
      var c=e.target.classList;
      if(c.contains('p'))show(i-1);
      else if(c.contains('n'))show(i+1);
      else if(c.contains('x')||e.target===lb)close();
    });
    lb.addEventListener('touchstart',function(e){x0=e.touches[0].clientX},{passive:true});
    lb.addEventListener('touchend',function(e){var d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>50)show(d>0?i-1:i+1)});
    document.addEventListener('keydown',key);
  }
  sec.addEventListener('click',function(e){
    var b=e.target.closest('.shot');if(!b)return;
    var im=b.querySelector('img');open(live().indexOf(im));
  });
})();
