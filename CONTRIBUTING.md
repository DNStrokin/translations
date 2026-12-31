# Reviewing a language

Thank you! Here's how a review works.

## The file

Each text in `radio/<code>.po` looks like this:

```
#: src/slot.rs:501
#, fuzzy
msgid "Audio opens above this level."
msgstr "L'audio s'ouvre au-dessus de ce niveau."
```

- `msgid` is the English. Never change it.
- `msgstr` is your language. Fix it if it's wrong, awkward or too long.
- `#, fuzzy` means "AI draft, not checked yet". **Delete that line once you're happy with the text.** Only texts without it ship.
- `msgctxt "rm08"` is the RM-08's wording (its keys have other names). `msgctxt "xl"` is Ferrite XL's, for big text: keep it as short as the English.

## Rules

- **Short.** The screen is 240 pixels wide. Aim for no more than the English length. Use the abbreviations hams in your language know.
- **Keep** `{}` (a value the radio fills in), `\n` (a line break), key names (MENU, OK, BACK, PTT, SIDE1, #...), menu paths like `MENU 0 7 2`, and acronyms (APRS, CTCSS, VFO, ...).
- **Be consistent.** Use the same word for squelch, repeater, offset, slot... everywhere. Note your choices in `glossary/<code>.md`.
- **255 bytes at most** per text (the radio's limit).

## Sending your changes

- **Easiest: the site.** https://ferritefw.github.io/translations/ — click a translation to edit it, ✓ Correct to approve a draft, then Send. One GitHub issue opens, filled in; tick the agreement box and submit. A bot prepares the change and a maintainer merges it.
- **In the browser:** open your `.po` file on GitHub, press the pencil icon, edit, and choose "Propose changes". GitHub opens the pull request for you.
- **With git:** fork, edit, and open a pull request. Run `python3 tools/check.py` first: it must report 0 errors.
- Small pull requests are fine: a hundred texts at a time is easier to check than eight hundred.

The first time, tick the contributor agreement box in the pull request. It covers everything you send to Ferrite after that.

## When the English changes

The maintainers run `tools/extract.py` and `tools/merge.py`. A changed English text keeps your old translation, marked `#, fuzzy` again for you to check. New texts arrive empty, and the AI drafts them.
