# Tâm Nhi

Every time you upload a new version, GitHub rebuilds the whole website automatically (about 1–2 minutes):
**Commit changes**. (It replaces the old one.) 
Wait 1–2 minutes. Check the **Actions** tab for a green ✓. Done. 
New people appear on the site, in the sitemap, and get their own Google-friendly page.

If you see a red ✗: click it → open the failed step → the message in plain English tells you what to fix (see the table below). 
Your old website stays online until a build succeeds, so a mistake never breaks the live site.

---

## Troubleshooting

| Problem | What to do |
|---|---|
| Actions shows red ✗ and says *duplicate person_id* | Two people share the same `person_id`; make each unique. |
| Red ✗ and says *sheet '…' is missing* | A sheet was renamed/deleted. Restore its original name. |
| Green ✓ but my change is not visible | Wait 2 minutes, then hard-refresh (Ctrl+F5, or Cmd+Shift+R). |
| "Warning: one_liner is empty" in the build log | Not an error. Fill that cell for better Google results. |
| Custom domain shows "DNS check unsuccessful" | DNS needs time (up to 24 h) or a record is wrong. Compare with the table in Step 4. |
| Nothing is published at all | Settings → Pages → Source must be **GitHub Actions** (Step 3). |
| Want to rebuild without changing anything | Actions tab → "Build and deploy website" → **Run workflow**. |

---

## What is inside this project

| File / folder | What it is | Edit it? |
|---|---|---|
| `build.py` | Generates all pages, sitemap, robots.txt from the database | Rarely (top of the file has name/domain/footer settings) |
| `src/index.html` | Your original interactive library page | Only to change the design |
| `assets/` | Logo icon, share image (`og-default.png`), page styles (`site.css`) | Rarely |
| `.github/workflows/deploy.yml` | The automatic build-and-publish recipe | No |
| `CNAME`, `requirements.txt`, `.gitignore` | Technical helpers | No |

**What the build creates for SEO:** a page per person at `/people/<person_id>/` (title, description, canonical link, social-share tags, structured data for Google, full biography text, timeline, quotes, sources), a `/people/` directory page, `sitemap.xml` with last-updated dates, `robots.txt`, a `404` page, and a "Browse all profiles" link list on the home page so search engines can find every profile.

*Changing the domain later?* Edit `SITE_URL` at the top of `build.py` and `CNAME`.
