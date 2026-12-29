/* Lista de Precios: pantalla tipo libro dentro de ipad.html (ES5 para el iPad viejo) */
(function(){
var P,items=[],sin=[],fecha='',cap=[],vocab={},el,body,inp,page=null,res=[],shown=0,q='',x0=0,y0=0,t;
var COL=['#C8102E','#0B6E75','#7A2E8E','#B85C00','#1F5FAD','#2F7D32'];
function $(i){return document.getElementById(i)}
function norm(s){return P.norm(s).replace(/[^a-z0-9]+/g,' ').replace(/^ | $/g,'')}
var css='#lbtn{display:block;margin:0 0 14px;padding:18px 22px;border-radius:14px;background:#C8102E;background:-webkit-linear-gradient(left,#8E0E22,#E8501E);color:#fff;font:bold 24px Georgia,serif;text-decoration:none}'+
'#lista{display:none;position:fixed;top:0;left:0;right:0;bottom:0;z-index:100;background:#FFFDF8;-webkit-flex-direction:column;flex-direction:column}'+
'#lh{background:#14213D;color:#fff;padding:10px 12px;border-bottom:5px solid #F2B705}#lh div{display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center}'+
'#lh b{-webkit-flex:1;flex:1;font:bold 24px Georgia,serif}#lh button{border:0;border-radius:20px;padding:9px 14px;margin-left:8px;font-size:15px;background:#fff;color:#14213D}'+
'#lq{width:100%;height:46px;margin-top:8px;border:0;border-radius:23px;padding:0 18px;font-size:18px;-webkit-appearance:none}'+
'#lb{-webkit-flex:1;flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:12px}#lb>*{max-width:900px;margin-left:auto;margin-right:auto}'+
'#lb h3{font:bold 28px Georgia,serif;margin-top:4px;margin-bottom:10px;color:#14213D}'+
'.lc{padding:16px;border-radius:12px;color:#fff;margin-bottom:10px;font:bold 22px Georgia,serif}.lc small{float:right;font:15px Helvetica}'+
'.ls{padding:14px 6px;border-bottom:1px dotted #999;font-size:18px}.ls small{float:right;color:#777}'+
'.li{display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;-webkit-flex-wrap:wrap;flex-wrap:wrap;padding:10px 8px;border-bottom:1px solid #E5E0D5}.li.in{background:#FFF1C2}'+
'.ln{-webkit-flex:1 1 240px;flex:1 1 240px;font-size:17px;font-weight:bold}.ln small{display:block;font-weight:normal;color:#777}'+
'.lp{width:110px;margin-left:auto;text-align:right;padding-right:12px;font:bold 20px Georgia,serif;color:#C8102E}'+
'.li button{width:46px;height:46px;border:0;border-radius:23px;background:#14213D;color:#fff;font-size:24px}.li input{width:56px;height:46px;text-align:center;font-size:18px;border:1px solid #CCC;margin:0 4px}'+
'#lf{display:-webkit-flex;display:flex;-webkit-align-items:center;align-items:center;background:#14213D;color:#fff;padding:10px 12px}#lf span{-webkit-flex:1;flex:1;text-align:center}'+
'#lf button{border:0;border-radius:22px;height:44px;padding:0 18px;font-size:16px;background:#F2B705;color:#14213D;font-weight:bold}';

function row(p){
  var n=P.qty(p.id),id=P.esc(p.id);
  return '<div class="li'+(n?' in':'')+'" data-l="'+id+'"><div class="ln">'+P.esc(p.name)+'<small>Art. '+P.esc(p.art)+'</small></div><div class="lp">'+P.fmt(p.unit)+'</div>'+
    '<button data-d="-1">−</button><input type="number" inputmode="numeric" value="'+n+'"><button data-d="1">+</button></div>';
}
function pie(){
  var L=P.lines();
  $('lt').innerHTML=L.count?'<b>'+L.count+'</b> en el pedido · <b>'+P.fmt(L.total)+'</b>':'Actualizada: '+P.esc(fecha);
  var pg=page&&!q;
  $('lprev').style.visibility=$('lnext').style.visibility=pg?'visible':'hidden';
}
function mas(){
  var h=res.slice(shown,shown+80).map(row).join('');
  shown+=80;$('lr').insertAdjacentHTML('beforeend',h);
}
function lista(tit,arr){
  res=arr;shown=0;
  body.innerHTML='<h3>'+P.esc(tit)+'</h3><div id="lr"></div>';mas();body.scrollTop=0;
}
function indice(){
  body.innerHTML='<h3>Índice</h3>'+cap.map(function(c,i){return '<div class="lc" data-c="'+i+'" style="background:'+COL[i%COL.length]+'">'+P.esc(c.n)+'<small>'+c.total+' artículos</small></div>'}).join('');
  body.scrollTop=0;
}
function subs(i){
  body.innerHTML='<h3 style="color:'+COL[i%COL.length]+'">'+P.esc(cap[i].n)+'</h3>'+cap[i].s.map(function(s,j){return '<div class="ls" data-c="'+i+'" data-s="'+j+'">'+P.esc(s.n)+'<small>'+s.a.length+'</small></div>'}).join('');
  body.scrollTop=0;
}
function abrirPag(i,j){page=[i,j];lista(cap[i].s[j].n,cap[i].s[j].a);pie()}
function pasar(d){
  if(!page||q)return;
  var i=page[0],j=page[1]+d;
  if(j<0){i--;if(i<0)return;j=cap[i].s.length-1}
  else if(j>=cap[i].s.length){i++;j=0;if(i>=cap.length)return}
  abrirPag(i,j);
}
/* una letra de más, de menos, cambiada o dos invertidas */
function casi(a,b){
  var i=0;if(Math.abs(a.length-b.length)>1)return false;
  while(i<a.length&&a[i]===b[i])i++;
  var x=a.slice(i),y=b.slice(i);
  return x.slice(1)===y.slice(1)||x.slice(1)===y||x===y.slice(1)||(x[0]===y[1]&&x[1]===y[0]&&x.slice(2)===y.slice(2));
}
function variantes(w){
  var v=[w],k;
  sin.forEach(function(s){if(norm(s[0])===w)v.push(norm(s[1]))});
  if(items.some(function(p){return p._n.indexOf(w)>-1}))return v;
  if(w.length>3&&!/\d/.test(w))for(k in vocab){if(casi(w,k)||(k.length>w.length&&casi(w,k.slice(0,w.length))))v.push(k)}
  return v;
}
function buscar(){
  var w=norm(q).split(' '),V=w.map(variantes),out=[];
  items.forEach(function(p,n){
    var score=0,s=' '+p._n;
    var ok=V.every(function(vs){return vs.some(function(v){if(s.indexOf(' '+v)>-1){score+=2;return true}if(s.indexOf(v)>-1){score+=1;return true}return false})});
    if(ok)out.push([p.art===q?999:score,n,p]);
  });
  out.sort(function(a,b){return b[0]-a[0]||a[1]-b[1]});
  lista(out.length+(out.length===1?' resultado':' resultados'),out.map(function(o){return o[2]}));
  if(!out.length)body.innerHTML+='<p>Probá con menos palabras o parte del nombre.</p>';
  pie();
}
function volver(){if(page&&!q){var i=page[0];page=null;subs(i)}else{q=inp.value='';page=null;indice()}pie()}
function cambiar(r,n){
  var id=r.getAttribute('data-l');P.set(id,n);n=P.qty(id);
  r.querySelector('input').value=n;r.className='li'+(n?' in':'');pie();
}
function crear(){
  
  el=document.createElement('div');el.id='lista';
  el.innerHTML='<div id="lh"><div><b>Lista de Precios</b><button id="lidx">Índice</button><button id="lx">Volver al catálogo</button></div><input id="lq" type="search" placeholder="Buscar por nombre o código" autocomplete="off" autocorrect="off" autocapitalize="off"></div><div id="lb"></div><div id="lf"><button id="lprev">‹ Anterior</button><span id="lt"></span><button id="lnext">Siguiente ›</button></div>';
  document.body.appendChild(el);body=$('lb');inp=$('lq');
  el.addEventListener('click',function(e){
    e.stopPropagation();
    var a=e.target,d=a.getAttribute('data-d');
    if(d){var r=a.parentNode;cambiar(r,P.qty(r.getAttribute('data-l'))+Number(d));return}
    if(a.id==='lx'){el.style.display='none';document.body.style.overflow='';P.refresh();return}
    if(a.id==='lidx'){q=inp.value='';page=null;indice();pie();return}
    if(a.id==='lprev')return pasar(-1);
    if(a.id==='lnext')return pasar(1);
    while(a&&a!==el&&a.getAttribute('data-c')===null)a=a.parentNode;
    if(!a||a===el)return;
    var c=+a.getAttribute('data-c'),j=a.getAttribute('data-s');
    if(j===null)subs(c);else abrirPag(c,+j);
  });
  el.addEventListener('change',function(e){e.stopPropagation();if(e.target.id!=='lq')cambiar(e.target.parentNode,e.target.value)});
  inp.addEventListener('input',function(e){
    e.stopPropagation();clearTimeout(t);
    t=setTimeout(function(){q=inp.value.replace(/^\s+|\s+$/g,'');if(norm(q))buscar();else{q='';if(page)abrirPag(page[0],page[1]);else indice();pie()}},180);
  });
  body.addEventListener('scroll',function(){if($('lr')&&shown<res.length&&body.scrollTop+body.clientHeight>body.scrollHeight-600)mas()});
  body.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;y0=e.touches[0].clientY});
  body.addEventListener('touchend',function(e){var dx=e.changedTouches[0].clientX-x0,dy=e.changedTouches[0].clientY-y0;if(Math.abs(dx)>80&&Math.abs(dx)>2*Math.abs(dy)){if(dx<0)pasar(1);else if(page&&page[1]===0)volver();else pasar(-1)}});
}
var st=document.createElement('style');st.innerHTML=css;document.head.appendChild(st);
window.LISTA={
  cargar:function(d,byid){
    P=window.PEL;var C={},S={};fecha=d.fecha;sin=d.sin||[];
    d.items.forEach(function(a){
      var p={id:'L'+a[0],art:a[0],name:a[1],unit:a[2],caja:a[2],venta:1,present:'',_l:1};
      p._n=norm(a[1]+' '+a[0]);p._n.split(' ').forEach(function(w){if(w.length>2)vocab[w]=1});
      byid[p.id]=p;items.push(p);
      var c=C[a[3]];if(!c){c=C[a[3]]={n:a[3],s:[],total:0};cap.push(c)}
      var k=a[3]+'|'+a[4];if(!S[k]){S[k]={n:a[4],a:[]};c.s.push(S[k])}
      S[k].a.push(p);c.total++;
    });
  },
  abrir:function(){
    if(!items.length){alert('No se pudo cargar la lista. Revisá el wifi y recargá.');return}
    if(!el)crear();
    el.style.display='-webkit-flex';el.style.display=el.style.display||'flex';
    document.body.style.overflow='hidden';
    q=inp.value='';page=null;indice();pie();
  }
};
})();
