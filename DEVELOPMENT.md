# Terminal profile

Edit the profile fields in `profile.json`. The Trefoil and layout live in
`scripts/update_profile.py`. Run `python3 scripts/update_profile.py` from the
repository root to regenerate the four SVGs and update the image URLs in
`README.md`. The generator works offline with the Python standard library.

GitHub Actions runs on changes to the configuration, generator or workflow,
and on manual dispatch. The README selects the theme and screen size using
`<picture>`. Each image filename includes a content hash to refresh cached artwork.
