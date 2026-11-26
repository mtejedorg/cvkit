# Job alerts

A LinkedIn job alert is a saved search: keywords, one location and a few filters, mailed daily or weekly. Alerts set up by guesswork bring mostly noise, and noise costs the user's reading time on every run. This reference is how the `alerts` command designs them from evidence and sets them up.

## 1. Evidence first

Read, in this order:

- The profile: every `### <Family>` under `## Positioning profiles`, `## Skills` (only `production` and `working` depth count), `## Not claimable`, `## Languages and mobility` (work permits, location rules, languages at working level) and `## Deal-breakers`.
- What the current alerts deliver, when the workspace tracks offers (for example an opportunities file or `applications_log.md`): count offers by source and by fit verdict, then group the poor fits by cause. Typical causes: architect-track titles, a country without work rights, a tech stack listed under Not claimable, a required language the user does not speak at working level, a core requirement the profile cannot back.
- Group the good fits by role family. The families that produced strong fits get their own alerts; a cause that produced only poor fits gets excluded.
- Check the balance against the profile: if most alerts search the user's newest or thinnest strength while the families where they are most senior have none, say so. That is a finding, not a style choice.

Show the analysis to the user in a few lines before proposing anything.

## 2. Design

One alert per (role family, location) pair, mapped to a positioning profile. Usually five to eight in total.

Keyword syntax (LinkedIn job search):

- Operators must be in capitals: `AND`, `OR`, `NOT`. A lowercase `or` is read as a plain word, so `Unity developer or XR engineer` matches almost anything. This is the most common reason old alerts are noisy.
- Quote multi-word titles: `"gameplay programmer"`. Group with parentheses: `("tech lead" OR "engineering manager") AND (games OR XR)`.
- Leadership searches need a domain word (`AND (Unity OR games OR mobile ...)`), or they return every generic web tech-lead role.
- Keep `NOT` lists short and limited to clear blocks (a stack from Not claimable, an architect title). Keyword search matches the whole description, so `NOT X` also drops postings that only list X as a nice-to-have. Tell the user that trade-off for each `NOT`.
- Never add a location the profile marks as a block (no work permit). A location that is only a risk (relocation, commute) may get an alert scoped to the strongest family.

Locations: one per alert. Useful ones: the home country (all workplace types), `European Union` with the Remote filter, and a single foreign country for one family when the profile allows it.

Write the proposal to `<workspace>/_generated/LinkedIn/<YYYY-MM-DD>/job_alerts.md`: the analysis, a table (profile, keywords, location, workplace type), one line of reasoning per alert, what to delete, and what to watch. Then stop for approval.

## 3. Setting them up in the browser

Only when the user asks for it in this session. Creating and deleting alerts changes their account, so the request must name it ("set them up", "replace my old ones").

1. Read the current alerts first at `https://www.linkedin.com/jobs/jam/` (the "Manage job alerts" dialog; "Show more" expands the list). Record each one (keywords, location, filters) before changing anything.
2. For each new alert, open a search URL:
   `https://www.linkedin.com/jobs/search/?keywords=<url-encoded keywords>&geoId=<id>&f_WT=<ids>`
   - `geoId`: Spain `105646813`, European Union `91000000`, Germany `101282230`. For others, type the location in the search page once and read `geoId` from the URL.
   - `f_WT` (workplace): `1` on-site, `2` remote, `3` hybrid, comma-separated (`2%2C3`).
   - Build the encoded URL with a script (`urllib.parse.quote(k, safe='')`), not by hand.
3. Look at the first results. If they are clearly off-target, tell the user before creating the alert.
4. Turn on the "Get job alerts for this search" switch at the bottom of the results list and wait for the "Your job alert was created" toast.
5. Delete only the alerts the user asked to replace: pencil icon → "Delete job alert" → confirm. Confirm each one by its name in the confirmation dialog.
6. Re-open `/jobs/jam/` and check that the list matches the plan exactly.

Known behaviour (seen 2026-11):

- The search redirects to LinkedIn's AI-powered job search, which drops the Experience level filter (`f_E`) and may drop some workplace types. The keywords and location survive. Tell the user which filters did not stick, and do not claim them.
- Whether `NOT` is honoured inside a saved alert is not verified. Ask the user to check the first mails.

## 4. Record and follow up

- Add a `## Job alerts` section to `live.md` with each live alert (keywords, location, filters that stuck) and the date. Remove the deleted ones.
- Job preferences under Open to work (job titles, locations) feed the "jobs you may be interested in" mails. Changing them is a separate settings change: propose it, and change it only on its own yes.
- After a week or two of alert mail, review the fit of what each alert brought and tighten or drop the noisy ones.
