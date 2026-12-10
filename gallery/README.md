# Wedding gallery

The site's Gallery section reads `photos.json` in this folder. While it is empty, the site shows
"The album opens after the pheras". As soon as it lists photos, the album appears, with a filter
for each ceremony, a full-screen viewer and a download button.

## Adding photos (recommended)

1. Put the photos in a folder with one sub-folder per ceremony, named like the ceremony:
   `Ganesh Nimantran`, `Baan`, `Mayra`, `Lagan Dastur`, `Sangeet`, `Engagement`, `Haldi`,
   `Mehndi`, `Bindori`, `Nikasi`, `Baraat`, `Phere` (any capitalisation works).
2. From the repo folder run:

       python tools/add_photos.py "C:/path/to/photos" --push

   It turns each photo the right way up, makes a web-size copy (2000 px) and a thumbnail,
   adds them to `photos.json` and pushes to GitHub. Run it again with more photos at any time;
   photos already added are skipped.

Needs Python 3 and Pillow (`pip install pillow`; for iPhone HEIC photos also `pip install pillow-heif`).

## Quick upload from the GitHub website

If `photos.json` is empty, the site also shows any image placed in `gallery/<Ceremony>/`,
so you can upload with "Add file > Upload files" on github.com. Those are shown at full size,
so keep this for a handful of photos and use the script for the full album.
