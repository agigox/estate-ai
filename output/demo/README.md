# EstateAI RAG demo

## Démonstration locale — 30 novembre 2026

Scénario actuel : deux minutes environ, à adapter au temps réel de génération. Les résultats sont ceux du prototype local. [Preuves et limites](../../docs/local-evaluation.md) · [Fiche Malt et entretien](../../docs/portfolio-fr.md).

### Préparation et lancement

Depuis la racine, utiliser l'environnement `.venv` et les dépendances `requirements.txt` ; côté web, Node 22+ et `npm ci` dans `web/`. Le simulateur nécessite les deux fichiers de confiance de `models/dvf-demo-v1/`, ignorés par Git : voir le [contrat et la construction depuis les snapshots locaux](../../docs/api-prototype-contract.md). Ne pas charger un joblib d'origine inconnue. L'assistant nécessite les quatre PDF suivis dans `output/pdf/`, Ollama installé et `qwen2.5:7b` téléchargé. Aucun nouvel hébergement requis.

Vérifier d'abord les services déjà actifs ; ne pas lancer un second processus sur un port occupé :

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:11434/api/tags
curl -fsS -o /dev/null http://127.0.0.1:3003/
```

Si nécessaire, démarrer les services absents dans des terminaux séparés :

```bash
# Terminal 1, seulement si Ollama n'est pas déjà démarré
ollama serve
# Terminal 2, depuis la racine
LOKY_MAX_CPU_COUNT=2 .venv/bin/uvicorn api.main:app --host 127.0.0.1 --port 8000
# Terminal 3, depuis la racine ; build avant de démarrer le serveur
cd web
npm run build
APP_ORIGIN=http://127.0.0.1:3003 ./node_modules/.bin/next start --hostname 127.0.0.1 --port 3003
```

Le modèle doit déjà être disponible pour les appels réels ; son absence n'est pas détectée par `/health`, qui ne vérifie que l'artefact DVF. Le port 3001 est réservé à une autre application dans ce workspace. Les scripts npm par défaut le ciblent encore ; utiliser explicitement 3003 comme ci-dessus. Ne pas lancer `npm run test:e2e` dans ce workspace.

### Scénario client — environ deux minutes

| Temps | Action à l'écran | Message oral et contrôle |
|---|---|---|
| 0:00–0:15 | Ouvrir `http://127.0.0.1:3003/`, puis Assistant documentaire | « Retrouver une information dans le dossier d'un bien et vérifier d'où elle vient. Démonstration sur des documents fictifs. » |
| 0:15–0:40 | Choisir Appartement à Versailles ; demander « Combien de chambres possède l’appartement à Versailles ? » | Montrer le chargement puis les deux chambres. La formulation exacte peut varier. |
| 0:40–0:55 | Lire le passage utilisé et ouvrir le PDF local `output/pdf/01-versailles-appartement.pdf`, page 1 | Vérifier « 3 pièces principales, dont 2 chambres » ; la page est une référence textuelle, aucun lecteur PDF intégré n'est implémenté. |
| 0:55–1:15 | Choisir Maison à Sartrouville ; demander « En quelle année la maison à Sartrouville a-t-elle été construite ? » | Montrer « Information non trouvée » ; aucune année de construction n'est fournie. Une année de rénovation ne la remplace pas. |
| 1:15–1:45 | Ouvrir Simulateur ; Versailles, Appartement, 72 m² de surface bâtie DVF, 3 pièces, deux confirmations | Exemple de saisie compatible, distinct du PDF fictif : afficher 526 275 € et 498 350 €. Les deux scénarios ne sont ni une fourchette ni le prix d'un garage. |
| 1:45–2:00 | Montrer les avertissements, puis conclure oralement | « Deux capacités locales intégrées à Next.js ; les sources restent à vérifier. La recherche peut manquer des synonymes et les simulations ne garantissent pas le marché actuel. » |

L'exemple PDF utilise une surface habitable et un prix d'annonce inventé ; ne pas les convertir automatiquement en entrées DVF ni comparer son prix au simulateur. Les snapshots DVF ont leur attribution dans le simulateur ; aucune donnée client réelle utilisée.

### Contrôles avant un entretien

```bash
# Depuis web/, avec les trois services actifs sur les ports ci-dessus
npm run test:v1
# Ajouter états de chargement, réponses invalides, pannes et nouvelle tentative
npx playwright test --config playwright.documents.config.ts
```

Les pannes et réponses invalides sont simulées par les tests dédiés ; ne pas arrêter un service partagé pendant l'entretien. En cas de panne réelle, conserver les saisies et utiliser Réessayer ; si le service ne revient pas, présenter les captures comme captures datées, sans prétendre à une exécution en direct. Le délai de génération peut atteindre 120 secondes : le minutage de deux minutes suppose le modèle local disponible.

### Captures prêtes à présenter

- `portfolio-home.png` : accueil, capture Playwright réelle le 30 novembre.
- `portfolio-answer.png` : réponse réelle et preuve, bureau 1440 px.
- `portfolio-answer-mobile.png` : même réponse réelle, mobile 390 px.
- `portfolio-missing.png` : abstention réelle avec le document sélectionné visible.
- `portfolio-estimator.png` : deux scénarios réels, avertissements et attribution DVF.

Pour refaire les captures : rejouer ces mêmes saisies, attendre le résultat complet et capturer la page entière. Les tests de navigation/simulateur produisent aussi leurs captures sous `web/test-results/`. Les captures de réponse du test de chargement utilisent une réponse simulée : ne pas les substituer aux captures réelles du portfolio.

## Vidéo historique — 26 novembre 2026

85-second silent screen recording with English captions. The application UI and sample documents remain in French.

Watch the [public YouTube demo](https://youtu.be/GeeIf2HMI60). Source code: [agigox/estate-ai](https://github.com/agigox/estate-ai).

Raw recordings, logs and review frames are local generated files, excluded from Git.

## Files

- `estateai-rag-demo.mp4`: final shareable H.264 video with visible English captions.
- `captions.en.srt`: optional separate English subtitle track.
- `estateai-rag-demo-raw.webm`: source recording, with the same caption overlays.
- `record-rag-demo.js`: reproducible browser sequence, using real API requests.
- `recording-log.txt`: captured answer and abstention evidence.

## Story

- 00:00–00:12: product homepage and selected-document assistant.
- 00:12–00:42: Versailles bedroom question; two bedrooms and filename/page evidence.
- 00:42–01:08: Sartrouville construction year; explicit missing-information answer.
- 01:08–01:25: source-verification reminder and fictional-data/local-prototype scope.

The recording does not mock network responses or replace generated text. Only presentation overlays and temporary hiding of the development toolbar are used. Captions are editorial explanations, not application features. No microphone or audio track is recorded.

## Reproduce

Start the existing local frontend on 3003, FastAPI on 8000 and Ollama on 11434 using the milestone setup. Then, from the repository root:

```bash
playwright-cli -s=rag-demo open --browser=chrome --headed http://127.0.0.1:3003/
playwright-cli -s=rag-demo run-code --filename=output/demo/record-rag-demo.js
playwright-cli -s=rag-demo close
sh output/demo/render-demo.sh
```

The script expects the local repository path used in this workspace; adjust its recording destination on another machine. The model and machine speed may change timing or wording. Review all answers and captions before sharing a new recording.

## Verification

Verified 2026-11-26: 85.000 seconds, H.264, 1440 × 1000, 3,377,754 bytes, no audio stream. Full decode completed without errors. Five frames covering introduction, answer, evidence, abstention and conclusion were visually reviewed. Raw capture is approximately two minutes; only pauses are shortened, with normal playback speed and no replacement of responses.
