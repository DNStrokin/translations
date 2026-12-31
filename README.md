# Ferrite translations

Help put Ferrite, the free firmware for the Radtel RT-950 Pro and RM-08, into your language.

- **One firmware, many languages.** A language is a text pack in the radio's SPI flash, installed by Ferrite Console. Pick it in the menu. A text not translated yet shows in English.
- **AI drafts, checked by people.** Every language starts as a machine draft. A native speaker reviews it, and only reviewed texts ship.
- **Native speakers wanted.** Browse every language at **https://ferritefw.github.io/translations/**: English beside the translation, what needs review, and an edit link on every text.

## How you can help

1. **Review your language** (the biggest help) on **https://ferritefw.github.io/translations/**: click a translation to fix it, or press ✓ Correct on a draft that reads right, then press Send. It opens one GitHub issue with everything filled in, and your changes go in from there. No git, no files.
2. **Fix one wording.** Spotted a bad word on your radio? [Report it](https://github.com/FerriteFW/translations/issues/new?template=wording.yml). No git needed.
3. **Become a language's reviewer.** [Say hello](https://github.com/FerriteFW/translations/issues/new?template=reviewer.yml) and we'll add you to the list.

## What's here

- `radio/ferrite.pot`: the radio's English texts (generated from the firmware: don't edit).
- `radio/<code>.po`: one file per language.
- `languages.tsv`: the languages and their reviewers.
- `tools/`: the extractor, the checker and the draft helper.

Languages in Greek, Cyrillic, Japanese and Korean scripts need new fonts on the radio, so they ship later. Their texts can be reviewed now.

## Licence

PolyForm Noncommercial 1.0.0, like Ferrite ([LICENSE.md](LICENSE.md)). Contributions need the [contributor agreement](https://github.com/FerriteFW/ferrite/blob/main/CLA.md), once.

Questions: the [Discord](https://discord.gg/fYygBVD2Kx) or an issue here.
