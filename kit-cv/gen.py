"""Génère le CV visuel, le CV ATS et la lettre de motivation, chacun sur une page A4.

Usage : python3 gen.py profil.json spec.json dossier_sortie

- profil.json : l'identité et le parcours, recopiés de config/profil (voir LISEZMOI.md).
- spec.json   : ce qui change pour chaque offre (titre, profil, compétences, puces, lettre).
Les polices sont lues dans ../fonts (le dossier fonts du dépôt). Une photo est
utilisée si photo.jpg est présent à côté de ce script ; sinon les initiales.
Les couleurs sont dans PALETTE, juste en dessous : change-les pour un autre style.
"""
import json, sys, os, html, re, unicodedata
from datetime import date
from weasyprint import HTML

BASE = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(os.path.dirname(BASE), 'fonts')
E = html.escape

PALETTE = dict(bg="#FBFCFD", side="#EAF0F6", txt="#33393F", dark="#173A5E", acc="#4571A3", chip="#DCE6F1", rule="#C5D3E3")
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']

FONTS = f"""
@font-face{{font-family:Lato;src:url(file://{FONTS_DIR}/Lato-Regular.ttf)}}
@font-face{{font-family:Lato;font-weight:bold;src:url(file://{FONTS_DIR}/Lato-Bold.ttf)}}
@font-face{{font-family:Lato;font-style:italic;src:url(file://{FONTS_DIR}/Lato-Italic.ttf)}}
@font-face{{font-family:Playfair;src:url(file://{FONTS_DIR}/PlayfairDisplay-Regular.ttf)}}
"""
ICONS = {
    "pin": '<path d="M12 21s-6-5.6-6-10a6 6 0 0 1 12 0c0 4.4-6 10-6 10z"/><circle cx="12" cy="11" r="2"/>',
    "tel": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "car": '<path d="M5 17h14v-5l-2-5H7l-2 5z"/><circle cx="8" cy="17" r="1.5"/><circle cx="16" cy="17" r="1.5"/>',
}
def icon(k, C):
    return f'<svg viewBox="0 0 24 24" width="9" height="9" fill="none" stroke="{C["acc"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[k]}</svg>'

def date_fr(d):
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"

def ascii_nom(t):
    t = unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9_-]+', '_', t).strip('_')

def lignes(t):
    return [x.strip(' -•*\t') for x in str(t or '').split('\n') if x.strip(' -•*\t')]

def identite(P):
    adr = P.get('adresse', '')
    m = re.search(r'\b(\d{5})\s+([^,\n]+)', adr)
    ville = f"{m.group(2).strip()} ({m.group(1)})" if m else (adr.split(',')[-1].strip() if adr else '')
    R = P.get('regles', {}) or {}
    permis = 'Permis B' if R.get('permis') == 'b' else ''
    if permis and R.get('vehicule') == 'oui': permis += ' · Véhiculé' + ('e' if P.get('genre') == 'f' else '')
    d = P.get('disponibilite', {}) or {}
    if d.get('mode') == 'date' and d.get('date'):
        y, mo, j = (int(x) for x in d['date'][:10].split('-'))
        dispo = f"Disponible à partir du {date_fr(date(y, mo, j))}"
    elif d.get('mode') == 'preavis':
        dispo = f"Disponible après un préavis de {d.get('preavis') or '1 mois'}"
    else:
        dispo = 'Disponible immédiatement'
    nom = f"{P.get('prenom', '').strip()} {P.get('nom', '').strip()}".strip()
    return dict(nom=nom, fichier=ascii_nom(nom.replace(' ', '_')) or 'Candidature', ville=ville, villeSeule=(m.group(2).strip() if m else ville),
                tel=P.get('tel', ''), mail=P.get('email', ''), permis=permis, dispo=dispo)

def exps(P, spec):
    postes = (P.get('parcours') or {}).get('postes') or []
    ordre = spec.get('ordreExp') or list(range(len(postes)))
    puces = spec.get('puces') or {}
    out = []
    for i in ordre:
        if i >= len(postes): continue
        x = postes[i]
        out.append(dict(poste=x.get('poste', ''), emp=x.get('employeur', ''), lieu=x.get('lieu', ''), dates=x.get('periode', ''),
                        puces=puces.get(str(i)) or lignes(x.get('missions'))[:4]))
    return out

def formations(P):
    return lignes((P.get('parcours') or {}).get('formation'))

def photo_html(ID, C, cls):
    p = os.path.join(BASE, 'photo.jpg')
    if os.path.exists(p):
        return f'<img class="{cls}" src="file://{p}">'
    ini = ''.join(w[0] for w in ID['nom'].split()[:2]).upper()
    return f'<div class="{cls} ini">{E(ini)}</div>'

def cv_visuel(P, spec, ID, C):
    comp = "".join(f"<li>{E(c)}</li>" for c in spec["competences"])
    info = "".join(f"<li>{E(c)}</li>" for c in (spec.get('informatique') or lignes((P.get('parcours') or {}).get('outils'))))
    form = "".join(f'<p class="f">{E(f)}</p>' for f in formations(P))
    qual = "".join(f'<span class="chip">{E(q)}</span>' for q in spec["qualites"])
    langues = (P.get('parcours') or {}).get('langues', '')
    xp = ""
    for e in exps(P, spec):
        li = "".join(f"<li>{E(p)}</li>" for p in e["puces"])
        xp += f'<div class="xp"><span class="dot"></span><h4>{E(e["poste"])}</h4><p class="emp"><b>{E(e["emp"])}</b>{" · " + E(e["lieu"]) if e["lieu"] else ""}</p><p class="dt">{E(e["dates"])}</p><ul>{li}</ul></div>'
    return f"""<html><head><meta charset="utf-8"><style>{FONTS}
@page{{size:A4;margin:0}}
body{{margin:0;font-family:Lato;color:{C['txt']};font-size:9pt;line-height:1.4;background:{C['bg']}}}
.side{{position:absolute;left:0;top:0;bottom:0;width:66mm;background:{C['side']};padding:9mm 8mm 0 8.5mm;box-sizing:border-box;height:297mm}}
.main{{margin-left:66mm;padding:10mm 11mm 0 10.5mm}}
.photo{{width:34mm;height:34mm;border-radius:50%;object-fit:cover;display:block;margin:0 auto 6mm;border:1.2mm solid #fff}}
.photo.ini{{background:{C['acc']};color:#fff;font-family:Playfair;font-size:22pt;text-align:center;line-height:34mm}}
h1{{font-family:Playfair;font-weight:normal;font-size:24pt;margin:0;line-height:1.1;color:{C['dark']}}}
.titre{{color:{C['dark']};font-weight:bold;font-size:10.5pt;letter-spacing:.3pt;margin:3mm 0 1mm;text-transform:uppercase}}
.sous{{font-size:8.6pt;margin:0 0 4mm;padding-bottom:3.5mm;border-bottom:.6pt solid {C['acc']}}}
h3{{font-family:Playfair;font-weight:normal;color:{C['dark']};font-size:11pt;margin:4mm 0 2mm;padding-bottom:1mm;border-bottom:.6pt solid {C['rule']}}}
.side h3{{margin-top:3.5mm}}
.side ul{{list-style:none;padding:0;margin:0}} .side li{{padding-left:2.6mm;position:relative;margin:.4mm 0}}
.side li:before{{content:'';position:absolute;left:0;top:1.6mm;width:1.1mm;height:1.1mm;border-radius:50%;background:{C['acc']}}}
.co p{{margin:.6mm 0}} .co svg{{vertical-align:-1px;margin-right:1.6mm}}
.f{{margin:0 0 1.5mm}} .chip{{display:inline-block;background:{C['chip']};border:.5pt solid {C['rule']};border-radius:3mm;padding:.4mm 2.2mm;margin:0 1mm 1.2mm 0;font-size:8pt}}
.tl{{border-left:.8pt solid {C['rule']};margin-left:1.4mm;padding-left:4.2mm}}
.xp{{position:relative;margin-bottom:4.2mm}} .dot{{position:absolute;left:-6.1mm;top:.6mm;width:2.4mm;height:2.4mm;border:.8pt solid {C['acc']};border-radius:50%;background:{C['bg']}}}
.xp h4{{margin:0;font-size:9.2pt}} .emp{{margin:.3mm 0 0;color:{C['dark']}}}
.dt{{margin:0 0 1mm;color:{C['acc']};font-style:italic;font-size:7.8pt}}
.xp ul{{margin:0;padding-left:3.5mm}} .xp li{{margin:.6mm 0;list-style:none;position:relative}}
.xp li:before{{content:'';position:absolute;left:-2.6mm;top:1.6mm;width:1.1mm;height:1.1mm;border-radius:50%;background:{C['acc']}}}
p{{margin:0}}
</style></head><body>
<div class="side">{photo_html(ID, C, 'photo')}
<h3>Coordonnées</h3><div class="co"><p>{icon('pin', C)}{E(ID['ville'])}</p><p>{icon('tel', C)}{E(ID['tel'])}</p><p>{icon('mail', C)}{E(ID['mail'])}</p>{f"<p>{icon('car', C)}{E(ID['permis'])}</p>" if ID['permis'] else ''}</div>
<h3>Compétences</h3><ul>{comp}</ul>
{f'<h3>Informatique et outils</h3><ul>{info}</ul>' if info else ''}
{f'<h3>Formations et diplômes</h3>{form}' if form else ''}
<h3>Qualités professionnelles</h3><div>{qual}</div>
{f'<h3>Langues</h3><p>{E(langues)}</p>' if langues else ''}
<h3>Disponibilité</h3><p>{E(ID['dispo'])}</p>
</div>
<div class="main"><h1>{E(ID['nom'])}</h1><p class="titre">{E(spec['titre'])}</p><p class="sous">{E(spec.get('sousTitre', ''))}</p>
<h3>Profil professionnel</h3><p>{E(spec['profil'])}</p>
<h3>Expériences professionnelles</h3><div class="tl">{xp}</div></div>
</body></html>"""

def cv_ats(P, spec, ID, C):
    xp = ""
    for e in exps(P, spec):
        li = "".join(f"<li>{E(p)}</li>" for p in e["puces"])
        xp += f'<div class="xp"><h4>{E(e["poste"])}</h4><p class="emp"><b>{E(e["emp"])}</b>{" · " + E(e["lieu"]) if e["lieu"] else ""}</p><p class="dt">{E(e["dates"])}</p><ul>{li}</ul></div>'
    info = spec.get('informatique') or lignes((P.get('parcours') or {}).get('outils'))
    form = "".join(f'<p>{E(f)}</p>' for f in formations(P))
    langues = (P.get('parcours') or {}).get('langues', '')
    return f"""<html><head><meta charset="utf-8"><style>{FONTS}
@page{{size:A4;margin:0}}
body{{margin:0;font-family:Lato;color:{C['txt']};font-size:8.6pt;line-height:1.36;background:{C['bg']};border-top:2.2mm solid {C['acc']}}}
.wrap{{padding:8mm 14mm 0}}
h1{{font-family:Playfair;font-weight:normal;font-size:24pt;margin:0;line-height:1.1;color:{C['dark']}}}
.titre{{color:{C['dark']};font-weight:bold;font-size:10.5pt;margin:1.5mm 0 .5mm;text-transform:uppercase}}
.hd p{{margin:.4mm 0}}
h3{{font-family:Playfair;font-weight:normal;color:{C['dark']};font-size:11pt;margin:3.5mm 0 1.8mm;padding-bottom:.8mm;border-bottom:.6pt solid {C['rule']}}}
.xp{{margin-bottom:2.2mm}} .xp h4{{margin:0;font-size:9pt}} .emp{{margin:0;color:{C['dark']}}}
.dt{{margin:0 0 .6mm;color:{C['acc']};font-style:italic;font-size:7.8pt}}
ul{{margin:0;padding-left:3.5mm}} li{{list-style:none;position:relative;margin:.3mm 0}}
li:before{{content:'';position:absolute;left:-2.6mm;top:1.6mm;width:1.1mm;height:1.1mm;border-radius:50%;background:{C['acc']}}}
p{{margin:0}} .f p{{margin:.4mm 0}}
</style></head><body><div class="wrap">
<div class="hd"><h1>{E(ID['nom'])}</h1><p class="titre">{E(spec['titre'])}</p><p>{E(spec.get('sousTitre', ''))}</p>
<p>{' · '.join(E(x) for x in [ID['ville'], ID['permis'], ID['tel'], ID['mail']] if x)}</p><p>{E(ID['dispo'])}</p></div>
<h3>Profil professionnel</h3><p>{E(spec['profil'])}</p>
<h3>Expériences professionnelles</h3>{xp}
<h3>Compétences professionnelles</h3><p>{' · '.join(E(c) for c in spec['competences'])}</p>
{f"<h3>Informatique et outils</h3><p>{' · '.join(E(c) for c in info)}</p>" if info else ''}
{f'<h3>Formations et diplômes</h3><div class="f">{form}</div>' if form else ''}
<h3>Qualités professionnelles</h3><p>{E(', '.join(spec['qualites']))}</p>
{f'<h3>Langues</h3><p>{E(langues)}</p>' if langues else ''}
</div></body></html>"""

def lettre(P, spec, ID, C):
    L = spec["lettre"]
    dest = [f"<b>{E(L['etablissement'])}</b>"] + [E(x) for x in L.get("destinataire", [])]
    paras = "".join(f"<p>{E(p)}</p>" for p in L["paragraphes"])
    return f"""<html><head><meta charset="utf-8"><style>{FONTS}
@page{{size:A4;margin:0}}
body{{margin:0;font-family:Lato;color:{C['txt']};font-size:10pt;line-height:1.62;background:{C['bg']}}}
.wrap{{padding:15mm 18mm 0 18mm}}
.top{{display:flex;justify-content:space-between;align-items:center;padding-bottom:4.5mm;border-bottom:.7pt solid {C['acc']}}}
h1{{font-family:Playfair;font-weight:normal;font-size:24pt;margin:0;color:{C['dark']}}}
.co{{text-align:right;font-size:8.4pt;line-height:1.45}}
.dest{{margin:4mm 0 0 auto;width:88mm;background:{C['side']};padding:3mm 3.5mm;text-align:right;font-size:8.4pt;line-height:1.55}}
.date{{text-align:right;color:{C['dark']};font-size:8.4pt;margin:3.5mm 0 4mm}}
.obj{{font-family:Playfair;color:{C['acc']};font-size:11pt;padding-bottom:1.6mm;border-bottom:.7pt solid {C['acc']};margin:0 0 4mm}}
p{{margin:0 0 3.6mm;text-align:justify}}
.sig{{font-family:Playfair;color:{C['acc']};font-size:16pt;text-align:right;margin-top:1mm}}
</style></head><body><div class="wrap">
<div class="top"><h1>{E(ID['nom'])}</h1><div class="co">{'<br>'.join(E(x) for x in [ID['ville'], ID['tel'], ID['mail']] if x)}</div></div>
<div class="dest">{'<br>'.join(dest)}</div>
<div class="date">{E(ID['villeSeule'])}, le {E(L.get('date') or date_fr(date.today()))}</div>
<div class="obj">Objet : {E(L['objet'])}</div>
<p>{E(L.get('appel', 'Madame, Monsieur,'))}</p>{paras}
<p>Je vous prie d’agréer, {E(L.get('formule', 'Madame, Monsieur'))}, l’expression de mes salutations distinguées.</p>
<div class="sig">{E(ID['nom'])}</div>
</div></body></html>"""

def build(P, spec, out):
    os.makedirs(out, exist_ok=True)
    C, ID = PALETTE, identite(P)
    res = {}
    for nom, fn in ((f"CV_{ID['fichier']}.pdf", cv_visuel), (f"CV_{ID['fichier']}_ATS.pdf", cv_ats), (f"Lettre_de_motivation_{ID['fichier']}.pdf", lettre)):
        doc = HTML(string=fn(P, spec, ID, C)).render()
        doc.write_pdf(os.path.join(out, nom))
        res[nom] = len(doc.pages)
    res["mots_lettre"] = len(" ".join(spec["lettre"]["paragraphes"]).split()) + 20
    def walk(v):
        if isinstance(v, str): return [v]
        if isinstance(v, dict): return [x for i in v.values() for x in walk(i)]
        if isinstance(v, list): return [x for i in v for x in walk(i)]
        return []
    res["crochets"] = any(re.search(r"[\[\]]", t) for t in walk(spec))
    return res

if __name__ == "__main__":
    P = json.load(open(sys.argv[1], encoding='utf-8'))
    spec = json.load(open(sys.argv[2], encoding='utf-8'))
    print(json.dumps(build(P, spec, sys.argv[3]), ensure_ascii=False))
