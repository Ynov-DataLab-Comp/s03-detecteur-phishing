# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "datasets",
#     "pandas",
#     "transformers",
#     "sentencepiece",
#     "protobuf",
# ]
# ///
#
# =====================================================================================
#  S03 · Détecteur de phishing · SCRIPT 01 : EXPLORATION
#  Niveau d'aide : LÉGER
# =====================================================================================
#  OÙ : en LOCAL     .\local.ps1 -Script scripts\01_exploration.py
#  (le dataset doit avoir été publié par le script 00)
# =====================================================================================

import os


def verifier(condition, message_si_pas_bon, message_si_bon):
    if not condition:
        raise SystemExit(f"\n❌ PAS ENCORE BON : {message_si_pas_bon}\n")
    print(f"✅ {message_si_bon}")


HF_ORG = os.environ.get("HF_ORG", "ynov")
GROUPE = os.environ.get("GROUPE", "groupeA")
DATASET_ID = f"{HF_ORG}/datalab-s03-detecteur-phishing-dataset-{GROUPE}"
CHECKPOINT = "distilbert/distilbert-base-multilingual-cased"


# BLOC 1 · Charger votre dataset depuis le Hub, afficher sa structure
ds = None  # TODO
verifier(ds is not None, "Bloc 1 : charge DATASET_ID dans ds.", "Bloc 1 OK")

# BLOC 2 · Tableau croisé label x langue pour chaque split
#   Question pour l'analyse : y a-t-il assez de phishing FR dans le test pour conclure quelque chose ?
tableau = None  # TODO (piste : pandas.crosstab sur ds[split].to_pandas())
verifier(tableau is not None, "Bloc 2 : construis le tableau croisé.", "Bloc 2 OK")
print(tableau)

# BLOC 3 · Longueur en tokens (tokenizer de CHECKPOINT) : quel MAXLEN choisir pour le script 02 ?
MAXLEN_CONSEILLE = None  # TODO : une valeur qui couvre ~95 % des messages
verifier(MAXLEN_CONSEILLE is not None, "Bloc 3 : choisis MAXLEN_CONSEILLE à partir des longueurs.", f"Bloc 3 : MAXLEN conseillé = {MAXLEN_CONSEILLE}")

# BLOC 4 · Lire 5 phishing et 5 légitimes FR : qu'est-ce qui les distingue ? (urgence, lien, argent...)
#   Les messages légitimes "qui ressemblent" à du phishing (banque, livraison) seront les faux positifs.
# TODO

print("🎉 Note tes observations dans docs/analyse.md.")
