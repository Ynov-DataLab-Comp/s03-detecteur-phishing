# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "datasets",
#     "pandas",
#     "protobuf",
#     "sentencepiece",
#     "transformers",
# ]
# ///

# S03 · Détecteur de phishing en français · Exploration des données
# Lancer en LOCAL (lit les fichiers du repo) : tâche VS Code "Local : lancer un script"
#   ou  .\local.ps1 -Script scripts\01_exploration.py

import os
import pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 80)

# 01 · Exploration
# Comprendre les données avant d'entraîner : répartition des classes, longueur des textes, exemples.

# Config du groupe : lue dans projet.env (passée par job.ps1 / local.ps1)
HF_ORG = os.environ.get("HF_ORG", "ynov")   # défini dans projet.env
GROUPE = os.environ.get("GROUPE", "groupeA")       # défini dans projet.env
MODEL_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-{GROUPE}"
DATASET_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-dataset-{GROUPE}"
CHECKPOINT = "distilbert/distilbert-base-multilingual-cased"
MAXLEN = 256

from datasets import load_dataset
ds = load_dataset(DATASET_ID)   # publié par 00_dataset : train / validation / test, colonnes text + label
LABELS = ['legitime', 'phishing']
print(ds)

# Répartition des classes

import pandas as pd
rep = pd.DataFrame({k: pd.Series(ds[k]["label"]).map(dict(enumerate(LABELS))).value_counts() for k in ds})
print(rep)

# Longueur des textes (en tokens)
# À comparer avec `MAXLEN` : au-delà, le texte est tronqué.

from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(CHECKPOINT)
n = [len(tok(x)["input_ids"]) for x in ds["train"].select(range(min(2000, len(ds["train"]))))["text"]]
s = pd.Series(n)
print(s.describe())
print(f"{(s > MAXLEN).mean():.1%} des textes dépassent MAXLEN={MAXLEN}")

# Exemples par classe

for c, name in enumerate(LABELS):
    print(f"===== {name}")
    for x in ds["train"].filter(lambda e: e["label"] == c).select(range(3))["text"]:
        print("-", x[:300].replace("\n", " "))

# Observations (→ `docs/analyse.md`)
# - Équilibre des classes :
# - Longueur des textes / troncature :
# - Cas difficiles repérés :
