# Installer l'appli Objectif emploi (consignes pour Claude)

Tu installes, pour la personne qui te parle, une appli web de recherche d'emploi :
un site statique sur GitHub Pages, une base Supabase, et deux tâches planifiées
(« Recherche » puis « Suivi ») qui cherchent les offres, préparent CV et lettres,
lisent Gmail et préparent les relances. La personne garde toujours la main :
rien n'est envoyé sans elle.

Le modèle est dans la branche `modele` du dépôt public `eliera9/emploi-balma`.
Ne touche jamais à ce dépôt-là : tout se fait dans le dépôt de la personne.

Parle simplement, en français, en la tutoyant. Elle n'est pas forcément à l'aise
avec la technique : pour chaque geste qu'elle doit faire elle-même, donne le lien
exact et les boutons à toucher, un geste à la fois, et attends sa réponse.

## Ce qu'il faut avant de commencer

- Un compte Claude payant (les tâches planifiées en ont besoin).
- Les connecteurs branchés dans Claude : Gmail, Google Drive, Supabase, GitHub.
  Indeed et Firecrawl sont un plus, pas une obligation.
- Un compte GitHub avec un dépôt vide et public (nom conseillé : `objectif-emploi`).
- Un compte Supabase (gratuit).

Vérifie avec ToolSearch que les outils Supabase (list_organizations, create_project,
apply_migration, execute_sql, get_project_url, get_publishable_keys), Gmail, Google Drive
et le rattachement de dépôt GitHub (add_repo) sont là. S'il en manque, dis lequel brancher
et attends.

## Étape 1 : le code dans son dépôt GitHub

1. Demande le dépôt vide (`propriétaire/nom`) s'il n'est pas donné. Rattache-le avec
   add_repo (accès push) et clone-le.
2. Dans ce clone : `git fetch https://github.com/eliera9/emploi-balma modele`,
   puis `git checkout -B main FETCH_HEAD` et `git push -u origin main`.
   Si le push est refusé, copie les fichiers de FETCH_HEAD dans un commit neuf
   (`git checkout --orphan neuf`, `git add -A`, commit, `git push -u origin neuf:main`).
3. Lis `CLAUDE.md` à la racine : c'est le guide pour modifier l'appli plus tard.

## Étape 2 : la base Supabase

1. list_organizations. Aucune organisation : demande à la personne d'en créer une sur
   https://supabase.com/dashboard (bouton « New organization », plan Free), puis recommence.
2. Coût : si create_project demande une confirmation de coût, utilise get_cost (type project)
   puis confirm_cost ; le plan Free coûte 0. Si le compte a déjà 2 projets gratuits actifs
   (le maximum en gratuit), dis-le et demande quoi faire.
3. create_project : nom « Objectif emploi », région `eu-west-3` (Paris).
   Attends que get_project indique ACTIVE_HEALTHY (vérifie toutes les 30 secondes).
4. apply_migration avec tout le contenu de `installation/schema.sql`.
5. Demande l'adresse mail avec laquelle la personne se connectera à l'appli, puis :
   `insert into public.emploi_acces (email) values ('<adresse>');`
6. get_project_url et get_publishable_keys : écris l'adresse et la clé publique
   (publishable, celle qui commence par `sb_publishable_`, sinon la clé anon) dans
   `js/config.js`, change `?v=` de config.js dans `index.html` et `sw.js`, commit
   « Relie l'appli à sa base », push.
7. get_advisors (security) : corrige ce qui concerne la table emploi_docs, s'il y a quelque chose.

## Étape 3 : ce que la personne fait elle-même (3 gestes)

Donne-lui ces liens, un par un :

1. Son mot de passe de l'appli :
   https://supabase.com/dashboard/project/<ref>/auth/users → « Add user » →
   « Create new user » → l'adresse mail de l'étape 2.5, un mot de passe,
   « Auto Confirm User » coché → « Create user ».
2. L'adresse du site pour les mails de mot de passe oublié :
   https://supabase.com/dashboard/project/<ref>/auth/url-configuration →
   « Site URL » = l'adresse de l'appli (point 3 ci-dessous) → « Save » ; puis dans
   « Redirect URLs », « Add URL » avec la même adresse → « Save URLs ».
3. La mise en ligne du site :
   https://github.com/<propriétaire>/<nom>/settings/pages → « Source » :
   « Deploy from a branch » → branche `main`, dossier `/ (root)` → « Save ».
   L'adresse de l'appli sera `https://<propriétaire en minuscules>.github.io/<nom>/`.
   Vérifie avec WebFetch au bout de 2 minutes qu'elle répond.

## Étape 4 : Google Drive et réglages

1. Google Drive : crée un dossier « Objectif emploi – Candidatures » (create_file avec
   le type dossier). Garde son identifiant.
2. Écris dans la base (requête unique, insert … on conflict (path) do update) :
   - `config/documents` : `{"dossierCandidaturesId": "<id du dossier>", "pieces": []}`
   - `config/reglages` : `{"objectifSemaine": 10, "notifs": {"offres": true, "reponses": true, "relances": true, "entretiens": true}, "passages": {"recherche": [...], "suivi": [...]}}`
     avec les heures choisies à l'étape 5, au format "H:MM".
   N'écris pas `config/profil` : c'est le formulaire de départ de l'appli qui le remplit.

## Étape 5 : les deux tâches planifiées

1. Lis `installation/tache-recherche.md` et `installation/tache-suivi.md`. Remplace
   `{{PRENOM}}`, `{{URL_APPLI}}`, `{{DEPOT}}` (propriétaire/nom) et `{{PROJECT_ID}}`
   (référence du projet Supabase) par les vraies valeurs. Le texte obtenu est la consigne
   complète de chaque tâche : ne le résume pas.
2. Heures : du lundi au vendredi, heure de Paris. Sur un abonnement Pro, garde deux passages
   par jour, sinon la limite d'utilisation est vite atteinte : Recherche vers 8 h 45 et 16 h 45,
   Suivi 30 minutes après chacune (mets des minutes qui ne tombent pas pile sur l'heure).
   Sur Max, trois passages par jour sont possibles. Demande à la personne si elle veut
   d'autres heures.
3. Crée les deux tâches planifiées avec l'outil de tâches planifiées de cette session
   (cherche-le avec ToolSearch), avec les connecteurs Supabase, Gmail et Google Drive
   (et Indeed, Firecrawl s'ils sont branchés), notification sur téléphone activée.
   Nomme-les « Objectif emploi – Recherche » et « Objectif emploi – Suivi ».
4. Reporte les heures dans `config/reglages.passages` : l'appli les affiche.

## Étape 6 : la fin

1. Dis à la personne d'ouvrir l'appli sur son téléphone, de se connecter, puis de
   l'ajouter à l'écran d'accueil (iPhone : Safari, bouton Partager, « Sur l'écran
   d'accueil » ; Android : Chrome, menu, « Ajouter à l'écran d'accueil »).
2. À la première connexion, l'appli ouvre le formulaire de départ (coordonnées, villes,
   postes visés, conditions, parcours, disponibilité). Quand il est rempli, la première
   Recherche organise ses métiers et commence à chercher. Propose de lancer la tâche Recherche
   une fois tout de suite plutôt que d'attendre l'heure prévue.
3. Une fois les postes visés connus, aide-la à créer ses alertes e-mail (France Travail,
   HelloWork, Indeed, LinkedIn, Welcome to the Jungle…) avec ses postes et ses villes :
   ce sont les offres les plus fraîches que la Recherche lit.
4. Pour son CV : propose de le refaire ensemble d'après son parcours, et de changer le
   style dans `kit-cv/gen.py` si elle veut (voir `kit-cv/LISEZMOI.md`).
5. Récapitule en quelques lignes : adresse de l'appli, heures des passages, ce qui reste
   à faire de son côté.

Interdits : envoyer un mail, postuler, partager ses données, toucher au dépôt
`eliera9/emploi-balma`, mettre ses coordonnées dans le dépôt GitHub (public).
