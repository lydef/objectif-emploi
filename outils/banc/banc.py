"""Banc de test de l'appli générique : serveur local + Playwright (Chrome), base fictive en mémoire."""
import json, threading, http.server, functools, os, sys
from playwright.sync_api import sync_playwright
ICI = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(ICI, '..', '..')); PORT = 8765
MOCK = open(os.path.join(ICI, 'mock-supabase.js'), encoding='utf-8').read()
CHROME = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None
COMMUNES = {
 'bal': [('Balma','31130','31, Haute-Garonne, Occitanie',43.611,1.499)],
 'bor': [('Bordeaux','33000','33, Gironde, Nouvelle-Aquitaine',44.851,-0.588),('Bordères-sur-l\'Échez','65320','65, Hautes-Pyrénées, Occitanie',43.26,0.04)],
 'tou': [('Toulouse','31000','31, Haute-Garonne, Occitanie',43.604,1.444),('Tours','37000','37, Indre-et-Loire, Centre-Val de Loire',47.39,0.69)],
 'mon': [('Montpellier','34000','34, Hérault, Occitanie',43.61,3.87)],
}
def features(q):
    k = q.lower()[:3]
    return {'features': [{'properties': {'city': c, 'name': c, 'postcode': cp, 'context': ctx}, 'geometry': {'coordinates': [lon, lat]}} for c, cp, ctx, lat, lon in COMMUNES.get(k, [])]}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def serve():
    h = functools.partial(H, directory=ROOT)
    http.server.ThreadingHTTPServer(('127.0.0.1', PORT), h).serve_forever()
threading.Thread(target=serve, daemon=True).start()
def new_page(browser, w, h, seed=None, session=True, config=True, mobile=True):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile, locale='fr-FR', timezone_id='Europe/Paris', service_workers='block')
    page = ctx.new_page(); errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' and 'tile' not in m.text and 'ERR_' not in m.text else None)
    init = f"window.__SEED = {json.dumps(seed or {})}; window.__SESSION = {'true' if session else 'false'};"
    page.add_init_script(init)
    page.route('**/js/supabase-2.45.4.js', lambda r: r.fulfill(body=MOCK, content_type='application/javascript'))
    cfg = "window.EMPLOI_CONFIG = { supabaseUrl: 'https://abcdefghij.supabase.co', supabaseKey: 'sb_publishable_test', table: 'emploi_docs' };" if config else "window.EMPLOI_CONFIG = { supabaseUrl: '', supabaseKey: '' };"
    page.route('**/js/config.js*', lambda r: r.fulfill(body=cfg, content_type='application/javascript'))
    def adr(route):
        from urllib.parse import urlparse, parse_qs
        q = parse_qs(urlparse(route.request.url).query).get('q', [''])[0]
        route.fulfill(body=json.dumps(features(q)), content_type='application/json', headers={'access-control-allow-origin': '*'})
    page.route('https://api-adresse.data.gouv.fr/**', adr)
    page.route('https://*.tile.openstreetmap.org/**', lambda r: r.abort())
    return ctx, page, errors
URL = f'http://127.0.0.1:{PORT}/'
