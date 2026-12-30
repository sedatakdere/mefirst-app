"""Me First iOS: uygulamanın kodu (HTML/JS/CSS) cihaza gömülür; görseller ve sık güncellenen veriler
(kapaklar, afişler, etkinlikler, katalog) <base> ile mefirst.app'ten canlı gelir."""
import os, re, shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
WWW=os.path.join(ROOT,'ios-app','www');REMOTE='https://mefirst.app'
shutil.rmtree(WWW,ignore_errors=True);os.makedirs(os.path.join(WWW,'app'))
html=open(os.path.join(ROOT,'app','index.html'),encoding='utf-8').read()
html=re.sub(r'navigator\.serviceWorker\.register\([^)]*\)','Promise.resolve()',html)
# <base> mefirst.app'e işaret ettiği için göreli yönlendirme uygulamadan çıkıp Safari'ye gidiyordu: yerel adrese sabitle
_n=html.count('location.replace(location.pathname+"?silindi=1")')
html=html.replace('location.replace(location.pathname+"?silindi=1")','location.replace(location.href.split("#")[0].split("?")[0]+"?silindi=1")')
print('silindi yönlendirmesi düzeltildi:',_n)
shim='''<meta name="mf-platform" content="ios"><base href="%s/app/"><script>
/* iOS uygulaması: tam ekran isteği yok (iOS "tam ekrandasınız" uyarısı çıkarıyor), "Ana Ekrana Ekle" ipucu yok */
(function(){try{["requestFullscreen","webkitRequestFullscreen","webkitRequestFullScreen"].forEach(function(k){try{Object.defineProperty(Element.prototype,k,{value:undefined,configurable:true,writable:true})}catch(e){}});}catch(e){}
try{Object.defineProperty(Navigator.prototype,"standalone",{get:function(){return true},configurable:true})}catch(e){}
try{localStorage.setItem("mefirst-inst","x")}catch(e){}})();
/* iOS: mefirst.app görselleri hikâye stüdyosunda tuvale çizilebilsin diye CORS ile yüklenir */
(function(){try{var d=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,"src"),R=/^https:\\/\\/mefirst\\.app\\//,A=/^[a-z]+:|^\\/\\/|^data:|^blob:/i;
Object.defineProperty(HTMLImageElement.prototype,"src",{configurable:true,get:function(){return d.get.call(this)},set:function(v){try{var u=String(v);if(R.test(u)||!A.test(u))this.crossOrigin="anonymous";}catch(e){}d.set.call(this,v)}});}catch(e){}})();
</script>'''%REMOTE
html=html.replace('<head>','<head>'+shim,1)
open(os.path.join(WWW,'app','index.html'),'w',encoding='utf-8').write(html)
open(os.path.join(WWW,'index.html'),'w').write('<!doctype html><meta charset="utf-8"><script>location.replace("app/index.html")</script>')
print('www ready',round(os.path.getsize(os.path.join(WWW,'app','index.html'))/1e6,1),'MB')
