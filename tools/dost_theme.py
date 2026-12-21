import re,sys
p=sys.argv[1]; s=open(p).read()
assert 'bond-dost' not in s, 'already patched'
M=[('#FFF4F8','#FFF8EE'),('rgba(255,244,248','rgba(255,248,238'),('rgba(242,127,174','rgba(232,162,58'),
('rgba(247,168,200','rgba(246,201,120'),('rgba(185,138,240','rgba(63,167,160'),('rgba(243,156,192','rgba(240,190,110'),
('rgba(244,163,168','rgba(240,190,110'),('rgba(29,20,40','rgba(20,26,30'),('#F27FAE','#E8A23A'),('#C98BE6','#3FA7A0'),
('#F7A8C8','#F6C978'),('#E2689A','#C9832A'),('#3E2D55','#2C3A3E'),('#4A2A48','#3A3326'),('#2E2340','#1F2A2E'),
('#5A2C47','#5A4422'),('#4A3135','#24403E'),('#22162C','#161C20'),('#7A3563','#7A5420'),('#4A2F78','#1D4F4B'),
('#3B1D40','#2B2A22'),('#2B1736','#1C2428'),('#1D1428','#13181C'),('#FDECEF','#FBF1DE'),
('var(--pink-d)','#B7791F'),('var(--pink)','#F3C46B'),('var(--peach)','#A9DCD3'),('var(--lilac)','#9ED0CB')]
HEART_URI_PATH="M12 21S1 14 1 7a5.5 5.5 0 0 1 11-1.5A5.5 5.5 0 0 1 23 7c0 7-11 14-11 14Z"
GLASS_URI_PATH="M6 1h12l-1.6 7.5q-.8 2 0 4L18 21H6l1.6-8.5q.8-2 0-4Z"
import colorsys
def _sh(r,g,b,a=None):
    h,l,s_=colorsys.rgb_to_hls(r/255,g/255,b/255)
    hd=h*360
    if s_>0.12 and (hd>=250 or hd<12):
        nh=(36 if (hd>=300 or hd<12) else 176)/360
        ns=min(1,s_*0.95)
        r2,g2,b2=[round(x*255) for x in colorsys.hls_to_rgb(nh,l,ns)]
        return r2,g2,b2
    return r,g,b
def _hex(m):
    t=m.group(1);pre=m.group(0)[:-len(t)]
    if len(t)==3: t=''.join(c*2 for c in t)
    r,g,b=int(t[0:2],16),int(t[2:4],16),int(t[4:6],16)
    return pre+'%02X%02X%02X'%_sh(r,g,b)
def _rgba(m):
    r,g,b=int(m.group(2)),int(m.group(3)),int(m.group(4))
    r,g,b=_sh(r,g,b)
    return f"{m.group(1)}({r},{g},{b}{m.group(5)}"
def mapc(b):
    for a,z in M:
        if a.startswith('var('): b=b.replace(a,z)
    b=re.sub(r'(?:#|%23)([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b',_hex,b)
    b=re.sub(r'(rgba?)\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)([^)]*\))',_rgba,b)
    return b.replace(HEART_URI_PATH,GLASS_URI_PATH)
KEYRE=re.compile(r'(love|[.#]cp-|[.#]bz-|\.cpa|[.#]lv-|\.lk-|\.lock|lhero|plove)')
def pre(sel):
    # her kopya aynı ek ağırlığı alır (html.bond-dost = +0,1,1); love-on kapsamı :where ile (ağırlıksız)
    out=[]
    for part in sel.split(','):
        part=part.strip()
        if not part: continue
        if part.startswith(':root'): return None
        scoped=('love-on' in part) or ('go-love' in part)
        if part.startswith('html'):
            m=re.match(r'html((?:\[[^\]]*\]|[.#:][\w-]+(?:\([^)]*\))?)*)(.*)',part)
            out.append('html.bond-dost'+m.group(1)+('' if scoped else ' :where(body.love-on)')+m.group(2)); continue
        if part.startswith('body'):
            out.append('html.bond-dost '+(part if scoped else 'body:where(.love-on)'+part[4:])); continue
        out.append('html.bond-dost '+(part if scoped else ':where(body.love-on) '+part))
    return ','.join(out)
def has_color(b):
    import colorsys
    for t in re.findall(r'(?:#|%23)([0-9A-Fa-f]{6})\b',b):
        r,g,bb=int(t[:2],16),int(t[2:4],16),int(t[4:],16);h,l,sa=colorsys.rgb_to_hls(r/255,g/255,bb/255)
        if sa>.12 and (h*360>=250 or h*360<12): return True
    for m in re.findall(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)',b):
        r,g,bb=map(int,m);h,l,sa=colorsys.rgb_to_hls(r/255,g/255,bb/255)
        if sa>.12 and (h*360>=250 or h*360<12): return True
    return any(v in b for v in ('var(--pink','var(--peach','var(--lilac'))
extra=[]
for st in re.findall(r'<style[^>]*>(.*?)</style>',s,re.S):
    st=re.sub(r'/\*.*?\*/','',st,flags=re.S)
    for a,b in re.findall(r'([^{}@;]+)\{([^{}]*)\}',st):
        a=a.strip()
        if not a or a.startswith(('from','to')) or re.fullmatch(r'[\d.%,\s]+',a): continue
        if 'url(' in b and HEART_URI_PATH not in b: continue
        if not has_color(b): continue
        ps=pre(a)
        if not ps: continue
        # sadece rengi değişen bildirimleri kopyala (display/konum vb. ASLA)
        decls=[d for d in re.split(r';(?![^(]*\))',b) if d.strip()]
        keep=[]
        for d in decls:
            nd=mapc(d)
            if nd!=d: keep.append(nd.strip())
        if keep: extra.append(ps+'{'+';'.join(keep)+'}')
emb_css="""
html.bond-dost body.love-on{--pink:#F3C46B;--peach:#A9DCD3;--lilac:#9ED0CB;--pink-d:#B7791F}
html.bond-dost body.love-on .love .btn,html.bond-dost body.love-on .cp-go{color:#2A1A08!important}
html.bond-dost body.love-on .love .lv-emb{filter:drop-shadow(0 8px 20px rgba(232,162,58,.5))}
html.bond-dost #go-love .pi .dg{width:30px;height:30px;display:block}
"""
css='<style id="bond-dost-css">'+'\n'.join(extra)+emb_css+'</style>'
s=s.replace('</body>',css+'\n</body>',1)
# erken sınıf (titreme olmasın)
s=s.replace('<head>','<head><script>try{if((sessionStorage.getItem("mf-test-bond")||localStorage.getItem("mf-bond"))==="dost")document.documentElement.classList.add("bond-dost")}catch(e){}</script>',1)
GL='<svg viewBox="0 0 100 100" aria-hidden="true"><defs><linearGradient id="dsg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF6E2" stop-opacity=".92"/><stop offset=".3" stop-color="#F3C77A"/><stop offset="1" stop-color="#B0521A"/></linearGradient></defs><path d="M47 22c-3-4 3-6 0-10M54 24c-3-4 3-6 0-10" fill="none" stroke="#FFF8EE" stroke-opacity=".55" stroke-width="2.6" stroke-linecap="round"/><g transform="rotate(-15 38 90)"><ellipse cx="38" cy="91" rx="17" ry="4.5" fill="#3FA7A0"/><path d="M27 37h22l-3.2 17q-1.6 4 0 8L49 87H27l3.2-25q1.6-4 0-8z" fill="url(#dsg)"/><path d="M27 37h22" stroke="#FFF8EE" stroke-width="2.4" stroke-linecap="round"/><path d="M31 42l2 11" stroke="#fff" stroke-opacity=".65" stroke-width="2.6" stroke-linecap="round"/></g><g transform="rotate(15 62 90)"><ellipse cx="62" cy="91" rx="17" ry="4.5" fill="#3FA7A0"/><path d="M51 37h22l-3.2 17q-1.6 4 0 8L73 87H51l3.2-25q1.6-4 0-8z" fill="url(#dsg)"/><path d="M51 37h22" stroke="#FFF8EE" stroke-width="2.4" stroke-linecap="round"/><path d="M55 42l2 11" stroke="#fff" stroke-opacity=".65" stroke-width="2.6" stroke-linecap="round"/></g><path d="M50 27v-5M44 29l-3-3M56 29l3-3" stroke="#F6C978" stroke-width="2.6" stroke-linecap="round"/></svg>'
js=r'''<script>
(function(){const GL=%s;
function bondTheme(b){const d=b==="dost";document.documentElement.classList.toggle("bond-dost",d);if(!d)return;
 const e=document.querySelector(".love .lv-emb");if(e&&!e.dataset.dost){e.dataset.dost=1;e.innerHTML=GL;}
 const t=document.querySelector("#go-love .pi");if(t&&!t.dataset.dost){t.dataset.dost=1;t.innerHTML=GL.replace('<svg ','<svg class="dg" ').replace(/id="dsg"/,'id="dsg2"').replace(/url\(#dsg\)/g,'url(#dsg2)');}
 const lk=document.getElementById("lk-emb");if(lk&&!lk.dataset.dost){lk.dataset.dost=1;const bd=lk.querySelector(".lk-body");if(bd)bd.setAttribute("d","M24 46h52a8 8 0 0 1 8 8v30a8 8 0 0 1-8 8H24a8 8 0 0 1-8-8V54a8 8 0 0 1 8-8z");const C={lkg1:["#FFE9B8","#E8A23A","#2E8C88"],lkg2:["#FFF3D6","#9ED0CB"]};for(const id in C){const g=lk.querySelector("#"+id);if(g)[...g.querySelectorAll("stop")].forEach((x,i)=>C[id][i]&&x.setAttribute("stop-color",C[id][i]));}}
 const sm=document.querySelector("#go-love small");if(sm&&!sm.dataset.dost){sm.dataset.dost=1;sm.textContent="Planlar, oyunlar ve mesajlar";}
 document.querySelectorAll('.love .seg [data-tab="formula"],.love .seg [data-tab="msg"]').forEach(x=>{if(x.dataset.dost)return;x.dataset.dost=1;x.textContent=x.textContent.replace("💞","🤝").replace("💌","✉️");});}
window.bondTheme=bondTheme;
document.addEventListener("DOMContentLoaded",()=>{try{bondTheme((sessionStorage.getItem("mf-test-bond")||localStorage.getItem("mf-bond"))==="dost"?"dost":"ruh")}catch(e){}});
})();
</script>''' % ('"'+GL.replace('"','\\"')+'"')
s=s.replace('</body>',js+'\n</body>',1)
# bondSync'e bağla
old='function bondSync(){const b=bond();'
assert s.count(old)==1
s=s.replace(old,old+'try{window.bondTheme&&bondTheme(b)}catch(e){}')
# seçim butonlarındaki "Ruh eşim" yazısı değişmesin
old2='if(p&&!/^(TEXTAREA|INPUT|SCRIPT|STYLE)$/.test(p.nodeName))root.nodeValue=bondText(root.nodeValue);'
assert s.count(old2)==1
s=s.replace(old2,'if(p&&!/^(TEXTAREA|INPUT|SCRIPT|STYLE)$/.test(p.nodeName)&&!(p.closest&&p.closest("[data-bd],[data-bs]")))root.nodeValue=bondText(root.nodeValue);')
n=0
open(p,'w').write(s)
print('rules',len(extra),'invite',n)
