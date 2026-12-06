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


# Legal pages: preview drafts until business details and policies are confirmed.
from html import escape
legal = {
"impressum": ("Impressum", """<h2>Angaben gemäß § 5 DDG</h2><p>ÓRAH Hair Boutique<br>Inhaberin: Deborah Topp<br>Friseurmeisterin<br>[Straße und Hausnummer ergänzen]<br>[Postleitzahl] Erwitte, Deutschland</p><h2>Kontakt</h2><p>Telefon: +49 173 1829452 (Kontakt über WhatsApp; Rufnummer bestätigen)<br>E-Mail: [Geschäftliche E-Mail ergänzen]</p><h2>Berufsrechtliche Angaben</h2><p>Berufsbezeichnung: Friseurmeisterin [Verleihungsstaat bestätigen]. Zuständige Handwerkskammer, gegebenenfalls Aufsichtsbehörde und Angaben zur Handwerksrolle: [ergänzen und prüfen]. Berufsrechtliche Grundlage: Handwerksordnung (<a href="https://www.gesetze-im-internet.de/hwo/">HwO</a>).</p><p>Umsatzsteuer-Identifikationsnummer bzw. Wirtschafts-Identifikationsnummer, soweit vorhanden: [prüfen und ergänzen]. Registerangaben, soweit einschlägig: [prüfen].</p><h2>Bildmaterial</h2><p>Ein Teil der Portfoliofotos wurde mit KI bearbeitet; als solche gekennzeichnete Kampagnenmotive sind KI-generiert.</p>"""),
"datenschutz": ("Datenschutzerklärung", """<h2>Verantwortliche</h2><p>Deborah Topp, ÓRAH Hair Boutique, [vollständige Anschrift und E-Mail ergänzen].</p><h2>Website und Hosting</h2><p>Die Website wird über Vercel bereitgestellt. Beim Abruf können IP-Adresse, Zeitpunkt, angeforderte Ressourcen, Browserinformationen und technische Protokolldaten verarbeitet werden. Zweck ist die Bereitstellung, Sicherheit und Fehleranalyse der Website; Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO. Empfänger ist der Hostingdienstleister sowie dessen eingesetzte Dienstleister. Informationen: <a href="https://vercel.com/legal/privacy-notice">Vercel Privacy Notice</a>. [Vertragspartner, Auftragsverarbeitung, Drittlandgarantien und Log-Aufbewahrung anhand der tatsächlichen Konfiguration ergänzen.]</p><h2>Kontakt und Termine</h2><p>Bei einer Anfrage verarbeiten wir die mitgeteilten Kontaktdaten, Nachrichten und Terminwünsche zur Bearbeitung und gegebenenfalls Vertragsdurchführung (Art. 6 Abs. 1 lit. b DSGVO), bei sonstigen Anfragen aufgrund unseres berechtigten Interesses an deren Beantwortung (lit. f). Daten werden gelöscht, sobald der Zweck entfällt, soweit keine gesetzlichen Aufbewahrungspflichten oder berechtigten Gründe zur weiteren Speicherung bestehen.</p><h2>WhatsApp</h2><p>Die Website verlinkt auf WhatsApp. Beim Anklicken wird eine Verbindung zum externen Dienst hergestellt; dabei gelten dessen Datenschutzbestimmungen. Bei Kontaktaufnahme werden unter anderem Rufnummer, Nachrichten und gegebenenfalls Profildaten verarbeitet. Eine Kontaktaufnahme über WhatsApp ist freiwillig; alternativ steht die geschäftliche E-Mail zur Verfügung. Informationen: <a href="https://www.whatsapp.com/legal/privacy-policy-eea">WhatsApp Datenschutzrichtlinie</a>. [Tatsächliche WhatsApp-Business-Konfiguration, Empfänger und mögliche Drittlandübermittlungen prüfen.]</p><h2>Cookies und externe Dienste</h2><p>[Vor Freigabe prüfen, ob Cookies, Analysedienste, externe Schriftarten oder sonstige Dienste eingesetzt werden; gegebenenfalls Angaben und Einwilligungsmechanismus ergänzen.]</p><h2>Deine Rechte</h2><p>Du hast nach Maßgabe der DSGVO Rechte auf Auskunft, Berichtigung, Löschung, Einschränkung, Datenübertragbarkeit und Widerspruch. Eine erteilte Einwilligung kannst du jederzeit mit Wirkung für die Zukunft widerrufen. Du kannst dich bei einer Datenschutzaufsichtsbehörde beschweren, beispielsweise der <a href="https://www.ldi.nrw.de/">LDI Nordrhein-Westfalen</a>. Bei Verarbeitung auf Grundlage berechtigter Interessen kannst du aus Gründen deiner besonderen Situation Widerspruch einlegen; gegen Direktwerbung jederzeit.</p>"""),
"agb": ("AGB & Terminbedingungen", """<h2>1. Geltungsbereich und Termine</h2><p>Diese Bedingungen gelten für vereinbarte Friseur- und Stylingleistungen von ÓRAH Hair Boutique, Deborah Topp. Eine Terminanfrage ist noch keine verbindliche Buchung. Ein Termin kommt durch übereinstimmende Bestätigung zustande, sofern nichts anderes vereinbart wird.</p><h2>2. Beratung und Preise</h2><p>Der Leistungsumfang und der Preis werden vor Beginn der Behandlung abgestimmt. Bei Extensions, Farbkorrekturen und Brautstyling kann ein individuelles Angebot erforderlich sein. Kostenpflichtige Zusatzleistungen werden vor ihrer Ausführung vereinbart.</p><h2>3. Absagen und Verspätungen</h2><p>Bitte sage einen Termin möglichst mindestens 48 Stunden im Voraus ab, wenn du ihn nicht wahrnehmen kannst. Bei Verspätung stimmen wir gemeinsam ab, ob die Behandlung noch vollständig durchgeführt werden kann oder ein Ersatztermin sinnvoll ist. Gesetzliche Ansprüche bei schuldhafter Pflichtverletzung oder Annahmeverzug bleiben unberührt. Ersparte Aufwendungen und anderweitige Auslastung werden nach den gesetzlichen Vorschriften berücksichtigt. Eine pauschale Ausfallgebühr wird durch diese Bedingungen nicht vereinbart.</p><h2>4. Extensions und Brautstyling</h2><p>Materialbestellungen, Anzahlungen, besondere Leistungen und gegebenenfalls Anfahrtskosten werden vorab individuell vereinbart. Bitte informiere uns vor der Behandlung über relevante Unverträglichkeiten, frühere chemische Behandlungen und Besonderheiten deines Haares. Pflegehinweise werden im Rahmen der Beratung besprochen. Gesetzliche Mängelrechte bleiben unberührt.</p><h2>5. Zahlung und Beanstandungen</h2><p>Soweit nichts anderes vereinbart ist, ist die Vergütung nach Erbringung der Leistung fällig. Bitte teile uns Beanstandungen möglichst zeitnah mit, damit wir eine Lösung finden können. Gesetzliche Ansprüche, Fristen und Haftungsregelungen werden dadurch nicht eingeschränkt.</p><h2>6. Fernabsatz und Widerruf</h2><p>Gesetzliche Verbraucher- und Widerrufsrechte bleiben unberührt. Soweit ein Fernabsatzvertrag mit Widerrufsrecht zustande kommt, werden die gesetzlich erforderlichen Informationen einschließlich Widerrufsbelehrung und Musterformular rechtzeitig vor Vertragsschluss gesondert bereitgestellt.</p>""")
}
links='<nav aria-label="Rechtliche Informationen" class="legal-links"><a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz</a><a href="/agb/">AGB &amp; Terminbedingungen</a></nav>'
s=s.replace('</footer>',links+'</footer>',1)
if links not in s:
    s=s.replace('</main>','</main>'+links,1)
if links not in s:
    raise RuntimeError("Legal navigation anchor missing")
s=s.replace('</head>','<style>.legal-links{display:flex;flex-wrap:wrap;gap:12px 24px;justify-content:center;padding:20px 12px 24px;font-size:13px}.legal-links a{color:inherit;text-decoration:underline;text-underline-offset:4px}</style></head>',1)
for slug,(title,body) in legal.items():
    folder=dist/slug
    folder.mkdir(parents=True,exist_ok=True)
    (folder/"index.html").write_text(f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{escape(title)} | ÓRAH</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#f8f6f0;color:#302820;font:16px/1.7 Arial,sans-serif}}main{{max-width:780px;margin:auto;padding:40px 24px 70px;overflow-wrap:anywhere}}h1,h2,.brand{{font-family:Georgia,serif;font-weight:400}}h1{{font-size:clamp(36px,7vw,64px);line-height:1.15}}h2{{font-size:24px;margin-top:32px}}a{{color:inherit}}.brand{{letter-spacing:.18em;font-size:30px;text-decoration:none}}.draft{{border:1px solid #c9b9a5;padding:12px;font-size:14px}}.legal-links{{display:flex;flex-wrap:wrap;gap:16px;font-size:13px;margin-top:40px}}</style></head><body><main><a class="brand" href="/">ÓRAH</a><h1>{escape(title)}</h1><p class="draft">Entwurf zur Freigabe – noch nicht für den regulären Geschäftsbetrieb bestimmt.</p>{body}<p><a href="/">Zurück zur Website</a></p>{links}</main></body></html>""",encoding="utf-8")

p.write_text(s)
(dist/"index.html").write_text(s)
