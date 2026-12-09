# Cahier des charges · S03 Détecteur de phishing en français

- **Groupe** :
- **Membres** :
- **Validé par le directeur de labo le** :

## Contexte
Un service informatique veut un filtre qui signale les messages suspects avant que les utilisateurs cliquent.

## Objectif
Fine-tuner un modèle qui classe un message en légitime ou phishing, en français.

## Périmètre
| Dans le périmètre | Hors périmètre |
|---|---|
| Texte du message uniquement, classification binaire, démo Gradio | Analyse des liens et pièces jointes, intégration dans une messagerie |

## Données
Base publique `ucirvine/sms_spam` (Hub, anglais, 5 574 SMS, ham / spam) + au moins 50 messages FR collectés et anonymisés par le groupe (`data/messages_fr.csv`). Dataset final publié sur le Hub.

## Solution technique
| | |
|---|---|
| Modèle de base | `distilbert/distilbert-base-multilingual-cased` |
| Techniques | Trainer |
| Métrique | F1, précision, rappel |
| Démo | Space Gradio |

## Critères de réussite
- [ ] F1 ≥ 0,85 sur le jeu de test
- [ ] Rappel priorisé et seuil justifié
- [ ] Analyse des faux positifs

## Découpage
| Demi-journée | Contenu |
|---|---|
| 1 | Analyse du sujet et validation du cahier des charges, constitution du dataset (public + 50 exemples FR anonymisés), premier fine-tuning |
| 2 | Évaluation, choix du seuil précision / rappel, model card, publication et Space, REX et mémoire technique |

## Points d'attention
- Aucun vrai message perso ou pro non anonymisé dans le dataset publié.

## Répartition des rôles
| Membre | Rôle principal | Notebook / fichier |
|---|---|---|
| | | |
| | | |
| | | |
