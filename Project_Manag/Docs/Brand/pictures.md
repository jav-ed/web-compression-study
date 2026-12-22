# Pictures

The two pictures GitHub shows for this repository, both drawn from one page: `Code/Brand/brand_Picture.html`.

| File | Use |
|---|---|
| `social-preview.png` | The GitHub social preview (1280 by 640), what a shared link shows. Uploaded in the browser under Settings, General, Social preview (last on 2026-12-22). |
| `readme-opening-light.svg`, `readme-opening-dark.svg` | The opening of the README (1280 by 420). |

Every measured level of the three codecs from `Charts/frontier.csv`: further right costs more CPU time (a logarithmic scale), further down is a smaller file. The large dots are the levels the study recommends.

Draw them again after a change, with the helper of the `open-source` skill:

```bash
draw=.agents/skills/open-source/Code/draw_Image.py
out=Project_Manag/Docs/Brand
python3 $draw Code/Brand/brand_Picture.html $out/social-preview.png 1280x640
python3 $draw Code/Brand/brand_Picture.html $out/readme-opening-light.svg 1280x420 light
python3 $draw Code/Brand/brand_Picture.html $out/readme-opening-dark.svg 1280x420 dark
```

The fonts are read from the docs repository of compressor. The top of the page holds the path to it. The skill's page on the social preview explains the upload.
