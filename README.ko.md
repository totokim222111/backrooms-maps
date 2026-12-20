# Backrooms maps

있어서는 안 될 장소를 담은 게임용 3D 맵 모음입니다. 맵마다 구운 조명, 충돌 모형, 낱개 소품이 일반 glTF 파일로 들어 있어 three.js, Godot, Unity, Unreal, Blender에서 열 수 있습니다.

[English](README.md)

## 맵 목록

| 맵 | 내용 | 크기 |
| --- | --- | --- |
| [MOTTOM 역](maps/mottom-station/) | 아무도 없는 지하철역. 선로 건너편 승강장이 이쪽과 완전히 거울처럼 똑같습니다. | 길이 56 m, 승강장 2개, 양쪽 터널 75 m씩 |

## 브라우저에서 걸어 보기

브라우저는 `file://`에서 모델을 읽지 못하므로 간단한 웹 서버가 필요합니다.

```
git clone https://github.com/totokim222111/backrooms-maps
cd backrooms-maps
python -m http.server 8000
```

`http://localhost:8000/viewer/`를 엽니다. 다른 맵은 주소 끝에 `?map=<폴더 이름>`을 붙입니다.

W A S D로 걷고 Shift로 달리고 Space로 뜁니다. T는 열차 호출, R은 처음 위치, M은 소리 끄기입니다.

## 폴더 구조

- `maps/<이름>/station.glb`: 맵 전체
- `maps/<이름>/station_collision.glb`: 단순한 충돌 모형
- `maps/<이름>/lightmap.png`, `.exr`: 벽과 바닥에 쓰는 구운 조명(두 번째 UV)
- `maps/<이름>/scene.json`: 치수, 시작 위치, 조명 위치, 열차 경로
- `maps/<이름>/props/`: 낱개 소품
- `maps/<이름>/textures/`: 반복해서 쓸 수 있는 PBR 재질
- `maps/<이름>/source/`: 맵을 만드는 Blender Python 스크립트
- `viewer/`: 걸어 다니는 뷰어

1 단위는 1 m이고 Y축이 위, 바닥 높이는 0입니다.

## 출처와 라이선스

외부 자료의 출처는 맵 폴더의 `CREDITS.md`에 있습니다. 이 저장소의 맵과 코드에 적용할 라이선스는 아직 정하지 않았습니다.
