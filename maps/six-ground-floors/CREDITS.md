# Credits

Everything in this map was made for it. The building, the shop fittings, the plants, the mannequins, the train and the popcorn carts are modelled by the scripts in `source/`, and the light is calculated by the renderer in `source/gl/`. No scans or other third-party models are included.

## Textures and pictures

- The shop walls (`w_*`), the floors (`f_*`) and the front of the arcade machines (`arcade`) start from pictures made with an OpenAI image model. The pictures are in `source/img/` and the prompts in `source/img/prompts.json`. `source/tex.py` makes the floors repeat and derives relief.
- The koi, the carousel horses and the teddy bears start from pictures by the same model, cut out in `source/assets/in/`. `source/puff.py` blows each of them up into a rounded body.
- Everything else is drawn by `source/tex.py` and `source/figures.py`: signs, clocks, awnings, cloth, leather, mosaic and wood.
- The signs are set in fonts that come with Windows. The fonts themselves are not included, only pictures of the words. Without them the script uses another font.

## Ideas

The place is invented. Rooms with several directions of gravity and stairs that can be used from two sides are old ideas. No design, name, logo or footage from any other work is used here.

## Licence

The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0) and the scripts in `source/` and `gravity/` under the [MIT License](../../LICENSE-MIT).
