# English Champion · v6.2

Application web (PWA) d'apprentissage de l'anglais pour une élève de 5e (12 ans), utilisée sur iPhone.
Hébergement : GitHub Pages, dépôt `English`, fichier publié `english-champion.html`.

## Structure

```
english-champion/
├── src/
│   ├── app.html          code source complet (HTML + CSS + JS, sans les images)
│   └── assets/*.webp     78 images réalistes (personnages, poses, décors, objets)
├── dist/
│   └── english-champion.html   fichier unique à publier (images intégrées en base64)
├── build.py              reconstruit dist/ depuis src/
└── tools/                tests Playwright (exemples, à adapter)
```

Ne modifie jamais `dist/` à la main : modifie `src/app.html` ou `src/assets/`, puis lance `python build.py`.
Le fichier `dist/english-champion.html` est celui à déposer sur GitHub (même nom).

## Règles impératives

1. **Ne jamais réinitialiser les données de l'utilisatrice.** État dans `localStorage` (clé `englishChampion_v1`) + IndexedDB `englishChampion`. Toute nouvelle donnée passe par `sanitize()`/`normalize()` avec des valeurs par défaut ; aucun changement de clé ni de schéma destructif.
2. **Fichier unique**, JavaScript natif, aucun framework, aucun appel à une IA ni à un serveur. Seule dépendance externe : Three.js r128 (CDN cdnjs) pour la vue 3D ; sans réseau, l'app repasse automatiquement en 2D ou photo.
3. **Mobile d'abord** (iPhone, Safari). Tester la voix (speechSynthesis) et l'audio (WebAudio) sur appareil réel.
4. **Direction artistique** : rendu semi-photoréaliste, palette rose poudré / blanc cassé / beige / champagne / lilas, texte prune ou gris foncé. Pas de style manga, anime, cartoon ou chibi. Cohérence visuelle entre écrans prioritaire.
5. **Droits** : pas de paroles de chansons existantes, pas de logos de marques, pas de personnages protégés. Les 5 chansons du studio sont originales.
6. Contenu destiné à une enfant : tenues et poses sportives uniquement, rien de suggestif.

## Repères dans src/app.html

Le code est découpé en sections signalées par des commentaires `/* ===== TITRE ===== */`. Principales :

| Section | Contenu |
|---|---|
| ÉTAT LOCAL | objet global `S`, `save()`, `sanitize()` |
| VUES / RENDU / ACTIONS | `VIEWS.nom = () => html`, `render()`, actions `A.nom(d)` déclenchées par `data-a="nom"` |
| MOTS, ÉPREUVES, MOTEUR D'EXERCICES | vocabulaire, répétition espacée, exercices |
| VOIX | synthèse (`utter`, `speak`, `charSpeak`) et reconnaissance vocale |
| Vis ma vie (`life*`) | journées au collège (élève ou prof), week-ends, shopping, déco |
| Film (`film*`, `FM`, `EP_ALL`) | aventure « The Secret of Maple Hill » en épisodes |
| STUDIO DE CHORÉGRAPHIE 3D (`e3*`, `M3`, `POSE3`) | moteur Three.js procédural, figures, jury |
| v6.1 IMAGES RÉALISTES (`ph*`) | surcouche photo : portraits `rcBust`, poses `avatar`, décors `fbg`, bandeaux `phAfter` |
| v6.2 STUDIO CHORÉ (`SONGS`, `MYM`, `phStudioLoop`) | chansons + karaoké, import de musique et détection du tempo, moteur d'animation fluide, quiz des paroles |
| ESPACE PARENT | PIN, statistiques, options (Graphismes 3D, Images réalistes) |

Flux d'un écran : `go(v)` → `render()` → `VIEWS[v]()` → `e3Attach()` (3D) → `phAfter()` (décors photo) → `phStudioLoop()` (studio).

## Images (src/assets)

Préfixes : `b_` portraits buste (360×468), `b_me_*` héroïne avec 6 expressions, `f_` corps entiers, `p_` poses gym/danse (460×460), `bg_` décors, `i_` vêtements et accessoires, `d_` déco et récompenses. Fond transparent sauf décors.

Pour ajouter une image : la déposer dans `src/assets/` avec le bon préfixe, la référencer via `PH.nom` (ex. `PH.b_mum`), puis relancer `build.py`.
Correspondance personnage → photo : `PH_WHO` ; mouvement → pose : `PH_GYM`, `PH_DANCE`, `PH_POSE` ; scène → décor : `phScene`, `PH_FILM`.

## Tests

`tools/` contient des scripts Playwright (Python) : journées Vis ma vie, épisodes du film, 3D, studio.
Prérequis : `pip install playwright && playwright install chromium`, et Three.js r128 local pour `test3d.py` (variable `THREE_JS`).

## Pistes suivantes

1. Portraits manquants (encore en mannequin 3D) : Mum, Dad, Mr Brown, Ms Patel, Mr Jones, Mrs Wood, Mr Green, Mrs Bell, Grandma, Chloe, Sophie, Grace, Max, Mr Blackwood, Mrs Finch, vendeuse, barista.
2. Poses supplémentaires de l'héroïne (même tenue, fond blanc) : rondade, roulade, saut groupé, plié, salto, poutre, barres.
3. Activités à Tokyo et Sydney (décors `bg_tokyo`, `bg_sydney` déjà présents).
4. Personnalisation de l'avatar répercutée sur l'héroïne photo.
