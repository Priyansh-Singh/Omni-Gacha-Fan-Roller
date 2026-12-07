# Omni Gacha Roller

An unofficial fan-made roller for the [Omni Gacha](https://omnigacha.com/). Insert a token, turn the crank and keep what drops. You can also roll curses, quests and challenges, and keep a separate run for each character.

The main reason I built this is because the official website is broken on iPad and iPhone, and this allows me to use them on my preferred devices, it’s publicly available so that anyone who wishes to use this version of the website could do so too. 

Please make donations to the actual team if you can! they are doing phenomenal work!

**Play it here: https://priyansh-singh.github.io/Omni-Gacha-Fan-Roller/**

## Credits

The Omni Gacha, and every item, curse, quest and challenge in this roller, is the work of the Omni Gacha team. You'll find them at [omnigacha.com](https://omnigacha.com/), on [their Discord](https://discord.gg/TzBfmyTGRv) and on [GitHub](https://github.com/intwitch/Omni-Gacha).

- **Argo The Rat**: lead project manager
- **Desolated Sabers**: general assistance and data entry, and the original idea for a new gacha
- **Cyberqueen_Jolyne**: data entry specialist and project manager
- **IntWitch**: web development
- **TheMadMystic** and **StitchLips**: volunteers and moral support

The item entries are the work of Cyberqueen_Jolyne, Desolated Sabers and Argo The Rat.

Special thanks go to **Imp**, whose One True Gacha from 2022, made with Cyberqueen_Jolyne, is the basis of the Omni Gacha framework, and to **BronzDeck**, whose Chaos Gacha on Questionable Questing the Omni Gacha builds on.

This roller is a fan project. It isn't made or endorsed by the Omni Gacha team. If you enjoy the Omni Gacha, you can [support the team](https://omnigacha.com/support.html).

## Where the data comes from

Everything the roller can roll comes from the [Omni Gacha Developer Sheet](https://docs.google.com/spreadsheets/d/1YxfI5xpi_q5IEi0L2-3fW_GzCba1SnpS_nOzWVIBwO4), and entries keep their wording from the sheet. Items not yet marked done are left out, and so are a handful of NSFW entries listed in `tools/export.py`. The page's footer shows how many entries it has.

## How the site is built

The entry files aren't stored in this repository. The workflow in `.github/workflows/deploy.yml` downloads the developer sheet, runs `tools/export.py` to make `items.json`, `curses.json`, `quests.json` and `challenges.json`, and publishes the page with them on GitHub Pages. It runs on every push to `main`, once a day so the site keeps up with the sheet, and whenever you start it from the Actions tab.

The exporter also checks each item's rank against the sheet's own formula. If the sheet's layout changes in a way it doesn't expect, the build stops and the last published version stays up.

## NSFW entries

Entries the sheet marks NSFW, and a few unflagged sexual ones, are hidden by default. Visitors can show them from Settings in the menu: **Included** mixes them into the machines and lists, and **Only** shows nothing else. The first time someone turns them on, the page asks them to confirm they're 18 or older. NSFW entries carry an NSFW mark wherever they appear.

New or edited NSFW entries are held back until someone reviews them. Each build lists any it held back in its summary on the Actions tab. After reading them on the sheet, approve them with the exporter and commit the updated `tools/nsfw_reviewed.json`:

```
python3 tools/export.py sheet.xlsx . --approve items:1234 "curses:Curse Name"
```

## Saving

Runs save in your browser's local storage, so they stay on the device and browser you used. A copy added to an iPhone or iPad Home Screen keeps its own storage, separate from Safari. Clearing the site's data, or deleting the Home Screen icon, removes them.

**Back up to a file**, in the menu, saves every character and your settings to one file, and **Restore from a file** loads it back on any device. On an iPhone or iPad, Back up opens the share sheet so you can save the file to Files. Restoring replaces what's on the device, and Undo takes it back. The **Copy run as text** button on a character's run page gives you a readable record of one run.

**Card image**, under any card, turns it into a picture with all its text, to post alongside a story. It can be vertical or horizontal, in your theme's colours or plain light or dark, on a tinted or clear background. You can copy the picture, download it, or on a phone or tablet share or save it from the share sheet.

## Posting cards on a forum

**BBCode**, under any card, turns it into code to paste into a post on a forum that uses BBCode, such as SpaceBattles or Questionable Questing. The forum draws the card itself, so there's no picture to upload and nothing extra is stored on the site. A preview shows it on a light or a dark forum, and your choices are remembered:

- **Layout**: the full card, a compact one, or a single line for lists.
- **Colours**: rank colours that read on any forum, stronger ones for a dark or a light forum, or none. Forums don't allow background colours.
- **Stats**: bars, letters or hidden.
- **Font**: the forum's own, a serif or a typewriter font. Until you pick one, the Paper Catalogue and Terminal themes choose theirs.
- **Spoiler**: none, one with the card's name on it, or a mystery to click open. NSFW cards always go inside a spoiler that hides the name.

**A whole run** works the same way: open **Share** on a character's run page and press **BBCode**. It's also on builds that other people share, and under the list after a ten-pull. Pick a list, a table, or compact or full cards. Put the whole run, each section or each card in a spoiler, in any mix. Choose what to include, and group items by type or by rank. The window shows how long the code is, because forums limit the length of a post. NSFW entries go in spoilers of their own or can be left out, and the build link at the end carries only what's in the post.

Every card has its own link, which the BBCode includes: `#item=6736` for items, by their number on the sheet, and `#curse=ugly`, `#quest=…` or `#challenge=…` for the rest, by name. A link to an NSFW card asks for confirmation before showing it.

## Running it on your computer

Download the developer sheet as an Excel file (in Google Sheets: File → Download → Microsoft Excel), then make the entry files next to `index.html`. The exporter needs Python 3 and openpyxl (`pip install openpyxl`).

```
python3 tools/export.py sheet.xlsx .
```

The page loads those files with `fetch`, so open it through a local web server rather than by double-clicking `index.html`:

```
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## Files

- `index.html`: the whole app, with its markup, styles and script in one file
- `apple-touch-icon.png`: the icon iPhones and iPads use when the page is added to the home screen
- `tools/export.py`: the exporter that turns the developer sheet into the entry files
- `tools/nsfw_reviewed.json`: fingerprints of the NSFW entries that have been reviewed, with no entry text
- `.github/workflows/deploy.yml`: the workflow that builds and publishes the site

## Licence

Omni Gacha Roller is free software. You can redistribute it and modify it under the terms of the [GNU General Public License](LICENSE), version 3 or (at your option) any later version. The Omni Gacha site is also released under the GNU GPL v3.

This program comes with no warranty. See the [LICENSE](LICENSE) file for details.
