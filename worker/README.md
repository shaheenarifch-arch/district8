# shaheenarif.com live site (Cloudflare Worker)

This folder is the source of the live **shaheenarif.com** home page — the Elmwood Reuse Committee page — served by the Cloudflare Worker `shaheenarif-site`. It is separate from the stage-gated civic site built by `build.py`.

## What it serves
- `/` — Elmwood page: clip, share bar, email feedback options, comments, about, footer with socials
- `/admin` — comment review (approve or delete); needs the `ADMIN_KEY` secret
- `/elmwood-clip.mp4` and `/img/*` — from the R2 bucket `shaheenarif-site` (images in `img/` here are copies of what's in R2)
- `/robots.txt`, `/sitemap.xml`, a 404 page, security headers; `www` redirects to the bare domain

## Cloudflare settings (Workers & Pages › shaheenarif-site › Settings)
| Name | Type | Purpose |
|---|---|---|
| `SITE` | R2 binding → `shaheenarif-site` | clip and images |
| `DB` | D1 binding → `shaheenarif-comments` | comments (table created automatically) |
| `CONTACT_EMAIL` | Variable (text) | address the feedback buttons email |
| `ADMIN_KEY` | Secret | password for `/admin` |

Help: [Adding variables and secrets](https://developers.cloudflare.com/workers/configuration/secrets/#adding-secrets-to-your-project) · [D1](https://developers.cloudflare.com/d1/) · [R2](https://developers.cloudflare.com/r2/)

## Updating
Edit `worker.js`, then paste it into the Worker's code editor in the Cloudflare dashboard (Edit code › Deploy), or deploy with `wrangler deploy`.

Comments wait for approval. Committee members are reminded on the page not to discuss committee business with each other there ([Open Meeting Law](https://www.mass.gov/the-open-meeting-law)).
