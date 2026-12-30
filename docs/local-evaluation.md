# Preuves locales — 30 novembre 2026

## Périmètre vérifié

- Projet personnel, prototype local avec deux parcours indépendants : simulation DVF et questions sur PDF.
- Next.js/React/TypeScript → proxy HTTP du serveur Next.js → FastAPI/Pydantic.
- Simulation : pipeline scikit-learn chargé depuis un artefact local ; données DVF réelles des Yvelines.
- Assistant : pypdf → passages de 50 mots avec recouvrement de 10 → recherche lexicale dans le fichier sélectionné → Ollama `qwen2.5:7b`.
- Aucun embedding, base vectorielle, OCR, téléversement, historique ou authentification implémenté.
- Déploiement public, clients, utilisateurs et gain métier non établis pendant cette inspection.
- Les anciens notebooks synthétiques sont pédagogiques ; leurs scores ne décrivent pas le simulateur actuel.

## Vérifications exécutées

| Commande depuis la racine, sauf indication | Résultat |
|---|---|
| `LOKY_MAX_CPU_COUNT=2 .venv/bin/python -m unittest discover -s tests` | 48 tests réussis |
| `cd web && npm test` | 13 tests réussis |
| `cd web && npm run typecheck` | Réussi |
| `cd web && npm run build` | Réussi |
| `cd web && npx playwright test --config playwright.documents.config.ts` | 12 tests réussis en 8,4 s, Chrome, un worker |
| `LOKY_MAX_CPU_COUNT=2 .venv/bin/python notebooks/dvf_regression.py --holdout` | Métriques historiques reproduites, configuration et hashes contrôlés |
| `.venv/bin/python tests/evaluate_rag.py --output docs/rag-reserve-results-2026-11-30.json` | 8 appels réels, 7 réussites et 1 échec après revue |

Les 12 tests navigateur comprennent six tests marqués `@v1` sur les services réels ; les autres contrôlent notamment les réponses invalides, le chargement, les erreurs et la conservation des saisies avec des réponses simulées. Le test de nouvelle tentative du simulateur revient au service réel. Navigation, focus, champs obligatoires et absence de débordement à 320/390 px sont contrôlés. Les trois captures de l'assistant dans `output/demo/portfolio-*.png` utilisent le service réel, sans remplacement des réponses ; accueil et simulateur proviennent des tests navigateur réels. Les cinq captures ont été inspectées visuellement.

Conditions : environnement virtuel existant, Python 3.10, scikit-learn 1.7.2, dépendances web verrouillées, FastAPI sur 8000, site sur 3003, Ollama local disponible. Empreinte du modèle : voir le JSON RAG. Avertissements non bloquants : dépréciation Starlette/httpx dans les tests et variables de couleur Node. Un appel au favicon renvoie 404 ; aucun blocage du parcours observé. Les notebooks pédagogiques n'ont pas été réexécutés intégralement.

## Assistant : protocole et résultats

[Cas et attentes](rag-reserve-cases.json) définis avant le premier appel, à partir du texte intégral des huit pages fictives. Les phrases attendues sont vérifiées dans la page source avant les requêtes. R6 porte sur une information absente des deux pages du studio, vérifiée à la lecture. Les huit formulations diffèrent des vingt questions de développement ; R2 reprend toutefois le fait ascenseur déjà testé. Le corpus est identique et connu : ce jeu ne constitue pas une évaluation indépendante de nouveaux documents.

Le [script](../tests/evaluate_rag.py) conserve HTTP, réponse, passages, latence, hashes des PDF et du jeu, environnement et modèle. Il vérifie le fichier, la page, la présence textuelle du passage dans la source, le fait attendu par expression régulière et la référence dans la réponse. Ce filtrage automatique ne prouve pas la justesse sémantique ; les huit réponses et leurs preuves ont aussi été relues lors de cette itération. Aucune modification du prompt, de la recherche ou du modèle après observation des résultats.

| Cas | Attente | Résultat relu |
|---|---|---|
| R1 | Balcon Versailles : 6 m², page 1 | Réponse et référence correctes |
| R2 | Studio Poissy : sans ascenseur, page 1 | Réponse négative correcte |
| R3 | Peintures Saint-Germain : 2024, page 2 | Correct |
| R4 | Charges Versailles : eau froide comprise, page 2 | Correct |
| R5 | Chaudière Sartrouville : remplacée en 2021, page 2 | Correct |
| R6 | Nombre de WC du studio : absent | Abstention correcte, sans passage ni génération |
| R7 | « Quel est son prix ? », maison sélectionnée | 465 000 €, honoraires inclus, page 1 ; sélection respectée |
| R8 | « Quelle superficie fait le logement ? », Saint-Germain | Échec : abstention alors que 92 m² figure page 1 ; passages inutiles de page 2 |

[Résultats bruts](rag-reserve-results-2026-11-30.json) : 8/8 HTTP 200, 6/7 faits attendus retrouvés et correctement répondus avec fichier/page, 1/1 abstention attendue, 7/8 au total. Aucun mélange de fichier ni passage inventé observé. Certains passages supplémentaires sont inutiles, notamment R7 : présence d'une preuve utile ne signifie pas pertinence parfaite des trois passages. R8 illustre un rappel insuffisant, pas une hallucination.

Latence HTTP séquentielle locale : médiane **0,952 s**, maximum **1,577 s**, huit appels incluant lecture PDF et génération éventuelle. Modèle déjà disponible, état du cache non contrôlé, une seule mesure par cas ; aucun résultat de démarrage à froid, de concurrence ou de percentile représentatif. Aucun appel à une API payante ; coût total matériel/énergie/téléchargement non mesuré. Aucune estimation de coût par question présentée comme mesurée.

Le précédent **20/20** du 26 novembre reste un résultat historique sur le jeu ajusté, pas un score réexécuté aujourd'hui. Le nouveau jeu est désormais consommé : le conserver pour la régression et créer d'autres cas réservés avant toute amélioration. PDF scannés/corrompus et instructions malveillantes n'ont pas fait l'objet d'une campagne réelle ; les tests unitaires couvrent certaines erreurs via mocks. Le produit ne permet pas l'import : ne pas présenter cette capacité.

Pour reproduire sans écraser cette preuve :

```bash
.venv/bin/python tests/evaluate_rag.py --output /tmp/estateai-rag-reserve-rerun.json
```

## DVF : protocole et résultats

[Rapport reproduit et conservé](dvf-holdout-2026-11-30.json). Source : DGFiP/DVF géolocalisé, snapshot département 78 récupéré le 6 octobre 2026, Licence Ouverte 2.0 ; [provenance et sélection](dvf-yvelines-plan.md). Aucune ligne brute ajoutée aux preuves portfolio.

- Entraînement : 27 894 ventes de 2022–2023 ; validation : 10 323 ventes de 2024 ; évaluation figée : 12 407 ventes de 2025.
- Cible : valeur de transaction logement et dépendances ; entrées : surface bâtie, pièces principales, commune, type et indicateur de dépendance enregistrée.
- Référence : médiane commune/type apprise sur l'entraînement, avec replis définis par le baseline existant.
- Pipeline : encodage appris sur train puis `HistGradientBoostingRegressor`, paramètres figés ; pas de réajustement sur 2024/2025.
- Contrôles exécutés : hashes train/test et sources de parcelles, dates ordonnées, identifiants de transaction disjoints, configuration/version et reproduction des métriques train.
- Les tests vérifient l'exclusion de la cible et des marqueurs de revue, ainsi que le vocabulaire appris uniquement sur train.

| Sur les mêmes 12 407 ventes de 2025 | Référence | Modèle |
|---|---:|---:|
| MAE | 104 309,45 € | 67 988,79 € |
| Erreur absolue médiane | 65 000,00 € | 40 010,11 € |
| 90e percentile d'erreur absolue | 238 677,00 € | 155 679,97 € |

Limites : parcelles communes entre années, inspection antérieure de 2025 déjà déclarée, transactions atypiques et qualité des données. MAE maisons : 95 847,30 € ; appartements : 51 822,26 €. Sur 59 ventes signalées, le modèle est moins bon que la référence (387 351,86 € contre 321 801,36 €). Ce score concerne toute la cohorte, pas uniquement le sous-ensemble accepté par l'API. Ce n'est ni une garantie individuelle ni une mesure du marché 2026. Aucun intervalle calibré. Mesure complémentaire : cinq requêtes HTTP locales séquentielles vers `/predict`, avec la saisie Versailles/72 m²/3 pièces du contrat, retournent toutes les mêmes deux prix et HTTP 200. Médiane : **4,6 ms**, maximum : **6,5 ms** ; API et artefact déjà chargés, hors navigateur/proxy, sans contrôle du démarrage à froid ni charge concurrente. Requête, cinq durées et réponses conservées sous `serving_smoke_2026_11_30` dans le rapport JSON ; pour reproduire, envoyer cinq fois ce même objet à cet endpoint et chronométrer chaque aller-retour avec une horloge monotone. Aucun appel payant, coût total matériel/énergie non mesuré.

## Reprise

- Réalisé dans cette itération : nouvelle évaluation RAG sans ajustement, reproduction DVF, preuves JSON partageables, cinq captures, scénario et fiche portfolio ; aucune logique produit modifiée.
- Modifications déjà présentes préservées : README/contexte/TODO, configuration et tests web, `docs/v1-release.md` non suivi avant l'itération.
- Priorité suivante : constituer un jeu réservé plus varié, puis améliorer les paraphrases de recherche et comparer sur cas distincts ; ne pas annoncer une fiabilité générale à partir de 8 questions.
- Ensuite : vérifier extraction et erreurs sur des dossiers autorisés plus difficiles, puis seulement préparer un pilote public avec limites d'usage et budget approuvés.
- Inconnus : déploiement accessible aujourd'hui, disponibilité des liens externes, état courant Figma/Notion, utilisateurs et gains ; aucune modification externe effectuée.
- La reproduction DVF requiert les snapshots locaux ignorés par Git. Un clone seul ne suffit pas ; suivre les hashes/provenances existants, ne pas substituer silencieusement une nouvelle version `latest`.
- Lancement et scénario : [démonstration](../output/demo/README.md). Présentation et entretien : [fiche française](portfolio-fr.md).
