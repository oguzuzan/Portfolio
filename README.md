# Oguz Enver Uzan, portfolio

Personal site showing my Kaggle notebooks: https://oguzuzan.github.io/

A GitHub Action runs every day: it reads the public Kaggle profile, adds new notebooks, updates the notebook rank and publishes the site.

- `content.py`: titles and descriptions
- `scripts/scenes.py`: animated project drawings
- `scripts/update.py`: fetches notebooks, charts and rank from Kaggle
- `scripts/build.py`: builds the pages into `_site/`

Run locally:

```
pip install pillow beautifulsoup4
python scripts/build.py
python -m http.server 8123 -d _site
```
