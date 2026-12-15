"""Change la teinte de toute une famille de couleurs dans les fichiers donnés (en OKLCH,
luminosité gardée). Il a servi à passer l'appli d'origine (roses et prunes) en bleu nuit.

Usage : python3 outils/recolor.py css/base.css css/extra.css js/app.js index.html manifest.webmanifest
Pour une autre palette : changer HUE (teinte cible, 0 à 360 : 25 rouge, 70 or, 145 vert,
200 bleu-vert, 252 bleu nuit, 300 violet) et, dans classify(), la plage de teintes de départ
(aujourd'hui le bleu : remplacer la règle « rose » par 200 <= h < 285). Les couleurs à 8 chiffres
(#rrggbbaa) et les images (img/, pwa/) se traitent à part : voir l'historique du dépôt.
Vérifier ensuite l'appli avec le banc de test et des captures."""
import re, sys, math
def srgb2lin(c): c/=255; return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def lin2srgb(c):
    c = 12.92*c if c<=0.0031308 else 1.055*c**(1/2.4)-0.055
    return max(0,min(255,round(c*255)))
def to_oklch(r,g,b):
    r,g,b=srgb2lin(r),srgb2lin(g),srgb2lin(b)
    l=0.4122214708*r+0.5363325363*g+0.0514459929*b; m=0.2119034982*r+0.6806995451*g+0.1073969566*b; s=0.0883024619*r+0.2817188376*g+0.6299787005*b
    l,m,s=[math.copysign(abs(x)**(1/3),x) for x in (l,m,s)]
    L=0.2104542553*l+0.7936177850*m-0.0040720468*s; a=1.9779984951*l-2.4285922050*m+0.4505937099*s; bb=0.0259040371*l+0.7827717662*m-0.8086757660*s
    return L, math.hypot(a,bb), math.degrees(math.atan2(bb,a))%360
def from_oklch(L,C,h):
    a=C*math.cos(math.radians(h)); b=C*math.sin(math.radians(h))
    l=L+0.3963377774*a+0.2158037573*b; m=L-0.1055613458*a-0.0638541728*b; s=L-0.0894841775*a-1.2914855480*b
    l,m,s=l**3,m**3,s**3
    r=4.0767416621*l-3.3077115913*m+0.2309699292*s; g=-1.2684380046*l+2.6097574011*m-0.3413193965*s; b2=-0.0041960863*l-0.7034186147*m+1.7076147010*s
    return lin2srgb(r),lin2srgb(g),lin2srgb(b2)
def inside(rgb):  # garde la couleur dans le gamut en réduisant la saturation
    return rgb
HUE = 252
def classify(L,C,h):
    if C < 0.004: return 'gris'
    if (h >= 330 or h < 22) and C >= 0.02: return 'rose'
    if 22 <= h < 48 and C >= 0.08: return 'rouge'
    if 285 <= h < 330 and C >= 0.03: return 'violet'
    if 90 <= h < 200 and C >= 0.02: return 'vert'
    if 200 <= h < 285: return 'bleu'
    if 48 <= h < 90 and C >= 0.045: return 'or'
    return 'chaud'
def map_rgb(r,g,b):
    L,C,h = to_oklch(r,g,b); k = classify(L,C,h)
    if k == 'rose':
        C2 = min(C*1.05, 0.16)
    elif k == 'chaud' or (k == 'rouge' and False):
        C2 = min(C*0.55, 0.02)
    elif k == 'gris':
        C2 = C
    else:
        return (r,g,b), k
    # réduire la saturation jusqu'à rentrer dans le gamut
    for _ in range(40):
        a=C2*math.cos(math.radians(HUE)); bb=C2*math.sin(math.radians(HUE))
        l=L+0.3963377774*a+0.2158037573*bb; m=L-0.1055613458*a-0.0638541728*bb; s=L-0.0894841775*a-1.2914855480*bb
        l,m,s=l**3,m**3,s**3
        rr=4.0767416621*l-3.3077115913*m+0.2309699292*s; gg=-1.2684380046*l+2.6097574011*m-0.3413193965*s; b2=-0.0041960863*l-0.7034186147*m+1.7076147010*s
        if all(-0.0005<=x<=1.0005 for x in (rr,gg,b2)): break
        C2*=0.93
    return from_oklch(L,C2,HUE), k
def hx(t): return '#%02x%02x%02x'%t
def conv_hex(s):
    s0=s; s=s[1:]
    if len(s)==3: s=''.join(c*2 for c in s)
    r,g,b=int(s[0:2],16),int(s[2:4],16),int(s[4:6],16)
    n,k=map_rgb(r,g,b)
    return hx(n), k
PAT = re.compile(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b(?![0-9a-fA-F])|rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)')
def conv_text(t, stats=None):
    def rep(m):
        if m.group(0).startswith('#'):
            n,k = conv_hex(m.group(0))
            if stats is not None: stats.setdefault(k,set()).add((m.group(0).lower(),n))
            return n if n.lower()!=m.group(0).lower() and k!='gris' or k in ('rose','chaud') else m.group(0)
        r,g,b,a = (int(m.group(i)) for i in (1,2,3)) + (m.group(4),) if False else (int(m.group(1)),int(m.group(2)),int(m.group(3)),m.group(4))
        (nr,ng,nb),k = map_rgb(r,g,b)
        return f'rgba({nr},{ng},{nb},{a})'
    return PAT.sub(rep, t)
if __name__ == '__main__':
    stats={}
    for f in sys.argv[1:]:
        t=open(f,encoding='utf-8').read(); n=conv_text(t,stats); open(f,'w',encoding='utf-8').write(n)
    for k,v in stats.items():
        print(k, len(v), sorted(v)[:8])
