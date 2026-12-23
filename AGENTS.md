# Portfolio maintenance

Follow the content workflow in README.md. Rusafi should only need to supply notes and images; handle the content, media references, HTML generation, tests and pull request. Do not invent achievements, test results, job titles or project details. Do not publish personal, employer or client confidential information. Preserve the current site design unless a redesign is specifically requested. Always start routine updates from current main on a separate branch and do not merge without explicit approval. Never commit test-only entries to production content.

Build: python scripts/build.py
Validate: python scripts/build.py --check && python scripts/test_build.py
