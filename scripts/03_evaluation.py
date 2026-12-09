# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "accelerate",
#     "datasets",
#     "huggingface_hub",
#     "matplotlib",
#     "numpy",
#     "pandas",
#     "scikit-learn",
#     "torch",
#     "transformers",
#     "sentencepiece",
#     "protobuf",
# ]
# ///
#
# =====================================================================================
#  S03 · Détecteur de phishing · SCRIPT 03 : SEUIL ET FAUX POSITIFS
#  Niveau d'aide : LÉGER
# =====================================================================================
#  OBJECTIF (critères du sujet) : rappel priorisé et SEUIL justifié, analyse des faux positifs.
#  IDÉE CLÉ : par défaut, un message est "phishing" si son score > 0,5. Mais rien n'oblige à
#  garder 0,5 : un seuil plus bas attrape plus de phishing (rappel ↑) mais fait plus de
#  fausses alertes (précision ↓). C'est un choix métier, à justifier dans le mémoire.
#  OÙ : .\job.ps1 -Script scripts\03_evaluation.py -Flavor t4-small
#  DOC : https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_curve.html
# =====================================================================================

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def verifier(condition, message_si_pas_bon, message_si_bon):
    if not condition:
        raise SystemExit(f"\n❌ PAS ENCORE BON : {message_si_pas_bon}\n")
    print(f"✅ {message_si_bon}")


def publier(fichier):
    """(DONNÉ) Envoie un fichier dans le dossier eval/ de la repo du modèle."""
    from huggingface_hub import upload_file
    upload_file(path_or_fileobj=fichier, path_in_repo=f"eval/{fichier}", repo_id=MODEL_ID)


HF_ORG = os.environ.get("HF_ORG", "ynov")
GROUPE = os.environ.get("GROUPE", "groupeA")
MODEL_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-{GROUPE}"
DATASET_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-dataset-{GROUPE}"
LABELS = ["legitime", "phishing"]

# BLOC 1 · Score "phishing" (entre 0 et 1) pour chaque message du test
#   piste : pipeline text-classification avec top_k=None (renvoie le score des 2 classes)
test = None          # TODO
score_phish = None   # TODO : np.array de scores
verifier(score_phish is not None, "Bloc 1 : calcule score_phish pour tout le test.", "Bloc 1 OK")
vrais = np.array(test["label"])

# BLOC 2 · Courbe précision / rappel ("precision_rappel.png", publiée) et choix du SEUIL
#   règle proposée : le seuil le plus haut qui garde un rappel ≥ RAPPEL_CIBLE
RAPPEL_CIBLE = 0.95
SEUIL = None  # TODO
verifier(SEUIL is not None and os.path.exists("precision_rappel.png"),
         "Bloc 2 : trace la courbe et choisis SEUIL.", f"Bloc 2 : seuil retenu = {SEUIL}")

# BLOC 3 · Tableau comparatif seuil 0,5 vs SEUIL : précision, rappel, F1 (+ F1 sur les messages FR seuls)
comparaison = None  # TODO
verifier(comparaison is not None, "Bloc 3 : construis le tableau comparaison.", "Bloc 3 OK")
print(comparaison)

# BLOC 4 · Faux positifs (légitimes signalés à tort) avec le SEUIL choisi -> "faux_positifs.csv", publié
#   pour le mémoire : quels points communs ? (banque, livraison, urgence...)
# TODO
verifier(os.path.exists("faux_positifs.csv"), "Bloc 4 : enregistre faux_positifs.csv.", "Bloc 4 OK")

print(f"🎉 Reporte SEUIL = {SEUIL:.2f} dans app/app.py pour que la démo utilise le même seuil.")
