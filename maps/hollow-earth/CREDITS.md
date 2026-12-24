# Credits

Everything in this map was made for it or for another map in this repository. The town, the terraces, the pool hall, Level 0, the plants and the things in them are modelled by the scripts in `source/`, and the light is calculated by the renderer there. No scans or other third-party models are included.

## Textures and pictures

- `siding`, `shingle`, `rooms` (what one sees behind the windows) and `globe` start from pictures made with an OpenAI image model. The pictures are in `source/img/` and the prompts in `source/img/prompts.json`. A fifth picture there, `hedge`, is only used by the scripts and is in none of the finished files. The map on the globe is a picture, not a correct map.
- `asphalt`, `grass`, `concrete` and `bark` come from [The Sixth Floor](../sixth-floor/), where they also start from pictures made with an OpenAI image model. `cloth` comes from there too and is drawn by a script.
- `wallpaper`, `carpet` and `wood` come from [The Fifth Corner](../fifth-corner/) and are drawn by a script.
- `ceil` and `lens` come from [The Infinite Toy Store](../infinite-toy-store/) and are drawn by a script.
- `tilew`, `tilea`, `mosaic`, `brick`, `paper` and `signs` are drawn by `source/tex.py`. The signs are set in Arial Bold, a font that comes with Windows. The font itself is not included, only pictures of the words.

## Models from other maps

- The cars and some things along the street are made by the scripts of [The Sixth Floor](../sixth-floor/).
- The figure comes from [Six Ground Floors](../six-ground-floors/).

## Code

- `source/vk/vk.h` holds definitions from the [Vulkan headers](https://github.com/KhronosGroup/Vulkan-Headers) by The Khronos Group, licensed under Apache 2.0 or MIT. It is only needed to calculate the light again.

## Ideas

The place is invented. That the earth could be hollow, with shells that turn inside it, is an old idea: the astronomer Edmond Halley wrote about it in 1692. No design, name, logo or footage from any other work is used here.

## Licence

The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0) and the scripts in `source/` under the [MIT License](../../LICENSE-MIT).
