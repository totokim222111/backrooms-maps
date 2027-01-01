# Credits

Everything in this map was made for it or for another map in this repository. The rooms, the scale, the lane lines, the balls and everything outside are modelled by the scripts in `source/`, and the light is calculated by the renderer there. No scans or other third-party models are included.

## Textures and pictures

- `tilew`, `tilea`, `mosaic`, `smallw`, `slip`, `dial` and `signs` are drawn by `source/tex.py`. The words are set in fonts that come with Windows. The fonts themselves are not included, only pictures of the words.
- `concrete`, `ceil`, `lens`, `cloth` and `wood` come from [The Hollow Earth](../hollow-earth/CREDITS.md), which says where they start from.
- The light blue suitcase and its picture are made by a script. It is somewhere in most of our films.

## Sound

The steps and the sound of the rooms in `viewer/rooms/sounds/` were made with an OpenAI sound model and cut by a script. Nothing was recorded in a real place.

## Code

- `source/vk/vk.h` holds definitions from the [Vulkan headers](https://github.com/KhronosGroup/Vulkan-Headers) by The Khronos Group, licensed under Apache 2.0 or MIT. It is only needed to calculate the light again.
- The triangles were reduced with [meshoptimizer](https://github.com/zeux/meshoptimizer) (MIT). The viewer uses [three.js](https://github.com/mrdoob/three.js) (MIT).

## Ideas

That one cannot feel the difference between weight and speeding up is an old thought of Albert Einstein from 1907. The place is invented. Empty indoor pools without an end are a story told by many people on the internet. No design, name, logo or footage from any other work is used here.

## Licence

`totokim222111`. The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0), the scripts in `source/` and the viewer in `viewer/rooms/` under the [MIT License](../../LICENSE-MIT).
