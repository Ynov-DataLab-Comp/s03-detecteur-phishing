# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "accelerate",
#     "datasets",
#     "huggingface_hub",
#     "numpy",
#     "scikit-learn",
#     "torch",
#     "transformers",
#     "sentencepiece",
#     "protobuf",
# ]
# ///
#
# =====================================================================================
#  S03 · Détecteur de phishing · SCRIPT 02 : FINE-TUNING
#  Niveau d'aide : LÉGER (c'est la même mécanique que S01 : reprends ton script S01 si besoin)
# =====================================================================================
#  OBJECTIF : F1 ≥ 0,85 sur le test, avec un RAPPEL élevé (rater un phishing coûte plus
#  cher qu'une fausse alerte).
#  OÙ : test rapide   .\local.ps1 -Script scripts\02_training.py -Rapide
#       puis GPU      .\job.ps1 -Script scripts\02_training.py -Flavor t4-small
#  DOC : https://huggingface.co/docs/transformers/tasks/sequence_classification
# =====================================================================================

import os


def verifier(condition, message_si_pas_bon, message_si_bon):
    if not condition:
        raise SystemExit(f"\n❌ PAS ENCORE BON : {message_si_pas_bon}\n")
    print(f"✅ {message_si_bon}")


HF_ORG = os.environ.get("HF_ORG", "ynov")
GROUPE = os.environ.get("GROUPE", "groupeA")
RESOURCE_GROUP_ID = os.environ.get("RESOURCE_GROUP_ID") or None
MODEL_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-{GROUPE}"
DATASET_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-dataset-{GROUPE}"
CHECKPOINT = "distilbert/distilbert-base-multilingual-cased"   # multilingue : lit l'anglais ET le français
LABELS = ["legitime", "phishing"]
MAXLEN = 256   # à remplacer par ton MAXLEN_CONSEILLE du script 01
TEST_RAPIDE = os.environ.get("TEST_RAPIDE") == "1"

# BLOC 1 · Charger le dataset (en test rapide : 64 / 32 / 32 exemples)
ds = None  # TODO
verifier(ds is not None, "Bloc 1 : charge ds.", "Bloc 1 OK")

# BLOC 2 · Tokeniser (truncation à MAXLEN)
ds_tok = None  # TODO
verifier(ds_tok is not None and "input_ids" in ds_tok["train"].column_names, "Bloc 2 : tokenise ds.", "Bloc 2 OK")

# BLOC 3 · Modèle à 2 classes (id2label / label2id avec LABELS)
model = None  # TODO
verifier(model is not None, "Bloc 3 : charge le modèle.", "Bloc 3 OK")

# BLOC 4 · Métriques : accuracy, f1, precision, recall (sklearn), et choisis bien la
#          métrique qui désigne le "meilleur" modèle (le sujet insiste sur le rappel)
calculer_metriques = None  # TODO
verifier(callable(calculer_metriques), "Bloc 4 : écris la fonction calculer_metriques(p).", "Bloc 4 OK")

# BLOC 5 · Repo dans le resource group (DONNÉ), puis TrainingArguments + Trainer + train
if not TEST_RAPIDE:
    from huggingface_hub import create_repo
    create_repo(MODEL_ID, exist_ok=True, resource_group_id=RESOURCE_GROUP_ID)
trainer = None  # TODO
verifier(trainer is not None and trainer.state.global_step > 0, "Bloc 5 : entraîne le modèle.", "Bloc 5 OK")

# BLOC 6 · Évaluation sur le test (prefix "test"), affichage F1 / rappel, publication si pas TEST_RAPIDE
resultats = None  # TODO
verifier(resultats is not None and "test_f1" in resultats, 'Bloc 6 : évalue sur le test (metric_key_prefix="test").', "Bloc 6 OK")
print(f"F1 test : {resultats['test_f1']:.3f} (objectif ≥ 0,85)")
