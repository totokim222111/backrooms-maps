# Credits

Everything in this map was made for it. The houses, trees, street lamps, the house on the crease, the lane and the yellow rooms are built by the scripts in `source/`, and the light is calculated by `source/tools/cbake.py`. The cars, the hydrant, the mailbox, the sofa, the armchair and the person with the umbrella were made in TRELLIS.2, each from one picture, and then closed, cleaned and made lighter by `source/assets.py`, `source/game/props_lite.py` and `source/game/props_blend.py`. The full models are not in this folder, only the light ones in `things.glb`. No scans or other third-party models are included.

## Textures and pictures

- Asphalt, brick, clapboard, shingles, paving, lawn, plaster, carpet, both wallpapers, the doors, the curtains and the rooms behind the windows start from pictures made with an OpenAI image model. They are in `source/img/` with their prompts in `source/img/prompts.json`.
- The pictures of the cars, the furniture and the person were made with the same image model. They are in `source/img/` as well.
- Everything else is drawn by `source/tex.py`: wood, bark, wool, snow, paint and the street signs.
- The words on the signs are set in a font that comes with Windows. The font itself is not included, only pictures of the words.

## Sound

Wind, tubes, the town overhead, and the streets that fold and open are calculated by `source/sound.py`. In the viewer, steps and switches are calculated in the browser.

## Licence

The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0) and the scripts in `source/` under the [MIT License](../../LICENSE-MIT).
