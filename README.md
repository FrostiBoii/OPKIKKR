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

### 2. Facebook-pagina koppelen ✅
Instagram @opkikkr is gekoppeld aan de (lege) Facebook-pagina *opkikkr*. Die is alleen nodig voor de koppeling; er wordt niets op Facebook geplaatst.

### 3. Meta-app en token (op de laptop)
1. **developers.facebook.com** → *My Apps* → **Create app** → kies een *Business*-app, naam "OPKIKKR".
2. In de app: product **Instagram** toevoegen → *API setup with Facebook login*.
3. **developers.facebook.com/tools/explorer** (Graph API Explorer): kies app OPKIKKR → *User Token* → voeg deze rechten toe:
   `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`, `pages_show_list`, `pages_read_engagement`, `business_management`
   → **Generate Access Token** → log in en selecteer pagina **opkikkr** en Instagram **@opkikkr**.
4. **developers.facebook.com/tools/debug/accesstoken**: plak het token → **Debug** → onderaan **Extend Access Token** → kopieer het lange token.
5. In de app: *App settings → Basic* → noteer **App ID** en **App Secret**.

### 4. Codes opslaan in GitHub
Repository → **Settings → Secrets and variables → Actions → New repository secret**:
| Naam | Waarde |
|---|---|
| `IG_TOKEN` | het lange token uit stap 3.4 |
| `FB_APP_ID` | App ID |
| `FB_APP_SECRET` | App Secret |
| `GH_PAT` | GitHub-toegangscode ✅ |

De app op je telefoon: open **https://frostiboii.github.io/OPKIKKR/** → *Instellingen* → plak de GitHub-toegangscode → *Opslaan* → *Toevoegen aan startscherm*. ✅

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

**Nooit iets overgeslagen**: posts die je niet beoordeelt gaan automatisch online (uit te zetten in de app); keur je iets af, dan springt een reservepost in.
**Muziek**: Reels krijgen automatisch trending muziek die Instagram voor automatisch plaatsen toestaat.

Kosten: €0 (GitHub Actions en Pages zijn gratis voor publieke repositories; de Instagram-API is gratis).
