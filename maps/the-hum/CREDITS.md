# Credits

Everything in this map was made for it. The hall, the corridor, the room and the hollow are built by the scripts in `source/`, the light is calculated with Blender Cycles, and every sound is computed. No scans, recordings or other third-party models are included.

## Made with an image model

- The surfaces `wall`, `carpet` and `ceil`, photographed and painted, start from pictures made with an OpenAI image model. The pattern of the wallpaper is drawn by `source/motif.py` and was given to the model as a drawing to follow. `source/tex.py` makes the surfaces tile and derives roughness and relief.
- The man in the raincoat, the hand and the leg start from such pictures too. `source/people.py` turns their outline into a closed skin. He is invented and shows no real person.
- The prompts are in `source/pictures.json`.

Wood, metal, stains, water, outlines and the figure without a sound are drawn by scripts and shaders.

## Ideas

The yellow office that never ends is a story told by many people on the internet. No design, name, logo or footage from any film or game is used here. Rooms that fold, sound that can be seen and people made of ink are old ideas from books, films and comics.

## Licence

The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0) and the scripts in `source/` and `waves/` under the [MIT License](../../LICENSE-MIT).
