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
pre='<script>try{const g=new URLSearchParams(location.search).get("gorunum");if(g==="dost"||g==="ruh")sessionStorage.setItem("mf-test-bond",g);}catch(e){}</script>'
s=s.replace(head,head+pre,1)
badge=('<button id="mf-deneme-rozet" type="button" onclick="try{const c=sessionStorage.getItem(\'mf-test-bond\')===\'dost\'?\'ruh\':\'dost\';sessionStorage.setItem(\'mf-test-bond\',c);location.reload()}catch(e){}" style="position:fixed;top:calc(env(safe-area-inset-top,0px) + 6px);left:50%;transform:translateX(-50%);'
       'z-index:2147483647;background:#E8A23A;color:#1A1A1A;font:700 10px/1 system-ui;'
       'letter-spacing:.12em;padding:5px 10px;border:0;border-radius:99px;opacity:.92">TEST · <span id="mf-deneme-mod"></span></button>'
       '<script>try{document.getElementById("mf-deneme-mod").textContent=(sessionStorage.getItem("mf-test-bond")||localStorage.getItem("mf-bond"))==="dost"?"CAN DOSTU":"RUH EŞİ"}catch(e){}</script>')
s=s.replace('</body>',badge+'</body>',1)
open(dst,'w',encoding='utf-8').write(s)
print('ok',len(s))
