# Saved searches for MangaVibe

A [MangaVibe](https://github.com/ivokolarov0/manga-vibe) plugin that keeps the library page's filters and sort
under a name (e.g. *Isekai*), to pick again from the **Saved** button, in any library.

![The library page with the Saved button](saved_searches/shots/library.webp)

- **Save search** in the row of filters keeps what's picked now. The same name again replaces that one.
- **Saved**, next to Filter and Sort, lists them: pick one, or delete it.
- With Accounts on, each person has their own.
- An assistant can list and open them (with the Remote control plugin).

The searches are in MangaVibe's own `jobs:saved-searches` setting, not this plugin's, so they stay when it's
uninstalled, and another plugin for the same job finds them.

## Install

It was part of MangaVibe before. **If you had it on, MangaVibe installs it by itself when it updates**, with
your settings and data.

Otherwise, in MangaVibe: **Settings → Plugins → Get more → Saved searches → Install**. Or by hand: copy the
`saved_searches/` folder from the newest release's source zip into the `plugins` folder of your data folder, then
**Settings → Plugins → Reload plugins**.

A MangaVibe that still has it built in doesn't need this one.

**Updating:** MangaVibe offers a new version in **Settings → Plugins** when one is released.

**To publish a version:** raise `version` in `saved_searches/__init__.py`, push it, then create a release tagged
`v<version>` (e.g. `gh release create v1.1.0 --generate-notes`).

## Tests

With a MangaVibe checkout next to this repo (`../manga-vibe`, or set `MANGAVIBE_DIR`):

    ..\manga-vibe\.venv\Scripts\python -m pytest        (Windows)
    ../manga-vibe/.venv/bin/python -m pytest              (Linux/macOS)

## Licence

MIT.
