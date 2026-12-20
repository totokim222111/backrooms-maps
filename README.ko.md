# Backrooms maps

있어서는 안 될 장소를 담은 게임용 3D 맵 모음입니다. 맵마다 구운 조명, 충돌 모형, 낱개 소품이 일반 glTF 파일로 들어 있어 three.js, Godot, Unity, Unreal, Blender에서 열 수 있습니다.

[English](README.md)

## 맵 목록

| 맵 | 내용 | 크기 |
| --- | --- | --- |
| [MOTTOM 역](maps/mottom-station/) | 아무도 없는 지하철역. 선로 건너편 승강장이 이쪽과 완전히 거울처럼 똑같습니다. | 길이 56 m, 승강장 2개, 양쪽 터널 75 m씩 |
| [그랜드 아트리움](maps/atrium/) | 갤러리 두 층이 둘러싼 호텔 로비. 바닥 한가운데 놓인 건축 모형이 바로 이 건물이고, 그 안에도 모형이 있습니다. | 24 x 33 m, 높이 11.7 m |

## 브라우저에서 걸어 보기

브라우저는 `file://`에서 모델을 읽지 못하므로 간단한 웹 서버가 필요합니다.

```
git clone https://github.com/totokim222111/backrooms-maps
cd backrooms-maps
python -m http.server 8000
```

`http://localhost:8000/viewer/`를 엽니다. 다른 맵은 주소 끝에 `?map=<폴더 이름>`을 붙입니다. 예: `http://localhost:8000/viewer/?map=atrium`

W A S D로 걷고 Shift로 달리고 Space로 뜁니다. 역에서는 T로 열차를 부르고, 아트리움에서는 L로 모형 뚜껑을 엽니다. R은 처음 위치, M은 소리 끄기입니다.

## 폴더 구조

- `maps/<이름>/station.glb` 또는 `atrium.glb`: 맵 전체(파일 이름은 `scene.json`에 있음)
- `maps/<이름>/*_collision.glb`: 단순한 충돌 모형
- `maps/<이름>/lightmap.png`, `.exr`: 벽과 바닥에 쓰는 구운 조명(두 번째 UV)
- `maps/<이름>/scene.json`: 치수, 시작 위치, 조명 위치, 움직이는 부분
- `maps/<이름>/props/`: 낱개 소품
- `maps/<이름>/textures/`: 반복해서 쓸 수 있는 PBR 재질
- `maps/<이름>/source/`: 맵을 만드는 Blender Python 스크립트
- `viewer/`: 걸어 다니는 뷰어

1 단위는 1 m이고 Y축이 위, 바닥 높이는 0입니다.

## 출처와 라이선스

외부 자료의 출처는 맵 폴더의 `CREDITS.md`에 있습니다.

- **맵:** `maps/` 아래에서 스크립트를 뺀 모든 파일은 [CC BY 4.0](LICENSE-CC-BY-4.0)입니다. 출처를 밝히면 게임이나 영상에 쓰고 고칠 수 있으며, 상업적으로 써도 됩니다.
- **코드:** `viewer/`와 `maps/*/source/`의 스크립트는 [MIT](LICENSE-MIT)입니다.
- **외부 스캔 자료:** 출처 문서에 적힌 Poly Haven 파일은 그대로 CC0입니다.

출처는 이렇게 적으면 됩니다.

> "MOTTOM station" from Backrooms maps by totokim222111, https://github.com/totokim222111/backrooms-maps, CC BY 4.0
