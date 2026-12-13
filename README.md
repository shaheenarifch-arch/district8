# Shaheen Arif civic website

A static, stage-gated website. The **source** contains later-stage templates; only enabled pages appear in `dist/`. Do **not** publish the repository root: publish **only `dist/`**. Stage 1 is a personal civic site, not an election site.

## Quick start

1. Use a separate, personally controlled GitHub account, repository, DNS account, hosting, email address, and form service. Do not use business resources or accounts.
2. Install Python 3 (no packages needed).
3. Open `config/site.json`. Keep `"stage": 1` for the civic site.
4. Run `python3 build.py` from the project folder.
5. Preview `dist/index.html` using `python3 -m http.server 8000 --directory dist` and visit `http://localhost:8000`.
6. Publish **the contents of `dist/` only** to GitHub Pages using a separate publishing repository or GitHub Actions workflow. Connect `shaheenarif.com` through Cloudflare DNS; enable HTTPS.
7. Run `python3 -m unittest discover -s tests -v` before publishing.

## Change stage

Change only `stage` in `config/site.json` to request the next stage, then rebuild. Stage 2+ **also requires** a verified HTTPS `donation_url` and a nonempty registered `committee_name`. Stage 3+ requires a decided `party_route`. The build refuses to publish without these prerequisites. Do not move to Stage 2 until OCPF registration and legal review are complete. Later pages are not present in Stage 1 output. `modules` switches control optional stubs; multilingual is reserved until professionally checked translations exist.

## Edit content

- Edit introductory, About, Issues, Help and stage-specific copy in `build.py` under each `page(...)` definition. Preserve `[CONFIRM]` until verified against records.
- Add a Notes post by inserting an object in `content/notes.json`: `{"title":"Example","date":"2027-01-20","town":"Hopkinton","body":"Verified text."}`. Allowed town tags: Hopkinton, Holliston, Sherborn, Millis. Rebuild; RSS updates automatically.
- Add an event in `content/events.json`: `{"title":"Event title","date":"2028-06-01T18:00:00-04:00","town":"Hopkinton","map_url":"https://...","accessibility":"Step-free entrance; [CONFIRM]"}`. Rebuild for the page and downloadable `.ics`. Check all details and permissions before publishing.
- To replace the homepage photo placeholder, place an **actual authorized photo** under `assets/` and replace the `.photo-placeholder` div in `build.py` with `<img src="assets/your-photo.jpg" alt="Shaheen Arif in Hopkinton">`; style it in `assets/site.css`. Do the same for About and press photos. Add a real approved OG image in the head template. Never use AI or stock imagery.
- Social media links: in config/site.json, fill in the "social" entries (facebook, x, instagram, linkedin, youtube) with full https:// profile URLs, then rebuild. A blank entry shows as "(link coming soon)" in the header and footer, never as a dead link. The build refuses non-https URLs.
The District page (district.html) covers the 8th Middlesex district: Hopkinton and Holliston as main towns, plus Sherborn and Precincts 2 and 3 of Millis with official district-lookup links. Re-check it after any redistricting.
Menus: pages are grouped into About, News, Priorities and Resources dropdowns (GROUPS in build.py). A group with only one enabled page shows as a plain link.
Enter written-permission endorsements in `content/endorsements.json` as objects with `name`, `role`, `town`. The page is omitted if the list is empty. Other content JSON files are reserved stubs for later editorial integration.

## Forms and newsletter

1. Create separate free-tier form and mailing-list accounts. Confirm the service still offers a permanently free plan and adequate privacy controls.
2. Set the relevant `*_form_endpoint` in `config/site.json` to its HTTPS POST endpoint; leave blank to display a **disabled form**, not a false success.
3. Test actual delivery with a non-sensitive test submission, unsubscribe, spam rejection and consent handling. The browser submits directly to the provider. **No submissions are saved in Git or this static site.**
4. A hidden honeypot is included. `turnstile_site_key` is a reserved configuration field; **Turnstile is not integrated**. Add both client widget and server-side token verification through the form provider or a serverless endpoint before public form launch. Never put secret keys in the repository.
5. To export data: sign in to your form provider's dashboard, open the form, choose Responses/Submissions, select Export/Download CSV (wording varies by provider), save the file securely outside the repository, restrict access and follow retention rules. For newsletters, use the mailing-list provider's Subscribers > Export CSV option. Never commit exports.

## Operations and compliance

- Stage 1 must never include political fundraising or solicitation. Review every stage change before deployment.
- Election dates, deadlines and polling places should be checked through official Massachusetts Secretary of the Commonwealth or town clerk pages. This build links to official landing pages rather than embedding potentially stale dates. Confirm the district boundary and legal requirements independently.
- Do not publish home addresses, personal phone numbers, Gmail accounts, supporter addresses, or private form records.
- Optional Cloudflare Web Analytics is enabled by `cloudflare_analytics_token`; it requires no application cookies. Check your own privacy disclosures and local legal requirements.
- Event schema, fully populated OG images, real video embeds, translations, advanced survey aggregation, full post permalinks, and Turnstile verification are **future integration tasks**, not claimed completed features.
- Keep official government services and election activity separate if elected.
