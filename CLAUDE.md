# Objectif emploi : guide pour modifier l'appli

Appli web de recherche d'emploi, en français, pensée d'abord pour le téléphone.
Site statique publié par GitHub Pages depuis la branche `main` ; données dans Supabase ;
deux tâches planifiées Claude (« Recherche » et « Suivi ») remplissent la base.
La personne qui s'en sert n'est pas développeuse : explique simplement ce que tu changes,
montre le résultat (captures) et demande son accord avant les gros changements.

## Fichiers

- `index.html` : charge les scripts. Chaque fichier modifié prend un nouveau `?v=` ici.
- `js/config.js` : adresse de la base Supabase et clé publique (pas secrètes).
- `js/store.js` : couche de données (lecture de toute la table, mises à jour en direct,
  copie locale pour lire sans réseau). `STORE.db.doc(path)` / `collection(nom)`.
- `js/app.js` : toute l'appli, dans un seul bloc `{ … }`. Repères par commentaires
  `/* ============ NOM ============ */` : ACCUEIL, OPPORTUNITÉS, fiche offre, CANDIDATURES,
  RELANCES, ENTRETIENS, DOCUMENTS, EMPLOYEURS (carte Leaflet), MÉTIERS, BILANS, RÉGLAGE,
  AIDE, ZONES DE RECHERCHE, FORMULAIRE DE DÉPART, Démarrage. Une page = une fonction `vNom()`
  qui renvoie du HTML ; `render()` redessine tout ; les clics passent par des écouteurs
  globaux sur `data-*`. `patch(path, objet)` fusionne et enregistre, `save(path, objet)` remplace.
- `css/base.css` : styles de base compilés (ne pas réécrire à la main, seulement des
  remplacements ciblés). `css/extra.css` : styles propres à l'appli, à compléter en bas.
- `sw.js` : lecture sans réseau. À chaque nouveau `?v=`, mettre la même liste dans `SHELL`
  et changer le nom de `CACHE`.
- `manifest.webmanifest`, `pwa/`, `img/`, `fonts/`, `vendor/leaflet/` : installation sur
  l'écran d'accueil, icônes, illustrations, polices, carte.
- `kit-cv/` : générateur de CV et de lettres utilisé par la tâche Suivi (voir son LISEZMOI).
- `installation/` : installation, schéma de la base, consignes des deux tâches.
- `outils/banc/` : banc de test ; `outils/recolor.py` : changement de palette.

## Les données

Table `public.emploi_docs` (path, col, data jsonb). Collections : `offres`, `vues`
(écartées), `candidatures`, `relances`, `entretiens`, `employeurs`, `reponses` (mails de
recruteurs), `journal`, `bilans`, et `config/` : `profil` (identité, `regles` = critères
avec `zones` [{ville, cp, dep, lat, lon, trajetMax}], `parcours`, `depart`), `reglages`
(pause, notifs, `passages` = heures des tâches), `metiers` (familles et métiers),
`documents` (pièces, dossier Drive `dossierCandidaturesId`, `photoDriveId` = la photo du CV :
la personne t'envoie sa photo, tu la ranges dans son Drive et tu écris son id ici),
`etat` (dernier passage, sources).
Ce que fait la personne est marqué `par: "Moi"` ; Claude écrit `par: "Claude"`.

Les tâches planifiées lisent et écrivent ces mêmes champs : si tu ajoutes ou renommes
un champ qu'elles doivent connaître, mets aussi à jour leurs consignes (tâches planifiées
de son compte Claude, et `installation/tache-*.md` pour garder le modèle à jour).

## Règles de travail

1. Garde le style : tutoiement, phrases courtes, pas de tics d'écriture d'IA, pas de tiret
   cadratin dans les textes de l'appli. Boutons d'au moins 44 px de haut sur téléphone.
2. Teste avant de publier, sur une base fictive : `cd outils/banc && python3 t_depart.py 390`
   (formulaire de départ, crée la base fictive) puis `python3 t_appli.py 390`, et la même chose
   en 320 et 1280. Il faut Playwright (`pip install --break-system-packages playwright`) et
   Chrome ou Chromium. Ajoute tes propres vérifications au banc pour ce que tu changes,
   regarde les captures (`outils/banc/captures/`), et vérifie qu'il n'y a aucune erreur JavaScript.
3. Publie : commit en français qui dit ce qui change, push sur `main`. GitHub Pages met le
   site à jour en une à deux minutes. Dis à la personne de fermer puis rouvrir l'appli.
4. Ne mets jamais de données personnelles dans le dépôt : il est public. Elles vont dans la base.

## Couleurs

Titres `#0f3861`, boutons et liens `#4571a3`, fond `#f7f9fa`, texte `#393c40` (et leurs nuances
dans les deux CSS). Les couleurs des CV sont dans `PALETTE`, en haut de `kit-cv/gen.py`.
Pour changer toute la palette : `outils/recolor.py` (lire son en-tête), puis les images de
`img/` et `pwa/` (lignes d'une seule couleur, faciles à recolorer avec Pillow).
