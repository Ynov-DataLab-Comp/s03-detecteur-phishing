# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "datasets",
#     "huggingface_hub",
#     "pandas",
# ]
# ///

# S03 · Détecteur de phishing en français · Contrôle et publication du dataset sur le Hub
# Lancer en LOCAL (lit les fichiers du repo) : tâche VS Code "Local : lancer un script"
#   ou  .\local.ps1 -Script scripts\00_dataset.py

import os
import pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 80)

# 00 · Constitution du dataset
# Base publique anglaise (`ucirvine/sms_spam`) + messages FR anonymisés du groupe (`data/messages_fr.csv`).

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
creer_repo(DATASET_ID, "dataset")
creer_repo(MODEL_ID)

import re, pandas as pd
fr = pd.read_csv("data/messages_fr.csv")
fr = fr.dropna(subset=["text", "label"]).drop_duplicates("text")
assert set(fr["label"]) <= {"phishing", "legitime"}, "labels attendus : phishing / legitime"
print(len(fr), "messages FR"); print(fr["label"].value_counts())

# Contrôle d'anonymisation
# Toute ligne listée ici doit être corrigée dans le CSV avant publication.

MOTIFS = {
    "email": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "telephone": r"(?:\+33|0)\s?[1-9](?:[\s.-]?\d{2}){4}",
    "url": r"https?://\S+|www\.\S+",
    "iban": r"\bFR\d{2}[\s]?(?:\d{4}[\s]?){5}\d{3}\b",
}
suspects = [(i, k) for i, txt in fr["text"].items() for k, m in MOTIFS.items() if re.search(m, txt)]
print(f"{len(suspects)} alerte(s)")
for i, k in suspects:
    print(f"ligne {i + 2} ({k}) : {fr.loc[i, 'text'][:90]}")
assert not suspects, "Anonymiser ces lignes avant de publier"

# Fusion avec la base publique

from datasets import load_dataset, Dataset, concatenate_datasets, ClassLabel, DatasetDict
LABELS = ['legitime', 'phishing']
en = load_dataset("ucirvine/sms_spam", split="train").rename_column("sms", "text")
en = en.map(lambda x: {"label": int(x["label"]), "langue": "en"})
fr_ds = Dataset.from_pandas(fr.assign(label=fr["label"].map({"legitime": 0, "phishing": 1}), langue="fr")[["text", "label", "langue"]], preserve_index=False)
en = en.cast_column("label", fr_ds.features["label"])
full = concatenate_datasets([en.select_columns(["text", "label", "langue"]), fr_ds])
full = full.cast_column("label", ClassLabel(names=LABELS))
print(full)

# Les messages FR sont rares : on garde une part fixe en test pour mesurer le modèle sur du français
tmp = full.train_test_split(test_size=0.3, stratify_by_column="label", seed=42)
vt = tmp["test"].train_test_split(test_size=0.5, stratify_by_column="label", seed=42)
ds = DatasetDict({"train": tmp["train"], "validation": vt["train"], "test": vt["test"]})
for k in ds:
    print(k, len(ds[k]), "dont FR :", sum(1 for l in ds[k]["langue"] if l == "fr"))

ds.push_to_hub(DATASET_ID)
print("https://huggingface.co/datasets/" + DATASET_ID)

from huggingface_hub import DatasetCard
card = DatasetCard(f"""---
language: [fr]
license: cc-by-4.0
task_categories: [text-classification]
---
# {DATASET_ID}

Dataset créé par le groupe {GROUPE} du Datalab Comp. (YLabs Ynov), projet S03 Détecteur de phishing en français.

## Contenu
SMS anglais publics (`ucirvine/sms_spam`) + messages FR anonymisés. Colonnes `text`, `label` (legitime / phishing), `langue`.

## Constitution
(qui a écrit / collecté les données, comment, en combien de temps)

## Limites et biais
(style limité, nombre d'auteurs, couverture des cas, anonymisation)
""")
card.push_to_hub(DATASET_ID)
print("Dataset card publiée : https://huggingface.co/datasets/" + DATASET_ID)
