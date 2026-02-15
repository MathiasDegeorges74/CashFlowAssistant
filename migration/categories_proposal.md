# Step 2 — Canonical Category Model (v2)

*Updated after user feedback and workbook name harmonization.*

## Design Principles

- **French names** preserved — user's native language
- **Title Case** consistently applied
- **3 transaction types**: `expense`, `income`, `transfer`
- **Sub-types**: `fix` (recurring predictable), `variable` (necessary but varying), `exceptionnel` (discretionary/one-off)
- **Labels**: user-friendly cross-cutting tags (e.g. Logement, Santé, Transport) — orthogonal to type/sub_type, used for filtering and dashboard grouping
- Stable **slug** for code/DB use
- Each category retains its **colour hex** from the legacy system

### Labels inventory

| Label            | Applies to                                                        |
|------------------|-------------------------------------------------------------------|
| Logement         | Loyer, Eau, Électricité, Box, Assu Hab, Téléphone, Resp Civ      |
| Banque           | Cotisation Banque                                                 |
| Épargne          | Virement PEL, Remboursement Prêt, Gestion Retrait, Gestion Dépôt |
| Alimentation     | Courses, Restaurant Universitaire                                 |
| Transport        | Essence, Péage & Parking, Assurance Auto, Entretien, Frais Dépl. |
| Santé            | Pharmacie, Médecin, Lentilles                                    |
| Impôts           | Impôts                                                            |
| Divers           | Divers                                                            |
| Sorties          | Cadeau, Restaurant & Sorties, Bar & Soirées                       |
| Shopping         | Fringues                                                          |
| Vacances         | Vacances                                                          |
| Loisirs          | Loisir, Sport                                                     |
| Voiture Loisir   | Voiture Loisir, Pièces & Modifications                            |
| Exceptionnel     | Exceptionnel, Amendes                                             |
| Professionnel    | Frais Professionnels                                              |
| Salaire          | Salaire                                                           |
| Revenus Annexes  | Lydia, BlaBlaCar                                                  |
| Remboursements   | Remb Mutuelle, Remb Cadeau, Remb Frais                            |
| Aides            | Bourse                                                            |
| DAB              | Retraits (DAB)                                                    |
| Virements        | Retrait Salaire                                                   |

---

## Changes Applied to Workbook

The user harmonized names across Couleurs, CACUL CHQ 08 & TABLEAU DE BORD:

| Before                | After                 | Sheet(s) changed      |
|-----------------------|-----------------------|-----------------------|
| Loisir Sport (CACUL)  | Loisir                | CACUL 31              |
| ISAT (CACUL)          | Sport                 | CACUL 32              |
| courses (CACUL/etc)   | Course                | CACUL 28              |
| Blabla (TDB/CACUL)    | BlaBlaCar             | CACUL 59, TDB 64      |
| Derenflouement        | GESTION RETRAIT       | CACUL 56              |
| Renflouement          | GESTION DEPOT         | CACUL 65              |

---

## Master Category Table

### Expenses — Fix

Recurring predictable amounts — rent, bills, subscriptions, loan payments.

| slug                  | canonical_name            | colour_hex | sub_type | label     | legacy_label          | cacul_row |
|-----------------------|---------------------------|------------|----------|-----------|---------------------- |-----------|
| loyer                 | Loyer                     | FF0000     | fix      | Logement  | loyer                 | 20        |
| eau                   | Eau                       | C00000     | fix      | Logement  | eau (SAUR)            | 21        |
| electricite           | Électricité               | 773F19     | fix      | Logement  | edf                   | 22        |
| internet              | Internet / Box            | B25E25     | fix      | Logement  | Box                   | 23        |
| assurance_habitation  | Assurance Habitation      | ED7D31     | fix      | Logement  | Assu hab              | 24        |
| telephone             | Téléphone                 | F4B183     | fix      | Logement  | portable              | 25        |
| responsabilite_civile | Responsabilité Civile     | F8CBAD     | fix      | Logement  | Resp civ              | 26        |
| cotisation_banque     | Cotisation Banque         | FBE5D6     | fix      | Banque    | Cotis Bq              | 27        |
| virement_pel          | Virement PEL              | DBDBDB     | fix      | Épargne   | Virement PEL          | 49        |
| remboursement_pret    | Remboursement Prêt        | C9C9C9     | fix      | Épargne   | Remboursement pret    | 50        |

### Expenses — Variable

Necessary but amount varies — groceries, fuel, health, daily transport.

| slug                     | canonical_name            | colour_hex | sub_type | label         | legacy_label          | cacul_row |
|--------------------------|---------------------------|------------|----------|---------------|---------------------- |-----------|
| courses                  | Courses                   | 00B0F0     | variable | Alimentation  | Course                | 28        |
| restaurant_universitaire | Restaurant Universitaire  | 4474A0     | variable | Alimentation  | resto U               | 30        |
| essence                  | Essence                   | 806000     | variable | Transport     | Essence               | 42        |
| peage_parking            | Péage & Parking           | BF9000     | variable | Transport     | Péage et Parking      | 43        |
| assurance_auto           | Assurance Auto            | FFC000     | variable | Transport     | Assurance             | 44        |
| entretien_voiture        | Entretien Voiture         | FFD966     | variable | Transport     | Entretien             | 45        |
| frais_deplacement        | Frais Déplacement         | B4C7E7     | variable | Transport     | Frais deplacement     | 35        |
| pharmacie                | Pharmacie                 | E7E6E6     | variable | Santé         | pharmacie             | 39        |
| medecin                  | Médecin                   | ADADAD     | variable | Santé         | médecin               | 40        |
| lentilles                | Lentilles                 | 747373     | variable | Santé         | lentilles             | 41        |
| impots                   | Impôts                    | 223962     | variable | Impôts        | Impots                | 52        |
| divers                   | Divers                    | DEEBF7     | variable | Divers        | Divers                | 34        |

### Expenses — Exceptionnel

Discretionary, one-off, nice-to-have — leisure, gifts, holidays, hobbies.

| slug                  | canonical_name            | colour_hex | sub_type      | label            | legacy_label               | cacul_row |
|-----------------------|---------------------------|------------|---------------|------------------|----------------------------|-----------|
| cadeau                | Cadeau                    | F5F5F5     | exceptionnel  | Sorties          | Cadeau                     | 36        |
| resto_sorties         | Restaurant & Sorties      | 2E4E6B     | exceptionnel  | Sorties          | resto et sortie bouffe     | 29        |
| bar_soirees           | Bar & Soirées             | BDD7EE     | exceptionnel  | Sorties          | Bar Boite Soirées          | 33        |
| fringues              | Fringues                  | 0070C0     | exceptionnel  | Shopping         | Fringues                   | 47        |
| vacances              | Vacances                  | FFFFFF     | exceptionnel  | Vacances         | vacances                   | 48        |
| loisir                | Loisir                    | 5B9BD5     | exceptionnel  | Loisirs          | Loisir                     | 31        |
| sport                 | Sport                     | 9DC3E6     | exceptionnel  | Loisirs          | Sport                      | 32        |
| voiture_loisir        | Voiture Loisir            | FFE699     | exceptionnel  | Voiture Loisir   | Voiture loisir             | 46        |
| pieces_modifs         | Pièces & Modifications    | FFF2CC     | exceptionnel  | Voiture Loisir   | Piece et modif             | 53        |
| exceptionnel          | Exceptionnel              | FAFAFA     | exceptionnel  | Exceptionnel     | Exeptionnel                | 55        |
| amendes               | Amendes                   | 8FAADC     | exceptionnel  | Exceptionnel     | amende                     | 54        |
| frais_pro             | Frais Professionnels      | DAE3F3     | exceptionnel  | Professionnel    | frais pro                  | 51        |

### Income

| slug                  | canonical_name            | colour_hex | sub_type      | label              | legacy_label          | cacul_row |
|-----------------------|---------------------------|------------|---------------|--------------------|-----------------------|-----------|
| salaire               | Salaire                   | 00B050     | fix           | Salaire            | Salaire               | 61        |
| lydia                 | Lydia                     | 548235     | variable      | Revenus Annexes    | Lydia                 | 58        |
| blablacar             | BlaBlaCar                 | A9CE91     | variable      | Revenus Annexes    | BlaBlaCar             | 59        |
| remb_mutuelle         | Remboursement Mutuelle    | C6DEB5     | variable      | Remboursements     | Remb Mutuelle         | 60        |
| bourse                | Bourse                    | FFFF00     | exceptionnel  | Aides              | Bourse                | 62        |
| remb_cadeau           | Remboursement Cadeau      | 70AD47     | exceptionnel  | Remboursements     | Remb Cadeau           | 63        |
| remb_frais            | Remboursement Frais       | E2EFDA     | exceptionnel  | Remboursements     | Remb Frais            | 64        |

### Transfers

| slug                  | canonical_name            | colour_hex | sub_type | label          | legacy_label          | cacul_row |
|-----------------------|---------------------------|------------|----------|----------------|-----------------------|-----------|
| retraits              | Retraits (DAB)            | F1F0F0     | —        | DAB            | Retraits              | 37        |
| retrait_salaire       | Retrait Salaire           | 335693     | —        | Virements      | retrait salaire       | 38        |
| gestion_retrait       | Gestion Retrait           | 002060     | —        | Épargne        | GESTION RETRAIT       | 56        |
| gestion_depot         | Gestion Dépôt             | 7030A0     | —        | Épargne        | GESTION DEPOT         | 65        |

---

## Super-Category Groupings (for dashboard display)

```
DÉPENSES
├── Frais Fixes (expense.fix)
│   ├── Loyer
│   ├── Eau
│   ├── Électricité
│   ├── Internet / Box
│   ├── Assurance Habitation
│   ├── Téléphone
│   ├── Responsabilité Civile
│   ├── Cotisation Banque
│   ├── Virement PEL
│   └── Remboursement Prêt
│
├── Frais Variables (expense.variable)
│   ├── Courses
│   ├── Restaurant Universitaire
│   ├── Essence
│   ├── Péage & Parking
│   ├── Assurance Auto
│   ├── Entretien Voiture
│   ├── Frais Déplacement
│   ├── Pharmacie
│   ├── Médecin
│   ├── Lentilles
│   ├── Impôts
│   └── Divers
│
└── Frais Exceptionnels (expense.exceptionnel)
    ├── Cadeau
    ├── Restaurant & Sorties
    ├── Bar & Soirées
    ├── Fringues
    ├── Vacances
    ├── Loisir
    ├── Sport
    ├── Voiture Loisir
    ├── Pièces & Modifications
    ├── Exceptionnel
    ├── Amendes
    └── Frais Professionnels

REVENUS
├── Revenus Fixes (income.fix)
│   └── Salaire
│
├── Revenus Variables (income.variable)
│   ├── Lydia
│   ├── BlaBlaCar
│   └── Remboursement Mutuelle
│
└── Revenus Exceptionnels (income.exceptionnel)
    ├── Bourse
    ├── Remboursement Cadeau
    └── Remboursement Frais

GESTION (transfer)
├── Retraits (DAB)
├── Retrait Salaire
├── Gestion Retrait
└── Gestion Dépôt
```

---

## Computed Aggregates (mirroring legacy TDB)

These are **not stored** — computed at query time from the categories above:

| Aggregate                       | Formula                                      |
|---------------------------------|----------------------------------------------|
| Total Frais Fixes               | SUM(expense.fix)                             |
| Total Frais Variables           | SUM(expense.variable)                        |
| Total Frais Exceptionnels       | SUM(expense.exceptionnel)                    |
| **Total Frais**                 | fix + variable + exceptionnel                |
| Total Revenus Fixes             | SUM(income.fix)                              |
| Total Revenus Variables         | SUM(income.variable)                         |
| Total Revenus Exceptionnels     | SUM(income.exceptionnel)                     |
| **Total Revenus**               | fix + variable + exceptionnel                |
| Total Gestion                   | SUM(transfer)                                |
| **Balance**                     | Total Revenus + Total Frais                  |
| **Balance + Gestion**           | Balance + Total Gestion                      |
| Solde                           | Previous Solde + Balance + Gestion           |

---

## Summary of Counts

| Type     | Sub-type     | Count |
|----------|--------------|-------|
| expense  | fix          | 10    |
| expense  | variable     | 12    |
| expense  | exceptionnel | 12    |
| income   | fix          | 1     |
| income   | variable     | 3     |
| income   | exceptionnel | 3     |
| transfer | —            | 4     |
| **Total**|              | **45**|

---

## Payment Methods

16 distinct payment methods extracted from the first line of each transaction description.

| Method                        | Description (FR)                        |
|-------------------------------|-----------------------------------------|
| PAIEMENT PAR CARTE            | Paiement par carte bancaire             |
| PRELEVEMENT                   | Prélèvement automatique                 |
| VIREMENT EN VOTRE FAVEUR      | Virement reçu (salaire, remboursements) |
| COTISATION                    | Cotisation bancaire                     |
| VIREMENT EMIS                 | Virement émis vers un tiers             |
| REMBOURSEMENT DE PRET         | Échéance de remboursement de prêt       |
| RETRAIT AU DISTRIBUTEUR       | Retrait DAB                             |
| RETRO A TITRE COMMERCIAL      | Rétrocession / geste commercial         |
| AVOIR                         | Avoir / annulation d'opération          |
| INTERETS CREDITEURS           | Intérêts créditeurs                     |
| REMISE DE CHEQUE              | Dépôt de chèque                         |
| CHEQUE EMIS                   | Chèque émis                             |
| REGUL OPE DEBITRICES          | Régularisation d'opérations débitrices  |
| RETRAIT MUR D'ARGENT          | Retrait mur d'argent (autre banque)     |
| VERSEMENT D'ESPECES           | Dépôt d'espèces                         |
| VIREMENT RECU                 | Virement reçu (variante)                |

*Transaction counts per method are personal data — see Stats/summary.txt in the local data folder.*
