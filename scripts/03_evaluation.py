# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "accelerate",
#     "datasets",
#     "huggingface_hub",
#     "matplotlib",
#     "numpy",
#     "pandas",
#     "protobuf",
#     "scikit-learn",
#     "sentencepiece",
#     "torch",
#     "transformers",
# ]
# ///

# S03 · Détecteur de phishing en français · Évaluation, figures, analyse d'erreurs
# Lancer sur GPU Hugging Face : tâche VS Code "HF Job : lancer un script"
#   ou  .\job.ps1 -Script scripts\03_evaluation.py -Flavor t4-small

import os
import matplotlib
matplotlib.use("Agg")   # pas d'écran : les figures sont enregistrées en fichiers
import pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 80)

# 03 · Évaluation
# Métriques sur le jeu de test, matrice de confusion et analyse d'erreurs.

# Config du groupe : lue dans projet.env (passée par job.ps1 / local.ps1)
HF_ORG = os.environ.get("HF_ORG", "ynov")   # défini dans projet.env
GROUPE = os.environ.get("GROUPE", "groupeA")       # défini dans projet.env
MODEL_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-{GROUPE}"
DATASET_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-dataset-{GROUPE}"
CHECKPOINT = "distilbert/distilbert-base-multilingual-cased"
MAXLEN = 256

# Création des repos dans le resource group Ynov du labo (sinon le Hub refuse l'écriture)
from huggingface_hub import create_repo
RESOURCE_GROUP_ID = os.environ.get("RESOURCE_GROUP_ID") or None
def creer_repo(repo_id, repo_type="model"):
    create_repo(repo_id, repo_type=repo_type, exist_ok=True, resource_group_id=RESOURCE_GROUP_ID)
creer_repo(MODEL_ID)

from datasets import load_dataset
ds = load_dataset(DATASET_ID)   # publié par 00_dataset : train / validation / test, colonnes text + label
LABELS = ['legitime', 'phishing']
print(ds)

from huggingface_hub import upload_file
def publier_figure(path):
    """Envoie une figure / un CSV dans le repo du modèle (dossier eval/) pour la récupérer et la mettre dans docs/figures/."""
    upload_file(path_or_fileobj=path, path_in_repo=f"eval/{path}", repo_id=MODEL_ID)
    print("→", f"https://huggingface.co/{MODEL_ID}/blob/main/eval/{path}")

import torch, numpy as np, pandas as pd, matplotlib.pyplot as plt
from transformers import pipeline
from sklearn.metrics import classification_report, ConfusionMatrixDisplay
clf = pipeline("text-classification", model=MODEL_ID, device=0 if torch.cuda.is_available() else -1,
               truncation=True, max_length=MAXLEN, top_k=None)
test = ds["test"]
out = clf(test["text"], batch_size=64)
l2i = {l: i for i, l in enumerate(LABELS)}
proba = np.array([[next(o["score"] for o in res if o["label"] == l) for l in LABELS] for res in out])
y_pred, y_true = proba.argmax(1), np.array(test["label"])
print(classification_report(y_true, y_pred, target_names=LABELS, digits=3))
ConfusionMatrixDisplay.from_predictions(y_true, y_pred, display_labels=LABELS, xticks_rotation=30)
plt.tight_layout(); plt.savefig("confusion_matrix.png", dpi=120); publier_figure("confusion_matrix.png")

# Choix du seuil précision / rappel
# Un phishing raté coûte plus cher qu'une fausse alerte : on fixe un rappel cible et on prend le seuil le plus haut qui l'atteint.

from sklearn.metrics import precision_recall_curve, f1_score, precision_score, recall_score
score_phish = proba[:, LABELS.index("phishing")]
prec, rec, seuils = precision_recall_curve(y_true, score_phish)
RAPPEL_CIBLE = 0.95
ok = np.where(rec[:-1] >= RAPPEL_CIBLE)[0]
SEUIL = float(seuils[ok[-1]]) if len(ok) else 0.5
y_seuil = (score_phish >= SEUIL).astype(int)
print(f"Seuil retenu : {SEUIL:.3f}")
print(pd.DataFrame({"precision": [precision_score(y_true, y_pred), precision_score(y_true, y_seuil)],
              "recall": [recall_score(y_true, y_pred), recall_score(y_true, y_seuil)],
              "f1": [f1_score(y_true, y_pred), f1_score(y_true, y_seuil)]},
             index=["seuil 0,5", f"seuil {SEUIL:.2f}"]).round(3))

plt.figure(figsize=(6, 4)); plt.plot(rec, prec); plt.xlabel("Rappel"); plt.ylabel("Précision")
plt.axvline(RAPPEL_CIBLE, ls="--", c="gray"); plt.title("Courbe précision / rappel"); plt.tight_layout()
plt.savefig("precision_rappel.png", dpi=120); publier_figure("precision_rappel.png")

# Faux positifs (messages légitimes signalés) et résultats sur le français

res = pd.DataFrame({"texte": test["text"], "langue": test["langue"], "vrai": y_true, "pred": y_seuil, "score": score_phish.round(3)})
print("F1 sur les messages FR :", round(f1_score(res[res.langue == "fr"].vrai, res[res.langue == "fr"].pred, zero_division=0), 3))
fp = res[(res.vrai == 0) & (res.pred == 1)].sort_values("score", ascending=False)
print(len(fp), "faux positifs"); fp.head(15)

# > Reporter `SEUIL` dans `app/app.py` pour que la démo utilise le même seuil.
