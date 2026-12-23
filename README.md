# The Cat Clearly Did Not Knock Over That Mug

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-orange)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)

Entry for the make.fun bounty: https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d

A pure-Python-stdlib procedural illustration of a wide-eyed orange tabby
sitting perfectly still beside a freshly toppled red coffee mug. The spill,
the wet paw-print trail, and one coffee-stained paw quietly contradict the
total innocence on its face. Rendered at 2048x2048 with a hand-written
rasterizer (shapes, gradients, alpha blending) and box-downscaled to
1024x1024 for anti-aliasing; the PNG is encoded with `zlib`/`struct`.
No third-party packages, no fonts, no network.

## Run

```sh
python3 main.py
```

Writes the 1024x1024 image to `/output/entry.png` (falling back to
`./entry.png` when `/output` is not writable). Output is deterministic:
every run produces byte-identical bytes.
