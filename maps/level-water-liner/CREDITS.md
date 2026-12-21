# Credits

Everything in this map was made for it. The ship, the pool, the furniture, the lamps and the fittings are modelled by the scripts in `source/`, and the light is calculated with Blender Cycles. No scans or other third-party models are included.

## Made with image and 3D models

- The surfaces `paint`, `teak`, `walnut`, `carpet`, `pile` and `wallpaper` start from pictures made with an OpenAI image model. The prompts are in `source/pictures.json`. `source/tex.py` makes the surfaces tile and derives roughness and relief.
- The two passengers were turned into 3D from such pictures with TRELLIS.2, then cleaned, recoloured and reduced.
- `tile`, `deck`, `fine`, `cloth` and `board` are drawn by scripts.

## Licence

The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0) and the scripts in `source/` and `water/` under the [MIT License](../../LICENSE-MIT).
