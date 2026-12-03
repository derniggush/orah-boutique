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
clean={"p5","p66","p56","p57","p20","p13","p73","n7","n6","p34"}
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

p.write_text(s)
(dist/"index.html").write_text(s)
