# Rusafi's portfolio

Static GitHub Pages site. The appearance is controlled by `style.css`, `site.js` and `templates/`. Content is in JSON and is rendered to static HTML using Python 3.9+ (standard library only). No server, API key, database or new hosting service is required.

## Content workflow (for ChatGPT or a human editor)

1. Start a branch from current `main`. Read the latest content before editing.
2. When adding a project, copy a JSON document from `content/projects/`, set the filename and `slug` to the same unique lowercase hyphenated ID, and add that ID to `content/project-order.json` to break ties within a month. Set period to the visible date range and sort_month to YYYY-MM for the latest known milestone, using the start month for ongoing work until a later milestone is supplied. Use confirmed months at both ends, e.g. Jan 2026 – Apr 2026 or Sep 2025 – Present.
3. Update the card and page fields with verified project facts. Use plain text (HTML is escaped). Sections support paragraphs and bullet lists. Set optional covers and report to `null`, and galleries to `[]` until actual media is available.
4. Upload the supplied photographs to `images/<slug>/` using descriptive filenames, and set the image paths and descriptive alt text in the JSON. Image paths are relative to the repository root. Use JPG, JPEG, PNG, WebP, GIF or AVIF. Keep originals private if they contain sensitive information or metadata; use optimized public copies when appropriate.
5. Run `python scripts/build.py`, then `python scripts/build.py --check` and `python scripts/test_build.py`. Preview the result with `python -m http.server 8000` and visit http://localhost:8000. Commit the JSON, generated HTML and media together.
6. Open a PR for review. Never merge to main without Rusafi's explicit approval. After approval, merge and verify GitHub Pages deployment.

To update existing projects, edit their JSON and upload new photos, then repeat steps 5–6. Homepage and detailed pages are generated from the same project document. For other updates:
- `content/profile.json`: introduction, about, current work, resume path, and contact.
- `content/experience.json`: roles, organizations, dates, accomplishments, tags.
- `content/skills.json`: skill groups and entries.
- `content/project-order.json`: project list and tie-break order. Projects sort newest first by sort_month.

For reports, upload a PDF in `reports/` and set the project's `page.report` to an object with `path`, `description`, and `label`. For a resume, upload a PDF in `resume/` and update the path in the profile.

Do not edit generated `index.html` or `projects/*.html` manually. They remain committed because the current Pages deployment can serve them directly. To delete a project, remove its content JSON, order entry, and generated page; review its old URLs and assets before deleting them.

## Validation

The build rejects missing referenced photos, reports and resumes; invalid asset paths; mismatched or duplicate project slugs; and stale generated pages. `--check` also rejects stale HTML. The integration test creates a temporary project, checks a missing image fails, supplies a PNG, updates existing content, and verifies generated links and escaping.

Existing unavailable legacy placeholder photos and hidden reports were omitted from the migration instead of adding fake images. Actual existing media files and project URLs were left untouched. For new work, use only material approved for publication; do not publish confidential workplace or client information.

For contextual photos, add a photos array to the relevant page.sections entry. Each photo has path, alt and caption. Explain the engineering detail in the caption. The cover accepts the same fields. Keep page.gallery for extra photos only. The viewer follows page order.
