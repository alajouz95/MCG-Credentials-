# MCG Credentials

Live at **https://thisismcg.com**.

Plain HTML, CSS and JavaScript, with no build step. Please pull before you edit, because changes are also pushed from Claude.

## Links you can send
- `thisismcg.com/#for-Client-Name` shows "Prepared for Client Name" on the cover.
- `thisismcg.com/#show=social,digital,ai` pre-picks services, so the tour only shows those service slides, matching work and matching case studies.
- Both together: `thisismcg.com/#for-Client-Name&show=events,film`
- Service words for `show=`: brand, social, digital, media, influencers, film, events, malls, podcasts, ai.
- `#case-honda` opens a case study directly.

## Intro
Plain visits to `thisismcg.com` open with a short scroll intro (a spark explodes into the MCG logo, then dives into the credentials). It lives in `intro.js` and `intro.css`; the words are at the top of `index.html`, inside `<div id="intro">`.
- Links with a `#` (like `#for-Client-Name`, `#show=...`, `#case-...`) skip it.
- `thisismcg.com/?nointro` skips it too.
- Visitors can tap "Skip intro" at any time.

## MCG AI page
`ai.html` (thisismcg.com/ai) is the MCG AI division page, built around two products and the services. Order: the promise ("Tell us the problem. We'll solve it with AI."), "What do you need AI to do?" (three routes), MCG AI 7 (private AI: brain diagram, agentic AI, governance, shadow AI detection, then cloud/hybrid/fully private and the specs), MCG AI Vision (video intelligence on local GPUs), MCG Media (video on demand, live, IPTV, digital signage, priority alerts and courses: the NeuePlay platform at mcgmedia.neuecode.com), "What we can build" (animated industry examples, the `IND` array in the page script), MCG AI Services, the sector table, how we work, the assessment, the group and contact with demo links. NeueCode is not named on the page.

## AI Readiness Assessment
`assessment/` (thisismcg.com/assessment) is the standalone AI Readiness Assessment for the exhibition screen and phones, in English and Arabic.
- `content-en.js` and `content-ar.js`: every question, answer, level, recommendation and label.
- `scoring.js`: the scoring rules, on their own (0 to 3 per answer, dimension and overall scores, levels and tiers).
- `app.js`: the screens. It returns to the start after 150 seconds without a touch, and collects no personal data.
- `?lang=ar` opens it in Arabic.

## Files
- `index.html`: the slides. Each slide is a `<section class="slide">`, in order.
- `styles.css`: all styles.
- `script.js`: navigation and every interactive part.
- `assets/`: photos and project images. Client logos are in `assets/logos/`. Video loops (if added) go here as `.mp4`.

## Switched-off slides
"Our story", "How we work", "What clients say", "What do you need?", the budget slider and "Ads we wish we'd made" are still in `index.html` with `data-off="cut"`. Delete that attribute to bring one back.

## Where to edit (in script.js)
- `RESULTS`: case-study numbers. Real, confirmed figures only.
- `W`: every project (client, title, year, images, Instagram or LinkedIn link). Add `v:'assets/name.mp4'` to a project to show a silent video loop.
- `SV`: the ten services on the "What would you like to see?" slide.
- `SVD`: each service slide (headline, text, "good for", the four steps, highlight projects).
- `SVI`: which projects sit under which service.
- `RC`: the result cards on the Digital marketing slide.
- `CASES`: the 19 case studies (brief, what we did, result).
- `DEPS`: the seven in-house teams on the "Our team" slide (shown as cards). The leadership names and photos are in `index.html`, under "Leadership".
- `AIT`: the three tiles on the AI department slide.
- `GROW_KW`, `GBEIRUT`, `GLEAD`, `GERA`: the "Watch us grow up" slider game (Kuwait headcount by year, the Beirut branch, the four leadership moments, and the caption for each year). Headcounts between 2004 and today are estimates; replace them with real numbers when available.
- `CL`: client logos. Sector codes:
  - `A` automotive
  - `F` finance
  - `R` real estate
  - `H` hospitality
  - `T` retail and tech
  - `P` public sector and education

## Private client pages (`clients/`)

Client previews that need a password live under `clients/<name>/`, for example `clients/kromozone/` (Kromo Zone showroom walkthrough) and `clients/btb/` (Bumper to Bumper booth walkthrough). The whole build is compressed and encrypted with the password, so the files in this public repo can't be read without it. To add one:

```
KZ_PASSWORD='the-password' python3 tools/protect_client.py "<build folder>" clients/<name> "<Page name>"
```

The build folder needs an `index.html` plus its local script files. Share the link and the password with the client separately. The password is never stored in the repo.
