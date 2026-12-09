# Tâm Nhi website — simple guide

Your site is **https://www.tamnhi.com**. You only ever edit one file: **`database.xlsx`**.
Every time you upload a new version, GitHub rebuilds the whole website automatically (about 1–2 minutes):
one SEO-ready page per person, `sitemap.xml`, `robots.txt`, and the interactive library.

---

## PART 1 — One-time setup (about 20 minutes)

### Step 1. Create the repository
1. Sign in at github.com → click **+** (top right) → **New repository**.
2. Name it anything (e.g. `tamnhi`). Choose **Public**. Click **Create repository**.

### Step 2. Upload the files
1. Unzip `tamnhi-website.zip` on your computer.
2. In your new repository click **uploading an existing file**, then drag in **everything inside the unzipped folder**: `database.xlsx`, `build.py`, `requirements.txt`, `README.md`, `CNAME`, `.gitignore`, and the folders `src` and `assets`. Click **Commit changes**.
3. **The hidden folder `.github`** (it holds the automatic-build recipe) is often skipped by drag-and-drop, especially on Mac. Add it by hand:
   - Click **Add file → Create new file**.
   - In the name box type exactly: `.github/workflows/deploy.yml` (typing the `/` creates the folders).
   - Open the file `deploy.yml` from the unzipped folder in Notepad/TextEdit (Mac: press `Cmd+Shift+.` in Finder to show hidden folders), copy everything, paste it in GitHub, click **Commit changes**.

### Step 3. Turn on publishing
**Settings → Pages → Build and deployment → Source: choose "GitHub Actions".**
Then open the **Actions** tab: you should see "Build and deploy website" running. A green ✓ means it is live.

### Step 4. Connect your domain
1. **Settings → Pages → Custom domain**: type `www.tamnhi.com` → **Save**.
2. At the company where you bought tamnhi.com (the DNS settings page), add:

| Type | Name / Host | Value |
|---|---|---|
| **CNAME** | `www` | `YOUR-GITHUB-USERNAME.github.io` (username only, **no** repository name) |
| **A** | `@` | `185.199.108.153` |
| **A** | `@` | `185.199.109.153` |
| **A** | `@` | `185.199.110.153` |
| **A** | `@` | `185.199.111.153` |

   The four **A** records make `tamnhi.com` (without www) redirect to `www.tamnhi.com`. Delete any old A/CNAME records for the same names first.
3. Wait (minutes to 24 hours). When GitHub shows "DNS check successful", tick **Enforce HTTPS**.

### Step 5. Tell Google about your site (free, 10 minutes, do this once)
1. Go to **search.google.com/search-console** → **Add property** → *URL prefix* → `https://www.tamnhi.com/` and verify it (the easiest way is the DNS/TXT option, or the HTML-tag option).
2. Left menu **Sitemaps** → type `sitemap.xml` → **Submit**.
3. (Optional) Do the same at **bing.com/webmasters** (you can import from Google).

---

## PART 2 — Every day: update your database

1. Edit `database.xlsx` on your computer and save it (keep the same file name).
2. On GitHub open your repository → **Add file → Upload files** → drag your new `database.xlsx` → **Commit changes**.
   (It replaces the old one.)
3. Wait 1–2 minutes. Check the **Actions** tab for a green ✓. Done. New people appear on the site, in the sitemap, and get their own Google-friendly page.

If you see a red ✗: click it → open the failed step → the message in plain English tells you what to fix (see the table below). Your old website stays online until a build succeeds, so a mistake never breaks the live site.

### Rules for the Excel file (important)
- **Never rename or delete the sheets** (`People`, `Profile Sections`, `Timeline`, `Quotes`, `Values`, `Resources`, `Avatar Sources`) and **never rename the column headers** in row 1.
- Each person needs a **unique `person_id`** in lowercase with hyphens, e.g. `steve-jobs`. This becomes the web address: `/people/steve-jobs/`. **Do not change an id after publishing** (the old Google link would break).
- Rows in the other sheets connect to a person through the **same `person_id`**.
- Fill these for every person, they matter most for Google: `display_name`, `one_liner` (first sentence becomes the search-result description), `born`, `died`, `profession`, `story`, `image_url`.
- Start bullet points with `•` and put each on a new line (Alt+Enter in Excel). The site turns them into proper lists.
- **Photos:** only use images you may legally show. The `Avatar Sources` sheet feeds the photo credit line under each portrait; keep it filled in. (Your own notes flagged *David Swensen*'s image as "rights hold" — get permission or replace it.)
- ⚠️ `database.xlsx` is **public** (the interactive library reads it). Do not put private notes or passwords in it.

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
| `database.xlsx` | **Your database** | **Yes, often** |
| `build.py` | Generates all pages, sitemap, robots.txt from the database | Rarely (top of the file has name/domain/footer settings) |
| `src/index.html` | Your original interactive library page | Only to change the design |
| `assets/` | Logo icon, share image (`og-default.png`), page styles (`site.css`) | Rarely |
| `.github/workflows/deploy.yml` | The automatic build-and-publish recipe | No |
| `CNAME`, `requirements.txt`, `.gitignore` | Technical helpers | No |

**What the build creates for SEO:** a page per person at `/people/<person_id>/` (title, description, canonical link, social-share tags, structured data for Google, full biography text, timeline, quotes, sources), a `/people/` directory page, `sitemap.xml` with last-updated dates, `robots.txt`, a `404` page, and a "Browse all profiles" link list on the home page so search engines can find every profile.

*Changing the domain later?* Edit `SITE_URL` at the top of `build.py` and `CNAME`.
