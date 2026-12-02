# Foldr — fur & feather renderer (prototype)

Reference implementation of the strand renderer used for the realistic folder
materials in the Foldr Figma file (06 Handoff §6).

```
python3 fur.py zebra            # fur: leopard-pink, cow, zebra, brown, yellow, giraffe, brown-cow
python3 fur.py marabou          # down
python3 fur.py plumage-blush    # feathers: plumage-blush, plumage-teal, plumage-guinea
```

Output: `fur-<name>.png`, 512×512 RGBA (rendered at 1024, downsampled).
Deterministic by seed — same input, same folder. Requires numpy + Pillow.
`renders/` holds the outputs used in Figma.

## Photo covers

```
python3 cover.py   # writes photo-*.jpg (procedural demo photos) and cover-*.png
```

`render(photo, out, mode)` wraps any PIL image around the folder:
`mode='whole'` (photo continues onto the back, parallax + shade) or
`mode='front'` (back = average tint of the photo). Reuses `fur.py` masks,
paper sheet, contact and drop shadows.

## Smart folders

```
python3 smart.py   # smart-collage.png, smart-album.png, smart-docpeek.png
```

- `collage(photos)` — 2×2 grid of the newest photos for "Cover from contents".
- `doc_peek(out)` — taller paper sheet showing the first page of a document.
- Deadline states (`deadline-*.png`) = `cover.render(smart.solid(rgb), …, 'front')`
  with calm / soon / today / overdue / done colours; the countdown sticker is
  composited on top.

`mode='front'` now maps the image to the front panel only (whole photo visible).

## Kits & seasons

```
python3 kits.py   # kit-chrome/holo/tartan/gingham/snow/pumpkin.png + wallpaper.jpg
```

Procedural materials for the Y2K (chrome, holo), Old money (tartan), Cottagecore
(gingham) kits and the Winter / Halloween seasons, rendered with `cover.render`.
