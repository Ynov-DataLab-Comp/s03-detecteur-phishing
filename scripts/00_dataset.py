# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "datasets",
#     "huggingface_hub",
#     "pandas",
# ]
# ///
#
# =====================================================================================
#  S03 · Détecteur de phishing · SCRIPT 00 : CONSTITUTION DU DATASET
#  Niveau d'aide : LÉGER (objectifs + pistes ; tu as fait S01/S02, tu connais les outils)
# =====================================================================================
#
#  OBJECTIF : un dataset train / validation / test qui mélange
#   - une base publique anglaise : ucirvine/sms_spam (5 574 SMS, ham = légitime / spam)
#   - vos messages FR anonymisés : data/messages_fr.csv (50 minimum, voir data/README.md)
#  puis le publier sur le Hub (dans le resource group Ynov).
#
#  OÙ LE LANCER : en LOCAL (il lit data/ sur ton PC)   .\local.ps1 -Script scripts\00_dataset.py
#
#  DOC : https://huggingface.co/datasets/ucirvine/sms_spam
#        https://huggingface.co/docs/datasets/process  (map, cast, concatenate, train_test_split)
#        https://huggingface.co/docs/datasets/upload_dataset
# =====================================================================================

import os
import re
import pandas as pd


def verifier(condition, message_si_pas_bon, message_si_bon):
    if not condition:
        raise SystemExit(f"\n❌ PAS ENCORE BON : {message_si_pas_bon}\n")
    print(f"✅ {message_si_bon}")


HF_ORG = os.environ.get("HF_ORG", "ynov")
GROUPE = os.environ.get("GROUPE", "groupeA")
RESOURCE_GROUP_ID = os.environ.get("RESOURCE_GROUP_ID") or None
DATASET_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-dataset-{GROUPE}"
LABELS = ["legitime", "phishing"]   # 0 = légitime, 1 = phishing


# =====================================================================================
# BLOC 1 · Lire et contrôler les messages FR (anonymisation : DONNÉ, NE PAS SUPPRIMER)
# =====================================================================================
# Règle du sujet : AUCUN vrai message non anonymisé dans un dataset publié.
fr = pd.read_csv("data/messages_fr.csv").dropna(subset=["text", "label"]).drop_duplicates("text")
verifier(set(fr["label"]) <= set(LABELS), "labels attendus dans le CSV : legitime / phishing", f"{len(fr)} messages FR lus")
MOTIFS = {"email": r"[\w.+-]+@[\w-]+\.[\w.]+", "telephone": r"(?:\+33|0)\s?[1-9](?:[\s.-]?\d{2}){4}",
          "url": r"https?://\S+|www\.\S+", "iban": r"\bFR\d{2}\s?(?:\d{4}\s?){5}\d{3}\b"}
alertes = [(i + 2, k) for i, t in fr["text"].items() for k, m in MOTIFS.items() if re.search(m, t)]
for ligne, motif in alertes:
    print(f"   ligne {ligne} du CSV : {motif} non anonymisé")
verifier(not alertes, "anonymise les lignes listées dans data/messages_fr.csv ([EMAIL], [TEL], [LIEN]...)", "anonymisation OK")
verifier(len(fr) >= 50, f"il faut au moins 50 messages FR (tu en as {len(fr)})", "assez de messages FR")


# =====================================================================================
# BLOC 2 · Fusionner base publique + messages FR
# =====================================================================================
# OBJECTIF : un seul Dataset "full" avec 3 colonnes : text, label (0/1), langue ("en"/"fr").
# PISTES : - dans sms_spam, le texte est dans "sms" et 1 = spam (on le considère comme phishing)
#          - Dataset.from_pandas(...) pour les messages FR
#          - les 2 datasets doivent avoir exactement les mêmes colonnes ET les mêmes types
#            avant concatenate_datasets (un label ClassLabel et un label int ne se mélangent pas)
#          - pour finir, label en ClassLabel(names=LABELS) : obligatoire pour le split stratifié

full = None  # TODO

verifier(full is not None and set(full.column_names) == {"text", "label", "langue"},
         "Bloc 2 : full doit avoir exactement les colonnes text, label, langue.", f"Bloc 2 : {0 if full is None else len(full)} messages")


# =====================================================================================
# BLOC 3 · Découper en train / validation / test (70 / 15 / 15, stratifié)
# =====================================================================================
# POURQUOI STRATIFIÉ : garder la même proportion de phishing dans chaque split.
# PISTE : train_test_split(test_size=..., stratify_by_column="label", seed=42), deux fois.
# À AFFICHER : combien de messages FR dans chaque split (il en faut dans le test !)

ds = None  # TODO : DatasetDict avec train / validation / test

verifier(ds is not None and set(ds.keys()) == {"train", "validation", "test"},
         "Bloc 3 : ds doit être un DatasetDict train / validation / test.", "Bloc 3 : découpage fait")


# =====================================================================================
# BLOC 4 · Publier (création dans le resource group DONNÉE)
# =====================================================================================
from huggingface_hub import create_repo
create_repo(DATASET_ID, repo_type="dataset", exist_ok=True, resource_group_id=RESOURCE_GROUP_ID)
# TODO : publier ds sur DATASET_ID, puis écrire la dataset card sur le Hub
#        (contenu, constitution, anonymisation, limites)


print(f"🎉 Dataset : https://huggingface.co/datasets/{DATASET_ID}")
