# ASJAD / DEV — Fully Dynamic Portfolio CMS (Fresh Build)

A locally runnable Django portfolio CMS built around the approved **Option D — Premium Admin Dashboard** and an English-first, dark navy / cyan public website.

**This is a new, isolated project.** Keep the previous `E:\asjad_portfolio` directory and its GitHub repository as a backup. Do not overwrite it.

## Contents

- Premium responsive public homepage with portrait placeholder or admin-uploaded photo; SEO meta description and accessible mobile navigation.
- **Owner-only `/studio/` Dashboard:** real content counts, CRUD quick actions, live iframe preview with desktop/tablet/mobile sizing, draft theme editor, theme publishing, version rollback, section visibility toggles, dynamic CV links.
- **Full content CRUD:** Site settings, dynamic nav links, all small UI copy via `ContentText`, ordered homepage sections and reusable items, custom pages and blocks, skills, education, work experience, projects, blogs, coding solutions, travel journal / gallery, certificates, media, contact messages.
- **Design control:** admin-editable validated color palette, background image, font family, button shape, border radius, content width, section spacing, hero layout, per-section responsive layout and grid columns. Source code changes are not required for regular design/content updates.
- **Dynamic CV:** online preview and PDF download in professional photo and simple ATS-friendly no-photo formats. Data comes from CMS's selected profile, work, education, skills and projects. CVSettings controls summary, dates and selection.
- English only. No translation API, no active language switcher.
- Content security: Django authentication, CSRF on forms, template escaping, staff-only draft previews, published-content filtering, optional honeypot.
- Responsive CSS Grid / Flexbox, dynamic wrapping and safe fallbacks for missing images/content. CMS forms validate layout limits.

### Scope & honest limits

- The supplied `/studio/` is a **functional customized dashboard**, not a general drag-and-drop website editor. Rich dynamic pages come from predefined page/section block types. Brand-new custom application functionality requires development.
- Draft → Publish → Rollback is implemented for **theme settings**. Sections and collections have visibility/draft flags, but full content revision restore is **not** implemented yet.
- The site is for **local development**; production security, hosting, backups, rate limiting for public contact form, persistent media storage and full deployment testing remain future work.
- Profile photo is **not included**; upload your own from Admin. Design mockup screenshots are included only as reference, not used as your portrait.
- The starter content was initialized from the user's described background. **Review all dates, skills, descriptions and privacy details before publishing.** Content changes in Admin are immediately reflected on the live local site.
- Django could not be installed in the build container due to unavailable network access, so runtime `manage.py check`/`test` could not run here. Python source compilation and basic template tag balance checks were completed. Run the included test commands in your Windows environment.

## Windows Quick Start

Extract to `E:\asjad_portfolio_new` (new folder), then VS Code PowerShell:

```powershell
cd "E:\asjad_portfolio_new"
py -m venv myenv
.\myenv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py seed_portfolio
python manage.py createsuperuser
python manage.py check
python manage.py test
python manage.py runserver
```

If activation is blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

| Address | Feature |
|---|---|
| `http://127.0.0.1:8000/` | Public homepage |
| `http://127.0.0.1:8000/studio/` | **Option D Dashboard** — requires staff login |
| `http://127.0.0.1:8000/admin/` | Django model CRUD |
| `http://127.0.0.1:8000/cv/` | ATS CV preview |
| `http://127.0.0.1:8000/cv/photo/` | Photo CV preview |
| `http://127.0.0.1:8000/cv/ats/download/` | ATS PDF |
| `http://127.0.0.1:8000/cv/photo/download/` | Photo PDF |

## Content architecture

`SiteSettings` holds the owner's identity and portrait; `HomeSection`+`SectionItem` control structural content; `ContentText` holds small reusable UI labels; `NavigationLink` stores header/footer menus; `Page`+`PageBlock` build new pages; `DesignSettings(name='draft'/'live')` powers Design Preview/Publish/Rollback. `SkillGroup`, `Experience`, `Education`, `Project`, `BlogPost` and other collections serve both public templates and (when enabled) the dynamic CV. Any standard field can be edited or deleted via Django Admin.

### Customize everything without coding

1. `/admin/` → **Site Settings** — name, intro, photo, CV photo, public social links and footer.
2. **Content texts** — every common button label, pager text, empty state, generic heading and short UI string. Add custom text keys for new components.
3. **Home sections** — edit headline, highlight, intro, visibility, publish flag, order and layout preset. Inline Section Items can be cards, images, links, quotes, stats and plain text.
4. **Navigation links** — menu label, internal path, external URL, CTA button or footer link, ordering. Published custom pages can also appear in the header automatically.
5. **Projects / Skills / Education / Experiences** — add/remove/reorder; `include_in_cv` selects CV content.
6. **Pages + Page Blocks** — draft and publish a new page such as Certifications or Photography with reusable blocks, without creating new Python views.
7. `/studio/` → **Design Settings** — choose brand colors, background image, typography, buttons, spacing and site layout. Save the draft; use the staff preview; publish when ready. Rollback restores the most recent previous live design.
8. **CV Settings** — professional summary, dates and theme; CV always reads the latest CMS data. No need to upload a new PDF after each content edit.

### Core site modules

Django 5.2+/6.x, Pillow, ReportLab, SQLite local database, Django Admin, plain HTML/CSS/vanilla JS. No frontend package manager, external CSS framework, translation API or paid service is required.

## Testing & maintenance

`python manage.py check` and `python manage.py test` after migrations; view site on a narrow mobile browser, change a very long section heading and add 20 cards to test wrap behavior. Photo and PDF require upload testing.

To back up local content: `python scripts/backup_local.py` (included). `.gitignore` protects `db.sqlite3`, `myenv/`, `.env`, `media/`, backups and static build outputs. Before deploying, configure secure secrets/HTTPS/DB/media backups and anti-spam controls.

See `START_HERE_BN.md` for Bengali setup instructions and `design_reference/` for the approved public/admin mockup images.
