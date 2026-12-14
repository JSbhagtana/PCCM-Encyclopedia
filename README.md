# PCCM Encyclopedia

A personal pulmonary & critical care study encyclopedia, built from Jag's Obsidian second brain and published with GitHub Pages.

- `docs/`: the website that GitHub Pages serves. **Don't edit by hand**: it's regenerated.
- `build/build.py`: turns the vault's `wiki/Medicine` topic pages and `wiki/Articles` daily articles into HTML.

Rebuild (Claude does this each night):

    python3 build/build.py --vault "<path to Secondbrain/Claude>" --out docs

Only medical topic pages and articles are published. Personal pages, research drafts, source files and anything with patient information are never copied here.

Educational notes for board study, not medical advice.
