# Données FR à collecter (50 minimum)

`messages_fr.csv` : une ligne par message, colonnes `text`, `label` (`phishing` ou `legitime`), `source` (sms, mail, exemple_fictif...).

Règles d'anonymisation (obligatoires avant tout commit) :
- Noms, prénoms → `[NOM]`, adresses mail → `[EMAIL]`, téléphones → `[TEL]`
- Liens réels → `[LIEN]`, noms de banques ou d'entreprises réelles → `[BANQUE]`, `[ENTREPRISE]`
- Aucun message perso ou pro réel non anonymisé. `00_dataset` signale les lignes suspectes.
- Viser un équilibre phishing / légitime, et des messages légitimes "proches" (livraison, banque) pour tester les faux positifs.

Les 4 lignes `exemple_fictif` sont là pour montrer le format : les garder ou les supprimer.
