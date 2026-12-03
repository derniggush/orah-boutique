from pathlib import Path
import re, zipfile
dist=Path("dist")
# Optional bundle contains previously reviewed background-edited photographs and campaign imagery.
bundle=Path("ORAH_D_Final_Assets.zip")
if bundle.is_file():
    with zipfile.ZipFile(bundle) as z:
        for member in z.infolist():
            if re.fullmatch(r"orah-(lookbook|campaign)/[a-z0-9]+\.webp",member.filename):
                z.extract(member,dist)
p=dist/"version-d/index.html"
s=p.read_text()
# Absolute asset paths work on both root and the former D URL.
s=s.replace('href="../','href="/').replace('src="../','src="/')
s=s.replace('ÓRAH Hair &amp; Beauty · The Beauty Edit','ÓRAH Hair &amp; Beauty · Erwitte')
s=s.replace('ÓRAH Hair &amp; Beauty · Designvorschau','ÓRAH Hair &amp; Beauty · Erwitte').replace('<a href="/">Zur Designauswahl</a>','')
# Keep noindex until legal pages and final images have been approved.
s=s.replace('Kampagnenmotive KI-generiert · Freigabe ausstehend','Kampagnenmotive KI-generiert · Portfoliofotos bearbeitet')
# No questionable cutting images. Optional new approved campaign package.
hero=dist/"orah-campaign"
names=["wash","consult","blowout","style"]
if all((hero/(n+".webp")).is_file() for n in names):
    photos=''.join(f'<img class="{"active" if i==0 else ""}" src="/orah-campaign/{n}.webp" alt="KI-Kampagnenmotiv: Persönliche Haarpflege und Styling" {"fetchpriority=high" if i==0 else "loading=lazy"} width="1600" height="900">' for i,n in enumerate(names))
    s=re.sub(r'(<div class="hero-media">).*?(<span class="hero-note">)',lambda m:m[1]+photos+m[2],s,flags=re.S)
    s=s.replace('class="hero-media"','class="hero-media landscape"')
    dots=''.join(f'<button data-slide="{i}" aria-label="Kampagnenmotiv {i+1}" aria-current="{"true" if i==0 else "false"}"></button>' for i in range(len(names)))
    s=re.sub(r'(<div class="hero-controls">).*?(<button class="pause">)',lambda m:m[1]+dots+m[2],s,flags=re.S)
    if (hero/"bridal.webp").is_file(): s=s.replace('/campaign/look-4.webp','/orah-campaign/bridal.webp')
else:
    # Use existing edited portfolio photographs until approved new campaign assets are uploaded.
    s=s.replace('/campaign/look-2.webp','/version-b/assets/p5.webp').replace('/campaign/look-3.webp','/version-b/assets/p57.webp').replace('/campaign/look-1.webp','/version-b/assets/p73.webp')
    s=s.replace('KI-Kampagnenmotiv: Haarstyling in luxuriöser Salonatmosphäre','Bearbeiteter Haarlook').replace('<span class="hero-note">KI-Kampagnenmotiv</span>','<span class="hero-note">Bearbeitete Portfoliofotos</span>')
    s=s.replace('Kampagnenmotiv 1','Haarlook 1').replace('Kampagnenmotiv 2','Haarlook 2').replace('Kampagnenmotiv 3','Haarlook 3')
if not (hero/"bridal.webp").is_file():
    s=s.replace('/campaign/look-4.webp','/version-b/assets/n3.webp').replace('KI-Kampagnenmotiv: Brautstyling','Portfoliofoto: Brautstyling').replace('<div class="caption">KI-Kampagnenmotiv</div>','<div class="caption">Portfoliofoto</div>')
s=s.replace(' Termin per WhatsApp</a><dialog>',' Termin vereinbaren</a><dialog>')
s=s.replace('</head>','<link rel="stylesheet" href="/orah-d.css?v=4"></head>')

# Only show visually checked neutral-background images. New matching retouches are
# used as soon as the optional bundle exists. Never silently substitute unrelated models.
clean={"p5","p66","p56","p57","p20","p13","p73","n7","n6","p34","p50","p65"}
retouch=dist/"orah-lookbook"
def clean_look(m):
    markup=m.group(0)
    match=re.search(r'src="/version-b/assets/([a-z0-9]+)\.webp"',markup)
    if not match:
        return ""
    name=match.group(1)
    if (retouch/(name+".webp")).is_file():
        return markup.replace("/version-b/assets/"+name+".webp","/orah-lookbook/"+name+".webp")
    return markup if name in clean else ""
s=re.sub(r'<button\b[^>]*class="look"[^>]*>.*?</button>',clean_look,s,flags=re.S)
s=re.sub(r'<details class="more">\s*<summary>[^<]*</summary>\s*<div class="looks">\s*</div>\s*</details>','',s,flags=re.S)
# Remove studio-background bridal fallback unless its matching edited photograph is present.
if (retouch/"n3.webp").is_file():
    s=s.replace('/version-b/assets/n3.webp','/orah-lookbook/n3.webp')
else:
    s=re.sub(r'<img\b[^>]*src="/version-b/assets/n3\.webp"[^>]*>','',s)
    s=s.replace('<section class="section"><div class="shell feature"><div><div class="eyebrow">For your special day','<section class="section bridal-text-only"><div class="shell feature"><div><div class="eyebrow">For your special day')
s=s.replace('Bearbeitete Portfoliofotos · Studio-Visualisierung.','Ausgewählte Portfoliofotos · Hintergründe KI-bearbeitet.')
# Keep campaign labels distinct from the customer lookbook.
s=s.replace('Kampagnenmotive KI-generiert · Portfoliofotos bearbeitet','Portfoliofotos KI-bearbeitet · Kampagnenmotive KI-generiert')


# Separate, labelled portrait / work slideshow in the founder section.
# Prefer the approved newer campaign when uploaded; use existing safe motifs otherwise.
portrait="/version-a/assets/deborah.webp"
work=[("/orah-campaign/"+n+".webp",label) for n,label in [
    ("wash","Haarpflege"),("consult","Persönliche Beratung"),("blowout","Styling mit Rundbürste"),("style","Styling")]]
work=[(url,label) for url,label in work if (dist/url.lstrip("/")).is_file()]
if not work:
    work=[("/campaign/look-2.webp","Haarstyling"),("/campaign/look-3.webp","Persönliche Beratung"),("/campaign/look-4.webp","Bridal Styling")]
work=[(url,label) for url,label in work if (dist/url.lstrip("/")).is_file()]
if work:
    from html import escape
    slides=[(portrait,"Deborah Topp · Originalporträt")]+[(u,"KI-Kampagnenmotiv · "+l) for u,l in work]
    frames="".join('<figure class="founder-frame'+(' active' if i==0 else '')+'" aria-hidden="'+str(i!=0).lower()+'"><img src="'+escape(u,quote=True)+'" alt="'+escape(l,quote=True)+'" loading="lazy" decoding="async"><figcaption>'+escape(l)+'</figcaption></figure>' for i,(u,l) in enumerate(slides))
    dots="".join('<button type="button" class="founder-dot" aria-label="Bild '+str(i+1)+' anzeigen" aria-current="'+str(i==0).lower()+'"></button>' for i in range(len(slides)))
    carousel='<div class="founder-gallery" aria-label="Deborah: Porträt und KI-Kampagnenmotive"><div class="founder-stage">'+frames+'</div><div class="founder-controls">'+dots+'<button type="button" class="founder-pause" aria-pressed="false">Pause</button></div></div>'
    s,n=re.subn(r'<img\b[^>]*src="/version-a/assets/deborah\.webp"[^>]*>',lambda m:carousel,s,count=1)
    if n!=1: raise RuntimeError("Founder portrait anchor not found")
    s=s.replace("</head>",'''<style>
.founder-gallery{min-width:0;width:100%;margin:0}
.founder-stage{position:relative;width:100%;aspect-ratio:4/5;overflow:hidden;background:#e8dfd3}
.founder-frame{position:absolute;inset:0;margin:0;display:grid;grid-template-rows:minmax(0,1fr) auto;opacity:0;visibility:hidden;transition:opacity .85s ease,visibility 0s linear .85s}
.founder-frame.active{opacity:1;visibility:visible;transition:opacity .85s ease}
.founder-frame img{display:block;width:100%;height:100%;object-fit:contain;object-position:center;background:#e8dfd3;min-height:0}
.founder-frame figcaption{font-size:11px;padding:8px 12px;color:#625345;background:#f1e9df;text-align:center;line-height:1.4}
.founder-controls{display:flex;align-items:center;justify-content:center;gap:4px;padding-top:8px;flex-wrap:wrap}
.founder-dot{border:0;background:transparent;padding:12px 3px;width:28px;min-height:34px}
.founder-dot:after{content:"";display:block;width:100%;height:2px;background:#c9b9a5}
.founder-dot[aria-current="true"]:after{background:#302820;height:3px}
.founder-pause{background:transparent;border:0;padding:8px 10px;font-size:12px;color:#625345}
.founder-controls button:focus-visible{outline:2px solid #846d54;outline-offset:2px}
@media(max-width:900px){.founder-stage{aspect-ratio:4/5}.founder-gallery{max-width:560px;margin:0 auto}.founder-controls{margin-bottom:10px}}
@media(prefers-reduced-motion:reduce){.founder-frame,.founder-frame.active{transition:none}}
</style></head>''')
    s=s.replace("</body>",'''<script>
(()=>{const root=document.querySelector(".founder-gallery");if(!root)return;
const frames=[...root.querySelectorAll(".founder-frame")],dots=[...root.querySelectorAll(".founder-dot")],button=root.querySelector(".founder-pause");
let i=0,t=null,visible=false,paused=matchMedia("(prefers-reduced-motion: reduce)").matches;
function show(n){i=n;frames.forEach((f,j)=>{f.classList.toggle("active",j===i);f.setAttribute("aria-hidden",String(j!==i))});dots.forEach((d,j)=>d.setAttribute("aria-current",String(j===i)))}
function run(){clearInterval(t);button.textContent=paused?"Abspielen":"Pause";button.setAttribute("aria-pressed",String(paused));if(!paused&&visible&&!document.hidden)t=setInterval(()=>show((i+1)%frames.length),6500)}
dots.forEach((d,j)=>d.addEventListener("click",()=>{show(j);run()}));button.addEventListener("click",()=>{paused=!paused;run()});
if("IntersectionObserver" in window)new IntersectionObserver(es=>{visible=es[0].isIntersecting;run()},{threshold:.25}).observe(root);else{visible=true;run()}
document.addEventListener("visibilitychange",run);show(0);run();
})();
</script></body>''')

p.write_text(s)
(dist/"index.html").write_text(s)
