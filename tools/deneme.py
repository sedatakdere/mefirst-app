"""Test kopyası üretir: app/index.html -> deneme/index.html
Canlıya dokunmaz. Kullanım: python3 tools/deneme.py <kaynak index.html> <hedef deneme/index.html>"""
import sys
src,dst=sys.argv[1],sys.argv[2]
s=open(src,encoding='utf-8').read()
head=('<head><meta name="robots" content="noindex,nofollow"><base href="/app/">'
      '<meta name="mf-deneme" content="1">')
assert s.count('<head>')>=1
s=s.replace('<head>',head,1)
sw='navigator.serviceWorker.register("/app/sw.js",{scope:"/app/"})'
assert sw in s, 'sw register bulunamadı'
s=s.replace(sw,'Promise.resolve()')
# Test görünümü: ?gorunum=dost|ruh -> sadece bu sekmede (sessionStorage), canlıya sızmaz
ob='function bond(){'
assert s.count(ob)==1
s=s.replace(ob,ob+'try{const tb=sessionStorage.getItem("mf-test-bond");if(tb)return tb;}catch(e){}')
ow='localStorage.setItem("mf-bond",b);'
assert s.count(ow)==1
s=s.replace(ow,'if(!sessionStorage.getItem("mf-test-bond"))localStorage.setItem("mf-bond",b);')
# Test alanında Biz ikimiz şifresi sorulmaz (sadece bellekte açılır; kayıtlı şifreye dokunmaz)
ol='function openLove(){if(love.unlocked)'
assert s.count(ol)==1
s=s.replace(ol,'function openLove(){love.unlocked=true;if(love.unlocked)')
dbg=('<script>(function(){function box(m){try{let b=document.getElementById("mf-dbg");if(!b){b=document.createElement("div");b.id="mf-dbg";'
     'b.style.cssText="position:fixed;left:8px;right:8px;bottom:calc(env(safe-area-inset-bottom,0px) + 90px);z-index:2147483647;background:#B00020;color:#fff;font:600 11px/1.35 monospace;padding:8px 10px;border-radius:10px;max-height:40vh;overflow:auto;white-space:pre-wrap";'
     '(document.body||document.documentElement).appendChild(b);}b.textContent+=m+"\\n";}catch(e){}}'
     'addEventListener("error",e=>box("HATA: "+e.message+" @"+(e.lineno||"")+":"+(e.colno||"")));'
     'addEventListener("unhandledrejection",e=>box("HATA(async): "+(e.reason&&(e.reason.stack||e.reason.message)||e.reason)));})();</script>')
pre=dbg+'<script>try{const g=new URLSearchParams(location.search).get("gorunum");if(g==="dost"||g==="ruh")sessionStorage.setItem("mf-test-bond",g);}catch(e){}</script>'
s=s.replace(head,head+pre,1)
badge=('<button id="mf-deneme-rozet" type="button" onclick="try{const c=sessionStorage.getItem(\'mf-test-bond\')===\'dost\'?\'ruh\':\'dost\';sessionStorage.setItem(\'mf-test-bond\',c);location.reload()}catch(e){}" style="position:fixed;top:calc(env(safe-area-inset-top,0px) + 6px);left:50%;transform:translateX(-50%);'
       'z-index:2147483647;background:#E8A23A;color:#1A1A1A;font:700 10px/1 system-ui;'
       'letter-spacing:.12em;padding:5px 10px;border:0;border-radius:99px;opacity:.92">TEST · <span id="mf-deneme-mod"></span></button>'
       '<script>try{document.getElementById("mf-deneme-mod").textContent=(sessionStorage.getItem("mf-test-bond")||localStorage.getItem("mf-bond"))==="dost"?"CAN DOSTU":"RUH EŞİ"}catch(e){}</script>')
trace=('<script>(function(){if(!/[?&]iz=1/.test(location.search))return;function L(m){try{let b=document.getElementById("mf-trc");if(!b){b=document.createElement("div");b.id="mf-trc";'
  'b.style.cssText="position:fixed;left:6px;right:6px;bottom:calc(env(safe-area-inset-bottom,0px) + 6px);z-index:2147483646;background:rgba(0,0,0,.78);color:#9f9;font:600 10px/1.3 monospace;padding:6px 8px;border-radius:8px;max-height:28vh;overflow:hidden;white-space:pre-wrap;pointer-events:none";'
  'document.body.appendChild(b);b._l=[];}b._l.push(new Date().toTimeString().slice(3,8)+" "+m);b._l=b._l.slice(-12);b.textContent=b._l.join("\\n");}catch(e){}}'
  'try{const so=show;show=function(){const a=step;let r;try{r=so.apply(this,arguments);}catch(e){L("show HATA "+e.message);throw e;}'
  'L("show "+a+"->"+step+" gorunen="+[...document.querySelectorAll("[data-step]")].filter(x=>!x.hidden).map(x=>x.dataset.step).join(",")+" kilit="+love.unlocked);return r;};'
  'const ol=openLove;openLove=function(){L("openLove kilit="+love.unlocked);return ol.apply(this,arguments);};'
  'const lr=loveRender;loveRender=function(){try{return lr.apply(this,arguments);}catch(e){L("loveRender HATA "+e.message);throw e;}};'
  'const ll=loveLock;loveLock=function(){L("loveLock!");return ll.apply(this,arguments);};'
  'const lg=lockSetup;lockSetup=function(){L("lockSetup (step="+step+")");return lg.apply(this,arguments);};}catch(e){L("trace kurulamadı "+e.message);}'
  'document.addEventListener("visibilitychange",()=>L("gorunurluk "+document.visibilityState));addEventListener("popstate",e=>L("geri/pop "+JSON.stringify(e.state)));'
  'document.addEventListener("fullscreenchange",()=>L("tamekran "+!!document.fullscreenElement));L("iz basladi");})();</script>')
s=s.replace('</body>',badge+trace+'</body>',1)
open(dst,'w',encoding='utf-8').write(s)
print('ok',len(s))
