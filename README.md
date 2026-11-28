# OPKIKKR ☀️

Automatisch Instagram-account **@opkikkr**: motivatie met humor, in het Nederlands.

**Zo werkt het**
1. Elke ochtend analyseert Claude de cijfers en maakt nieuwe posts voor de komende dagen.
2. Jij krijgt een melding en keurt de posts goed of af in de app: **https://frostiboii.github.io/OPKIKKR/**
3. Goedgekeurde posts worden op het geplande tijdstip automatisch geplaatst.
4. Statistieken worden 2× per dag opgehaald; de app toont wat werkt.

## Eenmalige installatie

### 1. GitHub Pages aanzetten
Repository → **Settings → Pages** → *Source*: **Deploy from a branch** → Branch **main**, map **/docs** → **Save**.

### 2. Instagram koppelen (Meta, op de laptop)
1. Ga naar **developers.facebook.com**, log in met het Facebook-account dat bij @opkikkr hoort en maak een ontwikkelaarsaccount aan.
2. **My Apps → Create app** → kies de use case voor **Instagram** (berichten en content beheren) → app type *Business* → naam bv. "OPKIKKR".
3. In de app: **Instagram → API setup with Instagram business login**.
4. Zorg dat deze rechten aan staan: `instagram_business_basic`, `instagram_business_content_publish`, `instagram_business_manage_insights`.
5. Bij *Generate access tokens*: **Add account** → log in met @opkikkr → **Generate token** → kopieer het token (60 dagen geldig, wordt daarna automatisch verlengd).

### 3. Token opslaan in GitHub
Repository → **Settings → Secrets and variables → Actions → New repository secret**
- Naam: `IG_TOKEN` · Waarde: het token uit stap 2

### 4. Toegangscode voor de app (en voor het verlengen van het token)
1. **github.com/settings/personal-access-tokens/new**
2. Naam `OPKIKKR`, vervaldatum 1 jaar, *Repository access*: **Only select repositories → OPKIKKR**
3. *Permissions → Repository*: **Contents: Read and write** en **Secrets: Read and write**
4. **Generate token** en kopieer hem.
5. Sla hem op als secret `GH_PAT` (zoals in stap 3).
6. Open de app op je telefoon → **Instellingen** → plak de code → **Opslaan** → zet de app op je beginscherm (*Toevoegen aan startscherm*).

### 5. Testen
Repository → **Actions** → *Statistieken ophalen* → **Run workflow**. Groen vinkje = koppeling werkt.

## Onderdelen
| Map/bestand | Wat |
|---|---|
| `docs/` | de goedkeur-app + alle afbeeldingen/video's (GitHub Pages) |
| `data/queue.json` | alle (geplande) posts |
| `data/decisions/` | jouw goedkeuringen/afkeuringen |
| `data/stats.json` | cijfers |
| `data/reports/` | dagupdates |
| `tools/` | scripts voor maken, plaatsen en meten |
| `.github/workflows/` | automatisch plaatsen (elke 10 min), statistieken (2× per dag), token verlengen (wekelijks) |
| `CLAUDE.md` | werkwijze voor de dagelijkse AI-taak |

Kosten: €0 (GitHub Actions en Pages zijn gratis voor publieke repositories; de Instagram-API is gratis).
