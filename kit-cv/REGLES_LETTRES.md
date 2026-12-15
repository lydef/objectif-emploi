# Règles d'écriture des CV, lettres, mails et réponses de formulaire

Référence interne : ne jamais transmettre aux employeurs.

## Principes

- Première personne, français naturel, simple et soigné. Au masculin ou au féminin selon
  `config/profil.genre` (« m » ou « f »).
- Sonner humain : pas de tics d'écriture d'IA (« en effet », « fort de », « passionné(e) »,
  « dynamique », « n'hésitez pas », tirets cadratins, formules creuses, listes de trois
  adjectifs, conclusions qui résument).
- Lettre : 220 à 300 mots, une page. Accroche propre à l'offre, lien avec les missions
  réelles de l'annonce, preuves tirées du parcours, invitation à un entretien,
  disponibilité (section Disponibilité ci-dessous).
- Ne pas répéter le CV : dire ce que les expériences apportent au poste.

## Rien d'inventé

- Toutes les preuves viennent de `config/profil.parcours` (postes, missions, formation,
  langues, outils). Pas de diplôme, logiciel, chiffre, résultat ou expérience qui n'y est pas.
- Une compétence manquante n'est jamais présentée comme un manque : la personne l'apprendra.
- Employeur : seulement des informations publiques vérifiées. Jamais de destinataire,
  d'adresse ou de poste vacant inventé (candidature spontanée : ne pas prétendre qu'un poste est ouvert).

## Motivations

- Partir de `config/profil.aspirations` (ce qui compte pour la personne) et des secteurs
  de `config/profil.secteurs`. Ne choisir que ce qui correspond vraiment au poste.
- À garder pour soi : salaire, frustrations, raisons de quitter un poste, critiques d'un
  employeur. Jamais de pression commerciale ni de dénigrement.

## Disponibilité

`config/profil.disponibilite` : `immediate` → « disponible dès maintenant » ;
`preavis` → « disponible après un préavis de <preavis> » ; `date` → « disponible à partir du <date en lettres> ».
Jamais de promesse de disponibilité immédiate si un préavis est indiqué.

## Avant de déposer les fichiers

1. Poste, employeur, destinataire, référence, missions et date vérifiés.
2. Une page partout, aucun crochet, texte sélectionnable dans le PDF.
3. Noms des fichiers : ceux que produit `gen.py` (CV_<Prénom>_<Nom>.pdf…).
