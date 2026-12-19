# Sir Dee — 2027 content

Content for the Sir Dee Facebook Page (facebook.com/sirdee.ph).

- `sirdee_2027.csv` — all 730 posts for 2027 (6:30 AM and 7:00 PM Manila, every day). Columns: post_date, time_slot, pillar, format, caption, hashtags, media_link, status, slot_key. Imported into the "Sir Dee Content Queue" Google Sheet with IMPORTDATA.
- `reels/` — 313 animated reels (1080x1920, ~10s), one per reel slot, named by date.
- `content/` — the writing banks the schedule is built from.
- `tools/` — scripts that build the CSV, render the reels (Python + Pillow + ffmpeg), and generate each reel's original lo-fi music bed (`make_music.py`, numpy/scipy, royalty-free).

A Make.com scenario ("Sir Dee Auto Post") reads the sheet twice a day and posts the row whose slot_key matches the current Manila date and AM/PM.
