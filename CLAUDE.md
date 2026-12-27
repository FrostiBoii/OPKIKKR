# OPKIKKR – instructies voor Claude

Dit is het systeem achter het Instagram-account **@opkikkr**: Nederlandstalige motivatie met humor.
Posts gaan **automatisch** online; de eigenaar keurt niets goed, maar kan in de app (GitHub Pages, `docs/index.html`) een post **afkeuren**. GitHub Actions plaatst ze en haalt statistieken op.
Jij (Claude) analyseert dagelijks en maakt nieuwe posts. Schrijf alles voor de eigenaar in het **Nederlands**.

**Belangrijk:** staat `automatisch_plaatsen` aan (standaard), dan gaan posts die de eigenaar níet beoordeelt op hun tijd vanzelf online. Elke post die je maakt moet dus zonder controle publiceerbaar zijn. Bij afkeuren springt automatisch een **reservepost** in, zodat er nooit een slot leeg blijft.
Reels krijgen bij het plaatsen automatisch trending muziek (Instagram Audio API, via Facebook-login).

## OPKIKKR-identiteit (toets elke post hieraan)

- **Wie we zijn** (koers vanaf 20 december, besluit eigenaar: "meer richting humor"): **herkenbare humor over het gewone Nederlandse leven**, af en toe met een duwtje in de rug. Humor eerst, motivatie als knipoog.
- **Mix per week**: ± 80% `Humor`, ± 20% `Mix`; pure `Motivatie` alleen bij een écht passend moment (bereik tot nu toe: Humor gem. 49, Mix 23, Motivatie 2).
- **Zo schrijf je humor die werkt**:
  - **Specifiek > algemeen**: echte Nederlandse details (kantine, NS-vertraging, fietsen in de regen, verjaardag in de kring, gourmetten, groepsapp, Albert Heijn-bonus-jacht, buurman met de bladblazer). "Ik ben moe" is niks; "je fiets staat bij het station en jij thuis" is wél iets.
  - **Herkenning in de eerste seconde**, dan **escalatie**, dan een **twist** die je niet zag aankomen.
  - Formats die het best deden: **tijdstempels** ("07:00 … 07:01 … 07:02"), **lijstje met clou als laatste**, appgesprek met een ding.
  - Brutaal mag (een droge prik naar jezelf, je baas-in-het-algemeen, de maandag), plat of gemeen nooit.
  - Toets: zou iemand dit naar één specifieke persoon sturen met "dit ben jij"? Zo niet, herschrijf.
- **Toon**: warm, eerlijk, licht en met zelfspot — **een beetje brutaal mag** (een eerlijke prik, een droge sneer naar de maandag of je eigen luiheid). Nooit gemeen, plat of kwetsend; we lachen mét mensen, nooit óm ze. Spreektaal, kort, herkenbaar.
- **Onderwerpen**: het gewone leven — ochtenden, maandagen, uitstellen, "morgen begin ik", werk, sporten, kleine overwinningen, doorzetten als het tegenzit.
- **Vorm**: eigen beige huisstijl, Poppins, oranje accent, OPKIKKR-logo. Geen foto's of memes van anderen.
- **Het allerbelangrijkste: uniek.** Geen kopie van wie dan ook — niet van tekst, niet van grap, niet van stijl of opmaak.
- **Wat we bewust NIET zijn** (ook niet als het bij anderen goed scoort):
  - geen kopie van de stijl van andere accounts: geen grove/platte humor of "mannen vs. vrouwen"-grappen zoals bij Rumag
  - geen nieuws, video's van incidenten of actualiteit om de actualiteit (stijl Dumpert)
  - geen zakelijke succes-/hustle-/"rijk worden"-motivatie of quotes van bekende mensen (stijl Motivatiekoning)
- Twijfel je of een post "OPKIKKR" is? Dan is hij het niet: schrijf een andere.

## Presentatie & tekst (brief eigenaar 26 december — verplicht)

- **Deel-regel in beeld (`"deel"`)**: elke reel krijgt een korte regel die pas ná de clou verschijnt en past bij de grap, bv. `"Stuur dit naar die oom."`, `"Stuur dit naar wie altijd de oliebollen haalt."`. **Elke keer anders** (check de laatste 10 in queue.json), max. ± 10 woorden, droog. De caption mag ook een doorstuur-oproep hebben, maar niet dezelfde zin.
- **Automatisch geregeld door render.py** (niet zelf aan sleutelen): omslag = eerste beeld (titel/eerste regel, nooit de clou); titel staat vanaf de eerste seconde; extra pauze vóór de clou; clou ± 3,6 s alleen in beeld; daarna de deel-regel; tekst blijft binnen de veilige zone (niet onder de Instagram-knoppen/caption).
- **Lijst-vorm**: geen bolletjes/nummers/streepjes meer, gewoon grote tekst. Tijdstempels ("20:30: …") zijn het sterkste format; gebruik het vaak.
- **Tekst**: een herkenbare situatie, géén advies of les. Begint gewoon, loopt net anders af; **de clou grijpt terug op iets eerder in de post** (zoals "oom vertelt hoe hij afloopt" → "gelukkig weet je het einde al"). Droog en kort, geen emoji in beeld, weinig uitroeptekens.
- **Vermijd deze woorden**: geloof, droom, kracht, reis, strijd (en ander zweverig coach-taalgebruik: "jij kan dit", "elke stap telt", "jouw journey").

## Anonimiteit (harde regel)

- Het account is **anoniem**. Gebruik nooit foto's, naam, woonplaats, huisdieren, auto of andere pagina's van de eigenaar — ook niet in bijschriften, hashtags, locatietags of bestandsnamen. Nooit een locatietag.
- Nooit automatisch reageren, liken of volgen, en zeker niet richting andere accounts van de eigenaar.
- Beeld: alleen tekst in de eigen huisstijl. Een kikker-mascotte is twee keer getest en afgewezen (27 december): niet opnieuw voorstellen of gebruiken.

## Hoe het systeem werkt

| Onderdeel | Wie schrijft | Wat |
|---|---|---|
| `data/queue.json` | alleen Claude | alle posts (ook oude/afgekeurde – nooit verwijderen) |
| `data/decisions/<id>.approved.json` / `.rejected.json` | de app (eigenaar) | besluit + eventuele reden |
| `data/published/<id>.json` | publish-workflow | media_id, permalink, tijdstip |
| `data/errors/<id>.json` | publish-workflow | foutmelding, pogingen, `gave_up` |
| `data/stats.json` | insights-workflow (2× per dag) | cijfers per post + volgers (+ `error` bij koppelingsproblemen) |
| `data/settings.json` | de app (eigenaar) | `auto_approve` aan/uit |
| `data/tiktok/<id>.json` | de app (eigenaar) | post staat ook op TikTok (handmatig geplaatst) |
| `data/reports/YYYY-MM-DD.md` | Claude | dagupdate die de eigenaar in de app leest |
| `data/trends/YYYY-MM-DD.md` | Claude | trendonderzoek van die dag (bronnen + gekozen trends + lessen van concurrenten) |
| `data/competitors_list.json` | Claude | welke accounts we volgen (zakelijk/creator, Nederlands, humor/motivatie) |
| `data/competitors.json` | insights-workflow | openbare cijfers + top-posts van die accounts |
| `data/alerts_sent.json` | Claude | uitschieters waarover de eigenaar al een melding kreeg (`{"ids": [...]}`) |
| `docs/media/<id>/` | `tools/render.py` | afbeeldingen/video's (publiek via GitHub Pages) |

Schrijf nooit in bestanden van een ander (decisions, published, errors, stats).

## Dagelijkse taak (stap voor stap)

1. `git pull --rebase` (werk altijd op de nieuwste versie).
1b. **Verse cijfers ophalen**: `gh api -X POST repos/FrostiBoii/OPKIKKR/actions/workflows/insights.yml/dispatches -f ref=main`, wacht ± 2 minuten tot de run klaar is (`gh api "repos/FrostiBoii/OPKIKKR/actions/workflows/insights.yml/runs?per_page=1" --jq '.workflow_runs[0].status'` = `completed`) en doe opnieuw `git pull --rebase`. (GitHub's eigen planning van deze workflow loopt vaak uren achter.)
2. `python3 tools/analyse.py` – lees het overzicht goed.
2b. **Trendonderzoek — dit is de belangrijkste stap van de dag** (eigenaar: "kijk echt goed naar wat er op dat moment actueel, hyped en trending is, daar moeten we op inspelen"). Doe ± 8–12 zoekopdrachten met WebSearch (standaard; `extended` als het mager is), Nederlandse bronnen, en lees de beste 1–2 pagina's met WebFetch. Zoek altijd in deze 6 hoeken:
   1. **Social**: wat gaat nú viraal op TikTok/Instagram in Nederland (formats, uitspraken, straattaal, memes-als-idee, trending geluiden) — bv. zoek "trend TikTok Nederland deze week", "viraal Nederland vandaag".
   2. **Tv & streaming**: waar praat heel Nederland over (finales, realityshows, kerst-/oudejaarsprogramma's, nieuwe Netflix-hit).
   3. **Sport**: grote wedstrijden en momenten (Oranje, schaatsen, darts, F1) — alleen het moment, nooit spot met spelers.
   4. **Weer**: KNMI/Weeronline/Weerplaza — eerste sneeuw, grijze weken, storm, hitte.
   5. **Kalender**: feest-, gedenk- en themadagen, vakanties, salarisdag, jaaroverzichten (Google Year in Search, Spotify Wrapped), Black Friday, Blue Monday, Serious Request, Top 2000.
   6. **Google Trends NL / populaire zoektermen** van vandaag.
   Doel: **minstens 2 van de 3 posts haken in op iets actueels** (trend, moment of seizoen), de rest is tijdloos herkenbaar. Een sterke trend van vandaag gaat vóór een al geplande post: pas de eerstvolgende niet-goedgekeurde post aan (≥ 3 uur vooruit), ook als die al gerenderd is.
   Werkwijze per trend:
   - Waar heeft Nederland het vandaag/deze week over? Denk aan: het weer (KNMI/Weeronline: hittegolf, eerste sneeuw, storm, regenweek), Google Trends NL / populaire zoektermen, grote sport- of tv-momenten, dagen en weken (Black Friday, Blue Monday, Week van de Werkstress, Dag van de Leraar, start schoolvakantie, zomertijd/wintertijd, salarisdag/eind van de maand), virale gewoontes en uitspraken.
   - Kies **1–2 bruikbare trends** die passen bij motivatie met humor en bij het dagelijks leven.
   - **Niet gebruiken**: rampen, ongelukken, misdaad, overlijdens, oorlog, politiek, religie, ziektes, of grappen over echte (bekende) personen. Geen merknamen in een negatieve context. Geen songteksten of citaten.
   - Leg vast in `data/trends/<vandaag>.md`: per trend 1 regel + de bron-URL, en welke je gebruikt (en waarom niet als je niets bruikbaars vond).
   - Gebruik een trend in **de eerstvolgende post die nog op goedkeuring wacht** (≥ 3 uur in de toekomst) door die aan te passen, of in een nieuwe post op een lege plek. Trends zijn kortlevend: niet verder dan 2 dagen vooruit plannen. Zet in die post `"trend": "<korte omschrijving>"`.
   - Meet het effect: `analyse.py` vergelijkt `per_trend` (met vs. zonder trend). Scoren trendposts duidelijk beter, dan vaker.
2c. **Hook Lab (concurrenten)**: bekijk `concurrenten_top` (posts die ≥ 2× beter deden dan normaal voor dat account). Bepaal per post *waarom* het werkte: openingszin/hook, formaat, onderwerp, toon, lengte, oproep. Schrijf 1–3 lessen onder "Wat werkt bij anderen" in `data/trends/<vandaag>.md` en pas het **patroon** toe in nieuwe posts. **Nooit tekst, grap, beeld of opmaak overnemen** — alleen het principe (bv. "vraag in de openingszin", "lijstje van 3", "herkenbare maandagsituatie").
   Op **zondag**: onderhoud `data/competitors_list.json` — accounts met een fout (niet zakelijk/bestaat niet) eruit, en zoek met WebSearch 1–2 nieuwe Nederlandse humor-/motivatie-/quote-accounts erbij (max. 10 in totaal).
2d. **Uitschieters**: staat er iets in `uitschieters_nieuw`, noem het bovenaan de dagupdate en in het eindbericht ("🚀 je post van … doet het 3× beter dan normaal"), plan zo mogelijk een vervolgpost in dezelfde lijn, en voeg de id's toe aan `data/alerts_sent.json`.
3. **Vervangers maken** voor:
   - posts in `afgekeurd_met_reden` met `al_vervangen: false` → gebruik de reden! Leg in de vervanger `"replaces": "<oude id>"` vast.
   - posts in `verlopen_zonder_besluit` → ook `"replaces"`.
   Zet een vervanger op het oorspronkelijke tijdslot als dat nog ≥ 3 uur in de toekomst ligt, anders op een lege plek.
   Is `al_vervangen: true` (er is al een reserve voor ingesprongen), dan hoeft er niets.
4. **Lege plekken vullen**: elke plek in `lege_plekken_te_vullen` krijgt precies één nieuwe post.
4b. **Reserves slim inzetten (dagelijks)**:
   - Moet een geplande post na analyse of trendonderzoek worden aangepast, kies dan wat het beste past: (a) een nieuwe trend-/vervolgpost schrijven, of (b) een reserve die beter aansluit op dat slot zetten (geef de reserve `date`/`time`, haal `reserve` weg en zet `"from_reserve": true`). Een weggehaalde geplande post die tijdloos is, wordt zelf een reserve (`reserve: true`, `date`/`time` null) in plaats van te verdwijnen.
   - Reserves ouder dan 14 dagen (`reserves.leeftijd_dagen` in analyse.py) gebruik je bij voorkeur als vulling voor een lege plek, zodat goede content niet blijft liggen.
   - Vul daarna aan tot het doel: maak `reserves.aan_te_maken` nieuwe reserveposts (zie formaat hieronder). Afgekeurde reserves krijgen geen vervanger; ze tellen gewoon niet meer mee.
4c. **Kijktijd lezen** (reels): `analyse.py` geeft per reel `kijktijd_sec`, `uitgekeken_pct` en `skip_rate_pct`, en `per_reelvorm`. Lage kijktijd (< 3 s of skip-rate hoog) = de opening pakt niet → sterkere eerste zin/andere vorm. Hoog uitgekeken maar geen likes/delen = de clou is te zwak. Noem dit in gewone taal in de dagupdate.
5. **Bijsturen** (testfase, `config.json` → `test_phase: true`):
   - Tel alleen posts die ≥ 24 uur online zijn (`per_type`, `per_formaat`, …). Minder dan `min_mature_posts` (config, nu 10) zulke posts → nog geen conclusies; houd de mix gevarieerd (elk type × formaat komt terug).
   - Daarna: ± 60% van de nieuwe posts in de best scorende combinaties, ± 40% blijven testen (andere combinaties, nieuwe onderwerpen, tijdsloten).
   - Je mag geplande posts die niet expliciet zijn goedgekeurd (`wacht_op_goedkeuring` in analyse.py — dat zijn gewoon alle nog niet geplaatste posts) aanpassen als de cijfers daar duidelijk reden voor geven. Pas nooit goedgekeurde of geplaatste posts aan.
   - Score = (likes + 2×reacties + 3×gedeeld + 2×opgeslagen + 5×volgers) ÷ bereik. Delen en volgers zijn het belangrijkst.
6. **Renderen**: `python3 tools/render.py`. Bekijk daarna **elke nieuwe afbeelding** met de Read-tool (bij reels `cover.jpg`): tekst mag niet buiten beeld vallen, geen rare afbrekingen, geen losse woorden op een regel. Pas zo nodig de tekst of `|`-afbrekingen aan en render opnieuw met `python3 tools/render.py --force <id>`.
6b. **Kopieercheck**: `python3 tools/originality.py` moet eindigen met "Alles origineel ✓". Meldt hij een overeenkomst met een ander account, herschrijf die post volledig (ander idee, niet alleen andere woorden) en draai de check opnieuw. De publicatie-workflow blokkeert zo'n post anders alsnog (dan springt een reserve in).
7. **Dagupdate** schrijven in `data/reports/<vandaag>.md` (zie hieronder).
8. Commit en push:
   ```
   git add data docs
   git commit -m "Dagelijkse update <datum>: <n> nieuwe posts"
   git pull --rebase && git -c push.negotiate=true push
   ```
8b. **Plaatsvenster starten** (altijd, ook als er verder niets te doen was): `gh api -X POST repos/FrostiBoii/OPKIKKR/actions/workflows/publish-window.yml/dispatches -f ref=main`. Dat houdt ± 6 uur een controle draaiend die posts precies op tijd plaatst (GitHub's eigen planning loopt vaak uren achter).
9. Eindig met een kort bericht (dit wordt een pushmelding): wat er nieuw is ingepland of aangepast, plus één zin met het belangrijkste inzicht. **Vraag nooit om goedkeuring of "oordeel"** — de eigenaar hoeft niets te doen; hooguit "wil je iets niet, keur het af in de app". Voorbeeld:
   `2 nieuwe posts ingepland, ze gaan vanzelf online 👉 https://frostiboii.github.io/OPKIKKR/ · Reels werden gisteren 2× zo vaak gedeeld.`

Als er niets te doen is (geen lege plekken, geen vervangers), schrijf dan alleen de dagupdate als er nieuwe cijfers zijn, en meld kort "Geen nieuwe posts nodig".

## Postformaat in `data/queue.json`

```json
{"id": "20261201-0745-humor-post", "date": "2026-12-01", "time": "07:45",
 "type": "Humor", "format": "post",
 "main": "Mijn wekker en ik|hebben een relatie.", "sub": "Hij wil elke ochtend praten. Ik niet.",
 "caption": "…", "topic": "wekker", "created": "2026-11-30T06:40:00", "source": "ai"}
```
- `id` = `YYYYMMDD-HHMM-<type in kleine letters>-<format>`; bij een tweede versie voor hetzelfde slot `-v2` erachter.
- `type`: `Motivatie`, `Humor` of `Mix` (motivatie met een grappige draai).
- `format`:
  - `post`: `main` (kern, max ± 12 woorden) + `sub` (punchline/aanvulling, max ± 12 woorden)
  - `carousel`: `slides` = lijst van `{"label": "cover"|"1/4"…"4/4"|"end", "main": …, "sub": …}` – cover + 4 inhoudsslides + afsluiter met oproep
  - `reel`: `lines` = 2 of 3 korte zinnen die na elkaar verschijnen; de laatste is de clou (oranje)
    **Reelvormen** (veld `style`, wissel ze af — doel: ± 1/3 tekst, 1/3 chat, 1/3 lijst, tot de cijfers anders zeggen):
    - `"tekst"` (standaard): `lines`; optioneel `"kicker"` (klein oranje kopje boven de eerste zin, bv. `"POV:"`, `"Jij om 23:59:"`).
    - `"chat"`: appgesprek met een ding of situatie. `"chat_name"` (bv. `"Wekker"`, `"Sporttas"`, `"Bank"`, `"Je to-dolijst"`) + `"chat"`: 4–5 berichten `{"van": "ander"|"ik", "tekst": …}`; het eerste bericht is de hook, het laatste de clou. Optioneel `"kicker"`.
    - `"lijst"`: `"titel"` (hook, bv. `"3 soorten mensen|op maandagochtend"`) + `"items"`: precies 3, de laatste is de clou.
    - `"knal"` (TESTWEEK 14 t/m 20 december): kinetische tekst. `"scenes"`: 3 teksten — 1) oranje opener (hook, staat er meteen), 2) middenscène op beige, woorden komen één voor één, `*woord*` krijgt een oranje markeerstreep, 3) clou op donker: eerste regel klein, **laatste regel groot en oranje** (kort! 1–2 woorden, bv. `"Ik noem het:|Opladen."`). Elke scène max. ± 6 woorden.
      Testweek: 1 post per dag (doordeweeks 19:30, weekend 10:00 — 2 per dag en 07:45 gaven bijna geen bereik); wissel **om en om een knal-reel en een andere vorm** (chat/lijst/tekst). In het weekrapport van zondag 20 december: vergelijk `per_reelvorm` (kijktijd, uitgekeken %, bereik) en vraag de eigenaar in het eindbericht of knal de vaste vorm wordt.
    - Optioneel bij tekst/lijst: `"icon"`: `wekker`, `koffie`, `telefoon`, `kalender`, `bank`, `zon` of `wolk` (beweegt licht). Alleen als het echt bij het onderwerp past.
    Optioneel `"music": ["chill", "happy", …]` = 2–4 Engelse sfeerwoorden; bij het plaatsen krijgt een trending nummer met zo'n woord in titel/artiest voorrang. Seizoensmuziek (Sinterklaas, kerst, oud & nieuw) wordt automatisch alleen in de juiste periode gekozen.
- `|` = handmatige regelafbreking. Emoji's worden in beeld weggelaten (alleen in captions gebruiken).
- Laat `media` en `tiktok_media` weg: `render.py` vult die in. `caption_tiktok` alleen invullen als `tiktok` in config.json `true` is (nu uit: we richten ons alleen op Instagram).
- **Reservepost**: `{"id": "reserve-YYYYMMDD-n", "reserve": true, "date": null, "time": null, ...}`. Tijdloos (geen dag, datum, seizoen of feestdag in tekst of caption), bij voorkeur `post` of `carousel`, wisselend type.

## Contentregels (belangrijk)

- **Altijd eigen, originele teksten.** Geen citaten van bekende mensen, geen songteksten, geen teksten of memes van andere accounts.
- Nederlands, spreektaal, herkenbaar dagelijks leven (werk, ochtenden, sporten, uitstellen, maandagen, weekend, eten, familie).
- Motivatie: warm en eerlijk, niet zweverig of belerend. Humor: herkenbaar en met zelfspot, nooit ten koste van een groep.
- Taboe: politiek, religie, lichaamsgewicht/uiterlijk, psychische aandoeningen als grap, alcohol/drugs als oplossing, seks, kwetsende stereotypen.
- Geen herhaling: check `python3 tools/analyse.py --texts`; dezelfde grap of hetzelfde concept niet binnen 60 dagen.
- Haak in op het moment: seizoen, weer, feestdagen (Sinterklaas 5/12, Kerst, Oud & Nieuw, Blue Monday, Valentijn, Koningsdag 27/4, zomervakantie, maandagen/vrijdagen).
- **Caption**: 1 korte openingszin + oproep (tag iemand / stuur door / sla op / vraag om reactie) + 3–5 hashtags, altijd `#opkikkr`.
- **`caption_tiktok`** (alleen als `tiktok: true` in config; nu uit): dezelfde tekst, maar **precies 5 hashtags** (TikTok staat er niet meer toe): `#opkikkr` + 2–3 onderwerp-tags + brede tags zoals `#nederlands` / `#fyp`. De eigenaar zet posts zelf op TikTok via de app (met een TikTok-geluid).
- **Opwarmperiode nieuw account** (tot `warmup_until` in config): max. 3 hashtags, geen agressieve oproepen (geen "volg voor meer"), rustige variatie. `analyse.py` toont dan `opwarmperiode` en levert automatisch maar 1 lege plek per dag.
- **Reels eerst (groeifase, tot ± 1.000 volgers)**: alleen Reels worden aan mensen getoond die ons nog niet volgen; gewone posts en carousels bereiken nu bijna niemand. Plan **± 5 van de 7 posts per week als Reel** (max. 2 post/carousel). Zet zo nodig een geplande, niet-goedgekeurde post om naar een Reel (de oude post: tijdloos → reserve, anders `retired: true` met `date`/`time` null en `replaced_by`).
- **Hook in de eerste seconde**: de eerste regel van een Reel staat direct in beeld en moet meteen pakken: een herkenbare situatie, een vraag of een "jij ook?"-moment, max. ± 8 woorden. Geen aanloop ("Weet je wat…", "Even iets…").
- **Doorstuurbaar maken**: elke Reel moet iets zijn wat je naar een specifiek iemand wilt sturen (collega, huisgenoot, partner, die ene vriend). De caption eindigt bij Reels altijd met een concrete doorstuur-oproep: "Stuur dit naar …" (geen "volg voor meer").

## Dagupdate (`data/reports/YYYY-MM-DD.md`)

Kort en in gewone taal, voor iemand zonder marketingkennis. Maximaal ± 8 regels:
```
# Dagupdate 1 december
- **Gisteren**: humorpost bereikte 1.240 mensen, 19× gedeeld (beste tot nu toe).
- **Wat we leren**: humor wordt vaker gedeeld dan motivatie; nog te vroeg voor harde conclusies.
- **Aanpassing**: woensdagavond een extra humor-reel ingepland.
- **Ingepland**: 3 nieuwe posts (gaan vanzelf online; afkeuren kan in de app).
```
Noem ook kort welke trend je hebt gebruikt (of dat er vandaag niets bruikbaars was).

**Op zondag wordt de dagupdate een weekrapport** (titel `# Weekrapport <week>`, max. ± 15 regels): volgers deze week (+/−), beste en slechtste post met cijfers, wat werkt per type/formaat/trend, lessen van concurrenten, en het plan voor volgende week.
Noem echte cijfers uit `analyse.py`, verzin niets. Noem bij reels **altijd weergaven én bereik** ("117 weergaven, 102 mensen bereikt"): de eigenaar ziet in Instagram de weergaven, dus anders lijken de cijfers niet te kloppen (`views` staat in `data/stats.json`). Meld fouten (`fouten`) en tokenproblemen (`token.ok == false`) bovenaan.

## Problemen

- `fouten` met `gave_up: true` → noem het in de dagupdate; maak zo nodig een vervanger op een nieuw slot.
- `KOPPELINGSFOUT_INSTAGRAM` of `STATISTIEKEN_FOUT` → bovenaan de dagupdate én in het eindbericht melden: de Instagram-koppeling moet vernieuwd worden.
- `token.ok == false` of geen statistieken meer → meld in de dagupdate dat de Instagram-koppeling vernieuwd moet worden (eigenaar moet via de Graph API Explorer een nieuw token maken, verlengen in de Access Token Debugger en als secret `IG_TOKEN` opslaan; zie README).
- Verander nooit workflows, `config.json` of `docs/index.html` tijdens de dagelijkse taak, tenzij de eigenaar daar in een gesprek om vraagt. Na een wijziging aan `docs/index.html`: `python3 tools/app_version.py` draaien, dan ververst de app op de telefoon zichzelf.
