# EstateAI — Application Next.js avec assistant documentaire IA

## Fiche Malt prête à adapter

**Positionnement : Développeur React / Next.js senior | Intégration IA**

**Projet personnel — prototype local démontrable.** EstateAI permet d'interroger le dossier PDF d'un bien immobilier et de consulter les passages utilisés pour la réponse, avec fichier et page. Un second parcours propose deux simulations expérimentales de prix à partir de ventes DVF dans les Yvelines.

**Rôle : développement full-stack et intégration IA sur un projet personnel.** Contributions visibles dans le dépôt : interfaces React/Next.js en TypeScript, parcours responsive et états de chargement/erreur, proxies HTTP validés, API Python, recherche documentaire locale, intégration Ollama, pipeline prédictif scikit-learn et tests. Le dépôt établit les composants et leurs comportements ; il ne permet pas d'attribuer chaque ligne à une rédaction personnelle sans assistance.

**Stack :** Next.js 16, React 19, TypeScript, CSS Modules, FastAPI, Pydantic, Python, pandas, scikit-learn, pypdf, Ollama/Qwen 2.5 7B, Playwright. L'expertise frontend se prolonge dans l'intégration d'un service IA via une API HTTP/JSON, avec validation des réponses et présentation des preuves à l'utilisateur.

**Fonctionnalités démontrables :** sélection parmi quatre dossiers fictifs, question en français, réponse avec extraits et référence fichier/page, état « Information non trouvée », nouvelle tentative après erreur, navigation mobile ; simulation DVF à deux scénarios explicitement étiquetés et refus des entrées hors périmètre. L'assistant utilise une recherche par mots-clés ; les deux outils restent indépendants.

**Résultats locaux vérifiés le 30 novembre 2026 :** 48 tests Python, 13 tests web et 12 tests navigateur réussis ; build et TypeScript validés. Sur huit nouvelles formulations documentaires relues : sept réussites, un échec de recherche sur un synonyme ; médiane HTTP locale de 0,952 s, maximum 1,577 s, sans mesure de démarrage à froid. Sur 12 407 ventes DVF de 2025 : erreur absolue moyenne de 67 988,79 €, contre 104 309,45 € pour la référence médiane commune/type. Conditions et échecs détaillés dans le [rapport](local-evaluation.md).

**Limites :** corpus documentaire fictif et restreint ; recherche sensible aux formulations ; absence d'OCR et de téléversement ; réponse générée à vérifier dans les passages. Le simulateur utilise des ventes passées et ne fournit aucune expertise ni intervalle de confiance. Déploiement public, client, utilisateurs, usage en production et gain métier ne sont pas établis. Les scores ne constituent pas une promesse commerciale de précision.

## Visuels et liens à présenter

- Couverture : [accueil](../output/demo/portfolio-home.png).
- Visuel principal : [réponse réelle avec preuve](../output/demo/portfolio-answer.png).
- Visuel secondaire : [information absente](../output/demo/portfolio-missing.png).
- Version mobile : [réponse réelle](../output/demo/portfolio-answer-mobile.png).
- Deuxième capacité : [simulation DVF expérimentale](../output/demo/portfolio-estimator.png).
- [Scénario de deux minutes et lancement](../output/demo/README.md) ; application locale sur `http://127.0.0.1:3003`, inaccessible depuis un poste client distant.
- Une vidéo et un lien GitHub figurent déjà dans le [README de démonstration](../output/demo/README.md) ; vérifier leur accès avant de les publier sur Malt. Aucun nouveau contenu publié dans cette itération.

## Trame d'entretien — cinq réponses

- **Architecture :** « Le navigateur utilise Next.js, qui valide et relaie les demandes à FastAPI. Python traite le document ou charge le pipeline de prédiction ; aucun modèle Python ne tourne dans le navigateur. »
- **Apport de l'IA :** « Le modèle de langage reformule une réponse depuis les passages retrouvés dans le fichier sélectionné. Le simulateur apprend une relation entre caractéristiques et prix de transactions, avec une évaluation distincte. »
- **Évaluation :** « Je sépare tests de fonctionnement et qualité des réponses. J'ai conservé un cas documentaire qui échoue et comparé les prédictions DVF à une médiane sur les mêmes ventes, avec séparation chronologique. »
- **Difficultés :** « Une référence correcte ne garantit pas un contenu exact. La recherche lexicale manque certaines paraphrases. Côté DVF, une dépendance enregistrée ne signifie pas simplement la présence physique d'un garage ; l'interface explicite les scénarios. »
- **Suite pertinente :** « Élargir les cas et les dossiers autorisés, réserver des questions avant d'améliorer la recherche, mesurer les échecs et la latence, puis cadrer un pilote public. Je conserve Next.js au cœur de mon offre en ajoutant des intégrations IA évaluées. »
