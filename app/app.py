import gradio as gr
from transformers import pipeline

MODEL_ID = "datalab-comp-ynov/s03-detecteur-phishing-groupeA"  # à adapter
SEUIL = 0.5  # à remplacer par le seuil choisi dans 03_evaluation
clf = pipeline("text-classification", model=MODEL_ID, top_k=None, truncation=True)

def scores(texte):
    res = clf(texte)
    return res[0] if isinstance(res[0], list) else res

def predict(texte):
    s = next(r["score"] for r in scores(texte) if r["label"] == "phishing")
    verdict = "⚠️ Phishing probable" if s >= SEUIL else "✅ Message légitime"
    return f"{verdict} (score phishing {s:.0%}, seuil {SEUIL:.0%})"

gr.Interface(
    fn=predict,
    inputs=gr.Textbox(lines=5, label="Texte"),
    outputs=gr.Textbox(label="Verdict"),
    title="Détecteur de phishing en français",
    description="Repérer les mails ou SMS frauduleux. Analyse d'erreurs intéressante sur les faux positifs.",
    examples=["Votre colis est en attente, réglez 2 € de frais ici : [LIEN]", "Rappel : réunion d'équipe demain à 10 h en salle B12."],
).launch()
