# Cases

101 encrypted case zips (`case_000.zip` to `case_100.zip`, ~371 MB total) are **not committed to git**. Download them from the shared Drive folder and put the `.zip` files in this directory; `.gitignore` keeps them out of commits.

Drive folder: https://drive.google.com/drive/u/2/folders/12jKbZr6TAxk0pXZUO9q8u0_LP-VvpZ6O (zip: "[PUBLIC] Road to Start HACK", subfolder `Cases/`)

Notes from inspecting the archives:
- Each zip holds `description.txt`, `invoices.pdf`, `policy.txt` and sometimes a photo (`photo.png` or `photo.jpg`).
- They are password-protected. The key for each game comes from `GET /api/games/{id}/key` once the game has started (needs the team API key). macOS `unzip` cannot open them; use 7-Zip: `7z x case_000.zip -p<key>`.
- `case_000.zip` is the permanent test case (game 0).
