# S03 · Détecteur de phishing en français

Datalab Comp. · YLabs Ynov · Projet Hugging Face n°03

Repérer les mails ou SMS frauduleux. Analyse d'erreurs intéressante sur les faux positifs.

| Tâche ML | Durée | Difficulté | Modèle de base | Métrique |
|---|---|---|---|---|
| Classification | 8 h (2 demi-journées) | Facile | `distilbert/distilbert-base-multilingual-cased` | F1, précision, rappel |

## Liens du projet (à compléter)
| | Lien |
|---|---|
| Modèle | https://huggingface.co/ynov/datalab-s03-detecteur-phishing-groupeA |
| Dataset | https://huggingface.co/datasets/ynov/datalab-s03-detecteur-phishing-dataset-groupeA |
| Space | https://huggingface.co/spaces/ynov/datalab-s03-detecteur-phishing-groupeA-demo |

## Démarrer
1. Sur GitHub : **Use this template** > owner `Ynov-DataLab-Comp` > nom `s03-detecteur-phishing-<groupe>`
2. Cloner le repo, l'ouvrir dans VS Code, puis dans le terminal : `powershell -ExecutionPolicy Bypass -File .\setup.ps1`
   (installe `uv` et la CLI Hugging Face, puis connexion HF avec un token en écriture)
3. Remplir `projet.env` : `GROUPE` et `RESOURCE_GROUP_ID` (ID du resource group du labo dans l'orga HF Ynov, donné par le directeur de labo)
4. Lancer les scripts depuis VS Code : `Ctrl+Shift+P` > **Tasks: Run Task** > tâche `HF Job` (GPU Hugging Face) ou `Local`
5. Dupliquer le "Modèle de projet" dans Notion et y coller le lien de ce repo

## Mode exercice (niveau d'aide : léger)
Les scripts sont **à compléter** : ils sont découpés en BLOCS numérotés, avec des `# TODO` à remplacer et,
à la fin de chaque bloc, une vérification qui dit si le bloc est bon. Le script s'arrête au premier bloc pas fini,
avec un message qui explique quoi faire : on avance bloc par bloc en relançant le script.

- S01 : aide maximum (explications + indice de code pour chaque bloc)
- S02 : aide moyenne (explications + fonctions à utiliser)
- S03 : aide légère (objectifs + pistes)

Pour un script d'entraînement, toujours tester d'abord en local, gratuit et rapide :
`.\local.ps1 -Script scripts\02_training.py -Rapide` (tâche VS Code "Local : test rapide"), puis `git push` et `.\job.ps1`.

## Scripts
Les calculs lourds tournent sur les GPU Hugging Face (**Jobs**, facturés à la seconde sur les crédits). Rien à installer pour le GPU.

| Script | Où | Rôle |
|---|---|---|
| `scripts/00_dataset.py` | local | Contrôle et publication du dataset sur le Hub |
| `scripts/01_exploration.py` | local | Exploration des données |
| `scripts/02_training.py` | GPU HF (Job) | Fine-tuning + publication du modèle |
| `scripts/03_evaluation.py` | GPU HF (Job) | Évaluation, figures, analyse d'erreurs |

En ligne de commande : `.\job.ps1 -Script scripts\02_xxx.py -Flavor t4-small` ou `.\local.ps1 -Script scripts\00_xxx.py`.
Suivi : tâche `HF Job : lister mes jobs` / `logs` / `annuler`, ou https://huggingface.co/settings/jobs.
Figures et tableaux produits par l'évaluation : tâche `Récupérer les figures d'évaluation` (→ `docs/figures/`).

## Organisation
```
scripts/      00_dataset · 01_exploration · 02_training · 03_evaluation
data/         messages_fr.csv (exemples FR anonymisés, à compléter)
app/          Space Gradio (app.py, requirements.txt, README du Space)
docs/         cahier des charges, analyse, REX, mémoire, figures/
```

## Avancement
### Demi-journée 1
- [ ] Cahier des charges validé
- [ ] 50+ messages FR anonymisés dans data/messages_fr.csv
- [ ] Dataset publié (00)
- [ ] Premier fine-tuning (02)

### Demi-journée 2
- [ ] Choix du seuil précision / rappel (03)
- [ ] Analyse des faux positifs
- [ ] Model card complétée
- [ ] Space publié
- [ ] REX + mémoire

## Règles Git du groupe
- 1 issue par tâche, 1 branche par tâche (`feat/...`), PR relue par un autre membre avant merge
- 1 script = 1 responsable à la fois ; pair programming possible avec Live Share
- Poids des modèles, datasets et audios : sur le Hub, jamais sur Git
- Un job GPU ne voit pas les fichiers du PC : les données passent par le Hub (ou par GitHub pour les petites images de test)
- Un job oublié coûte des crédits : vérifier `hf jobs ls` en fin de séance, annuler avec `hf jobs cancel <id>`

## Livrables
1. Cahier des charges validé par le directeur de labo (`docs/cahier_des_charges.md`)
2. Analyse du sujet (`docs/analyse.md`)
3. Réalisation : dataset, scripts reproductibles, modèle publié sur le Hub avec sa model card
4. REX (`docs/rex.md`)
5. Mémoire technique, 5 à 10 pages (`docs/memoire_technique.md`)

Rendu : fin de la 2e demi-journée. Renseigner les liens du dataset, du modèle et du Space dans la fiche projet Notion.
