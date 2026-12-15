import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from banc import *
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
OUT = os.path.join(ICI, 'captures', str(W)); os.makedirs(OUT, exist_ok=True)
seed = json.load(open(os.path.join(ICI, 'db_apres_depart.json')))
seed.update({
 'employeurs/EMP-entrepot-sud': {'nom': 'Entrepôt Sud', 'commune': 'Toulouse', 'secteur': 'Logistique', 'surveille': True},
 'employeurs/EMP-transports-gironde': {'nom': 'Transports de Gironde', 'commune': 'Bordeaux', 'secteur': 'Transport'},
 'offres/OPP-HW-1': {'poste': 'Préparateur de commandes H/F', 'employeur': 'Entrepôt Sud', 'employeurId': 'EMP-entrepot-sud', 'commune': 'Toulouse', 'url': 'https://www.hellowork.com/fr-fr/emplois/1.html', 'site': 'HelloWork', 'trouvePar': 'Claude', 'type': 'offre', 'ajouteeLe': '2026-12-15', 'statut': 'compatible', 'nouveau': True, 'score': {'total': 78}, 'criteres': [{'nom': 'Salaire', 'etat': 'verifier', 'detail': '1 650 € net'}], 'docs': {'cvId': '1AbCdEfGhIjKlMnOpQrStUvWxYz012345', 'cvDrive': 'https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/view', 'lettreId': '1ZyXwVuTsRqPoNmLkJiHgFeDcBa987654', 'lettreDrive': 'https://drive.google.com/file/d/1ZyXwVuTsRqPoNmLkJiHgFeDcBa987654/view', 'modele': 'v1', 'faitLe': '2026-12-15'}, 'famille': 'Mes postes visés', 'historique': [{'date': '2026-12-15', 'ev': 'Offre repérée', 'par': 'Claude'}]},
 'config/reglages': {'objectifSemaine': 10, 'passages': {'recherche': ['9:00', '17:00'], 'suivi': ['9:30', '17:30']}},
})
checks = []
def ok(c, msg): checks.append((bool(c), msg)); print(('OK  ' if c else 'ÉCHEC ') + msg)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
    mob = W < 500
    ctx, page, errors = new_page(b, W, 844 if mob else 900, seed=seed, mobile=mob)
    page.goto(URL + '#accueil'); page.wait_for_timeout(1500)
    ok(not page.is_visible('.x-dep'), 'pas de formulaire de départ quand il est déjà rempli')
    ok('Bonjour Thomas' in page.inner_text('#root'), 'accueil : prénom')
    page.screenshot(path=f'{OUT}/20_accueil.png')
    for pg in ['opportunites', 'candidatures', 'relances', 'entretiens', 'documents', 'employeurs', 'metiers', 'bilans', 'reglage', 'aide']:
        page.evaluate(f"location.hash = '#{pg}'"); page.wait_for_timeout(700)
        t = page.inner_text('#root')
        ok(len(t) > 50 and not any(x in t for x in ['Balma (31', 'Elisa', 'Eli ', 'undefined', 'NaN']), f'page {pg} sans trace d’Elisa ni erreur d’affichage')
        page.screenshot(path=f'{OUT}/21_{pg}.png')
    # Aide : heures et adresse du partage
    page.evaluate("location.hash = '#aide'"); page.wait_for_timeout(400)
    page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    t = page.inner_text('#root'); ok('9 h et 17 h' in t and '127.0.0.1' in t and 'ChatGPT' not in t, 'aide : heures réglées, adresse du site, pas de ChatGPT')
    # Opportunités : nom des fichiers
    page.evaluate("location.hash = '#opportunites'"); page.wait_for_timeout(500)
    page.click('article.x-ocard >> nth=0'); page.wait_for_timeout(600)
    ok('CV_Thomas_Martin' in page.inner_html('body'), 'fiche : fichiers au nom de Thomas')
    ok('Voir le trajet depuis Balma' in page.inner_text('body'), 'fiche : trajet depuis la ville de départ')
    page.screenshot(path=f'{OUT}/22_fiche.png'); page.keyboard.press('Escape'); page.wait_for_timeout(300)
    # Employeurs : carte avec deux zones
    page.evaluate("location.hash = '#employeurs'"); page.wait_for_timeout(500)
    page.click('[data-eview=carte]'); page.wait_for_timeout(2500)
    if page.locator('#x-map').count():
        ok(page.locator('#x-map path.leaflet-interactive').count() >= 2, 'carte : un cercle par ville')
        ok('Balma (30 min) et Bordeaux (20 min)' in page.inner_text('.x-map-wrap'), 'carte : légende des zones')
        page.screenshot(path=f'{OUT}/23_carte.png', full_page=True)
    else: ok(False, 'carte introuvable')
    # Réglage
    page.evaluate("location.hash = '#reglage'"); page.wait_for_timeout(500)
    t = page.inner_text('#root'); ok('Balma (30 min) et Bordeaux (20 min) · 1700 € net' in t, 'réglage : résumé des critères'); ok('Classeur de ChatGPT' not in t, 'réglage : pas de classeur ChatGPT')
    page.click('[data-rsub=horaires]'); page.wait_for_timeout(300); t = page.inner_text('#root'); ok('9 h et 17 h' in t and '9 h 30 et 17 h 30' in t and 'ChatGPT' not in t, 'horaires lus dans les réglages')
    page.screenshot(path=f'{OUT}/24_horaires.png')
    page.click('[data-rsub=""] >> nth=0'); page.wait_for_timeout(300)
    page.click('[data-rsub=criteres]'); page.wait_for_timeout(400)
    ok(page.locator('#f-regles [data-zone]').count() == 2, 'critères : 2 villes')
    page.click('#f-regles [data-zadd]'); page.fill('#f-regles [data-zone="2"] [data-zf=ville]', 'Tou'); page.wait_for_selector('#f-regles [data-zone="2"] [data-zpick]'); page.click('#f-regles [data-zone="2"] [data-zpick] >> nth=0')
    page.evaluate("window.__DB.set('journal/x1', {date: new Date().toISOString(), par: 'Claude', type: 'recherche', texte: 'test'})")
    page.evaluate("STORE.loadAll()"); page.wait_for_timeout(600)
    ok(page.locator('#f-regles [data-zone]').count() == 3, 'ville en cours d’ajout gardée pendant un rafraîchissement')
    page.screenshot(path=f'{OUT}/25_criteres.png', full_page=True)
    page.click('#f-regles [type=submit]'); page.wait_for_timeout(800)
    R = page.evaluate("window.__DB.get('config/profil').regles")
    ok([z['ville'] for z in R['zones']] == ['Balma', 'Bordeaux', 'Toulouse'] and R['zones'][2]['cp'] == '31000', 'critères : 3 villes enregistrées')
    # Profil
    page.click('[data-rsub=""] >> nth=0'); page.wait_for_timeout(300); page.click('[data-rsub=profil]'); page.wait_for_timeout(300)
    ok(page.input_value('#pr-prenom') == 'Thomas' and page.is_visible('#pr-pv'), 'profil : prénom et préavis')
    page.select_option('#pr-dm', 'immediate'); ok(not page.is_visible('#pr-pv'), 'profil : préavis masqué si tout de suite')
    page.click('#f-profil [type=submit]'); page.wait_for_timeout(500)
    ok(page.evaluate("window.__DB.get('config/profil').disponibilite.mode") == 'immediate', 'profil : disponibilité enregistrée')
    page.screenshot(path=f'{OUT}/26_profil.png', full_page=True)
    # Revoir le formulaire de départ depuis Réglage
    page.click('[data-rsub=""] >> nth=0'); page.wait_for_timeout(300); page.click('[data-act=depart]'); page.wait_for_selector('.x-dep')
    ok('Tes réponses de départ' in page.inner_text('.x-dep'), 'formulaire revu depuis Réglage')
    page.screenshot(path=f'{OUT}/27_depart_reglage.png')
    page.click('[data-dnext]'); page.wait_for_selector('#d-prenom'); ok(page.input_value('#d-prenom') == 'Thomas', 'réponses reprises de la base')
    for _ in range(6): page.click('#dep-form [type=submit]'); page.wait_for_timeout(350)
    ok(page.is_visible('.x-dep-recap') and 'Enregistrer' in page.inner_text('#dep-form [type=submit]'), 'récapitulatif avec Enregistrer')
    ok('Balma (30 min), Bordeaux (20 min) et Toulouse (30 min)' in page.inner_text('.x-dep-recap'), 'récapitulatif : 3 villes')
    page.click('#dep-form [type=submit]'); page.wait_for_selector('.x-dep-done'); page.click('[data-dquit]'); page.wait_for_timeout(600)
    ok(page.locator('.settings-home, .x-set').count() > 0 or 'Réglage' in page.inner_text('#root'), 'retour à l’appli après enregistrement')
    # Déconnexion
    page.evaluate("location.hash = '#aide'"); page.wait_for_timeout(200); page.evaluate("location.hash = '#reglage'"); page.wait_for_timeout(400); page.click('[data-act=logout]'); page.wait_for_selector('#f-login')
    ok('Déconnexion faite' in page.inner_text('#root') and 'Entre nous' not in page.inner_text('#root'), 'déconnexion et écran de connexion générique')
    page.screenshot(path=f'{OUT}/28_connexion.png')
    ok(not errors, 'aucune erreur JavaScript' + ('' if not errors else ' : ' + ' | '.join(errors[:6])))
    ctx.close()
    # Appli pas encore reliée
    ctx, page, errors = new_page(b, W, 844 if mob else 900, config=False, mobile=mob)
    page.goto(URL); page.wait_for_timeout(800)
    ok('pas encore reliée' in page.inner_text('#root'), 'écran « appli pas encore reliée »'); page.screenshot(path=f'{OUT}/29_non_reliee.png')
    ok(not errors, 'aucune erreur JavaScript (non reliée)' + ('' if not errors else ' : ' + ' | '.join(errors[:4])))
    ctx.close(); b.close()
print(f"\n{sum(c for c, _ in checks)}/{len(checks)} vérifications réussies à {W} px")
