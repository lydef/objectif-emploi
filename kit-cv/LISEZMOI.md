# Kit CV et lettres (pour les passages de Claude)

Ce dossier sert à la tâche « Suivi » : elle fabrique, pour chaque offre, un CV visuel,
un CV ATS (lisible par les logiciels de tri) et une lettre de motivation, en PDF d'une page.

## Préparer (une fois par passage)

1. Le dépôt est cloné dans un dossier vide : `git clone --depth 1 https://github.com/<dépôt> appli`.
   Le kit est dans `appli/kit-cv/`, les polices dans `appli/fonts/` (rien à télécharger).
2. `pip install --break-system-packages weasyprint`
3. Photo facultative : si `config/documents.photoDriveId` existe, télécharger le fichier
   avec Google Drive (download_file_content) et l'enregistrer en `appli/kit-cv/photo.jpg`.
   Sans photo, le CV affiche les initiales.

## profil.json

Recopier depuis la base `config/profil` : `prenom`, `nom`, `genre`, `tel`, `email`, `adresse`,
`regles` (seulement `permis` et `vehicule` servent), `disponibilite`, `parcours`
(`postes` [{poste, employeur, lieu, periode, missions}], `formation`, `langues`, `outils`).
Un simple `select data from public.emploi_docs where path = 'config/profil'` suffit : écrire
l'objet `data` tel quel dans profil.json.

## spec.json (une par offre)

Sur le modèle de `exemple_spec.json` :

- `titre` (intitulé du poste visé, au masculin ou au féminin selon `genre`), `sousTitre` ;
- `profil` : 2 ou 3 phrases, à la 1re personne, liées à l'offre ;
- `competences` : 7 au plus ; `qualites` : 5 au plus ; `informatique` (facultatif, sinon `parcours.outils`) ;
- `puces` : par numéro de poste du parcours (`"0"` = le premier), 2 à 4 puces tirées des
  missions réelles, reformulées pour l'offre ; `ordreExp` (facultatif) : ordre des postes, ex. `[1, 0]` ;
- `lettre` : `etablissement`, `destinataire` (["Service recrutement", "CP Ville"]), `objet`
  (« Candidature – <poste> »), `paragraphes` (4), `date` (facultatif, sinon aujourd'hui).

## Fabriquer

`python3 gen.py profil.json spec.json sortie/` écrit `CV_<Prénom>_<Nom>.pdf`,
`CV_<Prénom>_<Nom>_ATS.pdf` et `Lettre_de_motivation_<Prénom>_<Nom>.pdf`, puis affiche
le nombre de pages de chacun (1 attendu partout) et `crochets` (false attendu).
Une page qui déborde : raccourcir le texte, jamais réduire la police.

## Style

Couleurs : dictionnaire `PALETTE` en haut de `gen.py`. Polices : Lato et Playfair Display
(dossier `fonts/` du dépôt). Pour changer le style du CV, modifier `gen.py` puis
regénérer `exemple_spec.json` pour vérifier que tout tient sur une page.

Règles d'écriture : `REGLES_LETTRES.md`, à suivre à la lettre.
