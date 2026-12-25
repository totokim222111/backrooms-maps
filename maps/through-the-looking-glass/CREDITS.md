# Credits

Everything in this map was made for it or for another map in this repository. The rooms, the clocks, the chess pieces, the furniture, the frames, the plants and all other things are modelled by the scripts in `source/`, and the light is calculated by the renderer there. No scans or other third-party models are included.

## Textures and pictures

- `wood`, `damask` and `night` (the wallpapers), `marble`, `plaster`, `leather`, `parch`, `china`, `bark` and `moss` come from [Three-Scale Hall](../three-scale-hall/CREDITS.md), where they start from pictures made with an OpenAI image model. `cloth`, `fine` and `maps` come from there too and are drawn by scripts.
- `brick`, `carpet` and `ceil` come from [Merry Christmas, Level 0](../merry-christmas-level-0/CREDITS.md) and start from pictures made with an image model. `plank`, `curtain` and `wool` come from there too and are drawn by a script.
- `concrete` and `grass` come from [The Sixth Floor](../sixth-floor/CREDITS.md), by way of [The Hollow Earth](../hollow-earth/CREDITS.md), and start from pictures made with an OpenAI image model. `tilew`, `tilea`, `mosaic` and `lens` come from The Hollow Earth and are drawn by a script.
- `chess`, `dial`, `spines`, `signs` and `page` are drawn by `source/tex.py` and `source/game/export.py`. The words are set in fonts that come with Windows. The fonts themselves are not included, only pictures of the words.

## Words

The page in the library shows the first lines of "Jabberwocky" from *Through the Looking-Glass, and What Alice Found There* by Lewis Carroll, 1871. The book is in the public domain.

## Sound

The viewer computes every sound in the browser. There are no recordings.

## Code

- `source/vkh/vk.h` holds definitions from the [Vulkan headers](https://github.com/KhronosGroup/Vulkan-Headers) by The Khronos Group, licensed under Apache 2.0 or MIT. It is only needed to calculate the light again.
- The triangles were reduced with [meshoptimizer](https://github.com/zeux/meshoptimizer) (MIT). The viewer uses [three.js](https://github.com/mrdoob/three.js) (MIT).

## Ideas

The way through a looking-glass above a fire, the room behind it, the backward poem, the chess game and the last square are after Lewis Carroll's book. The empty yellow office is a story told by many people on the internet. The rooms are new, and no design, picture, name, logo or footage from any film, game or illustrated edition is used here.

## Licence

`totokim222111`. The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0), the scripts in `source/` and the viewer in `viewer/through-the-looking-glass/` under the [MIT License](../../LICENSE-MIT).
