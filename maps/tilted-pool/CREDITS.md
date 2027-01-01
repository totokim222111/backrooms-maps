# Credits

Everything in this map was made for it or for another map in this repository. The rooms, the loungers, the chairs, the balls and all other things are modelled by the scripts in `source/`, and the light is calculated by the renderer there. No scans or other third-party models are included.

## Textures and pictures

- `tilew`, `tilea`, `mosaic`, `smallw`, `slip`, `num` and `signs` are drawn by `source/tex.py`. The words are set in Arial Bold, a font that comes with Windows. The font itself is not included, only pictures of the words.
- `concrete`, `ceil`, `lens` and `cloth` come from [The Hollow Earth](../hollow-earth/CREDITS.md), which says where they start from.

## Sound

The steps and the sound of the rooms in `viewer/rooms/sounds/` were made with an OpenAI sound model and cut by a script. Nothing was recorded in a real place.

## Code

- `source/vk/vk.h` holds definitions from the [Vulkan headers](https://github.com/KhronosGroup/Vulkan-Headers) by The Khronos Group, licensed under Apache 2.0 or MIT. It is only needed to calculate the light again.
- The triangles were reduced with [meshoptimizer](https://github.com/zeux/meshoptimizer) (MIT). The viewer uses [three.js](https://github.com/mrdoob/three.js) (MIT).

## Ideas

The place is invented. Empty indoor pools without an end are a story told by many people on the internet. No design, name, logo or footage from any other work is used here.

## Licence

`totokim222111`. The map is licensed under [CC BY 4.0](../../LICENSE-CC-BY-4.0), the scripts in `source/` and the viewer in `viewer/rooms/` under the [MIT License](../../LICENSE-MIT).
