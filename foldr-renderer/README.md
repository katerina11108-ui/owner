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
