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
  var ids=links.map(function(link){return link.hash.slice(1)});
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

// Native dialog provides focus containment and Escape handling.
(function(){
  const shots = Array.from(document.querySelectorAll('.shot'));
  if (!shots.length) return;
  const viewer = document.createElement('dialog');
  viewer.className = 'viewer';
  viewer.setAttribute('aria-label','Project photos');
  viewer.innerHTML = '<button class="close">Close ×</button><img alt=""><p aria-live="polite"></p><div><button>Previous</button><button>Next</button></div>';
  document.body.append(viewer);
  const [close, previous, next] = viewer.querySelectorAll('button');
  const photo = viewer.querySelector('img');
  let index = 0, start;
  function show(n){
    index = (n + shots.length) % shots.length;
    const source = shots[index].querySelector('img');
    photo.src = source.src;
    photo.alt = source.alt;
    const caption = source.closest('figure')?.querySelector('figcaption');
    viewer.querySelector('p').textContent = caption?.textContent || source.alt;
  }
  if (shots.length === 1) previous.parentElement.hidden = true;
  shots.forEach((button,n) => button.addEventListener('click', () => {
    show(n);
    viewer.showModal();
  }));
  previous.onclick = () => show(index-1);
  next.onclick = () => show(index+1);
  close.onclick = () => viewer.close();
  viewer.onclick = e => { if(e.target === viewer) viewer.close(); };
  viewer.onkeydown = e => {
    if(e.key === 'ArrowRight') show(index+1);
    if(e.key === 'ArrowLeft') show(index-1);
  };
  viewer.ontouchstart = e => {start=e.touches[0].clientX;};
  viewer.ontouchend = e => {
    const delta = e.changedTouches[0].clientX - start;
    if(Math.abs(delta)>50) show(index + (delta>0 ? -1 : 1));
  };
})();
