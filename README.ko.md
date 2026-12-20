# Backrooms maps

있어서는 안 될 장소를 담은 게임용 3D 맵 모음입니다. 맵마다 구운 조명, 충돌 모형, 낱개 소품이 일반 glTF 파일로 들어 있어 three.js, Godot, Unity, Unreal, Blender에서 열 수 있습니다.

[English](README.md)

## 맵 목록

| 맵 | 내용 | 크기 |
| --- | --- | --- |
| [MOTTOM 역](maps/mottom-station/) | 아무도 없는 지하철역. 선로 건너편 승강장이 이쪽과 완전히 거울처럼 똑같습니다. | 길이 56 m, 승강장 2개, 양쪽 터널 75 m씩 |
| [그랜드 아트리움](maps/atrium/) | 갤러리 두 층이 둘러싼 호텔 로비. 바닥 한가운데 놓인 건축 모형이 바로 이 건물이고, 그 안에도 모형이 있습니다. | 24 x 33 m, 높이 11.7 m |
| [다섯 번째 모퉁이](maps/fifth-corner/) | 네모를 한 바퀴 도는 복도 네 개. 하나는 걷는 동안 축을 따라 한 바퀴 돌고, 홀은 접혀 머리 위로 넘어오고, 유리 너머에서는 시간이 거꾸로 갑니다. 그리고 다섯 번째 모퉁이가 있습니다. | 복도 한 바퀴 24 x 27 m, 홀 60 x 84 m |
| [깊은 쪽](maps/deep-end/) | 탈의실을 나서면 물이 빠진 수영장이 있습니다. 물소리를 따라 환기창 뒤 통로로 들어가 보세요. P를 누르면 촬영 경로를 따라가거나 그 자리에서 직접 걸을 수 있습니다. | 순환로 216 m, 수영장 두 곳의 간격 28 m |
| [여섯 번째 층](maps/sixth-floor/) | 정육면체 안쪽 여섯 면이 모두 땅인 도시. 도로가 벽을 타고 올라 천장을 지나고, 중력도 함께 돕니다. 중앙 홀에서는 세 사람이 서로 다른 세 방향으로 똑바로 서 있습니다. | 한 변 256 m, 순환 도로 990 m, 물체 2,391개 |
| [차가운 선반](maps/cold-shelf/) | 부엌과 그 안의 냉장고. 작아져서 유리 선반에 서면 우유갑은 창문 켜진 집이고, 길 끝에는 블랙홀이 있습니다. 블랙홀 너머에는 냉장고 360,788대가 얼음 격자를 이루고, 그 얼음은 부엌 수도꼭지에 맺힌 물방울 안에 있습니다. | 선반 86 x 400 m, 부엌은 실제의 150배 크기 |

## 브라우저에서 걸어 보기

브라우저는 `file://`에서 모델을 읽지 못하므로 간단한 웹 서버가 필요합니다.

```
git clone https://github.com/totokim222111/backrooms-maps
cd backrooms-maps
python -m http.server 8000
```

`http://localhost:8000/viewer/`를 엽니다. 다른 맵은 주소 끝에 `?map=<폴더 이름>`을 붙입니다. 예: `http://localhost:8000/viewer/?map=atrium`

W A S D로 걷고 Shift로 달리고 Space로 뜁니다. 역에서는 T로 열차를 부르고, 아트리움에서는 L로 모형 뚜껑을 엽니다. 다섯 번째 모퉁이에서는 F로 홀을 접고, T로 두 번째 복도의 꼬임을 풀고, 복도 끝 구멍 앞에서 H로 공간 전체를 4차원으로 돌립니다. 여섯 번째 층에서는 1~6으로 그 층에 가고, 중앙 홀에서 G를 누르면 바라보는 벽이 바닥이 되고, F로 날아다닙니다. 차가운 선반에서는 O로 냉장고를 여닫고, E로 작아지거나 커지고, 1~5로 부엌·선반·블랙홀·격자·물방울에 가고, F로 날고, T로 손전등을 켜고, P로 영상이 지나간 길을 따라갑니다. R은 처음 위치, M은 소리 끄기입니다.

여섯 번째 층과 차가운 선반은 여유 메모리가 1 GB쯤 있는 데스크톱 그래픽 카드가 필요합니다. 차가운 선반은 처음에 180 MB를 받습니다. 주소 끝에 `&q=low`를 붙이면 가볍게 그립니다.

## 폴더 구조

- `maps/<이름>/station.glb`, `atrium.glb`, `fifth_corner.glb`, `sixth_floor.glb`: 맵 전체(파일 이름은 `scene.json`에 있음). 차가운 선반은 `shelf.glb`와 `kitchen.glb` 두 개
- `maps/<이름>/*_collision.glb`: 단순한 충돌 모형
- `maps/<이름>/lightmap*.png`, `.exr`: 벽과 바닥에 쓰는 구운 조명(두 번째 UV)
- `maps/<이름>/scene.json`: 치수, 시작 위치, 조명 위치, 움직이는 부분
- `maps/<이름>/props/`: 낱개 소품
- `maps/<이름>/textures/`: 반복해서 쓸 수 있는 PBR 재질
- `maps/sixth-floor/light/`: 3차원 격자로 구운 조명
- `maps/sixth-floor/gravity/`: 위치마다 어느 쪽이 아래인지 알려 주는 함수(JavaScript)
- `maps/cold-shelf/scale/`, `hole/`, `far/`: 크기와 중력 함수, 블랙홀 셰이더, 격자를 이루는 냉장고
- `maps/cold-shelf/film/`: 영상의 카메라 경로
- `maps/fifth-corner/warps/`: 공간을 휘게 하는 수식(GLSL과 JavaScript)
- `maps/fifth-corner/variants/`: 이미 휘어진 상태로 만든 일반 메시
- `maps/<이름>/source/`: 맵을 만드는 Blender Python 스크립트
- `viewer/`: 걸어 다니는 뷰어(`spaces.js`에 휘는 공간의 동작, `sixth-floor/`에 중력이 여러 방향인 공간의 걷기, `cold-shelf/`에 크기가 여러 단계인 공간의 걷기가 들어 있음)

1 단위는 1 m이고 Y축이 위, 바닥 높이는 0입니다. 여섯 번째 층은 정육면체의 한가운데가 원점입니다. 차가운 선반의 1 단위는 150배 작아진 사람에게 1 m이고, 원점은 선반 앞쪽 모서리입니다.

## 출처와 라이선스

외부 자료의 출처는 맵 폴더의 `CREDITS.md`에 있습니다. 다섯 번째 모퉁이, 여섯 번째 층, 차가운 선반에는 외부 자료가 없습니다. 여섯 번째 층의 바탕 재질 일곱 가지와 나뭇잎, 차가운 선반의 바탕 재질과 포장 인쇄와 음식 네 가지는 이미지 생성 모델로 만든 그림에서 시작했습니다.

- **맵:** `maps/` 아래에서 스크립트를 뺀 모든 파일은 [CC BY 4.0](LICENSE-CC-BY-4.0)입니다. 출처를 밝히면 게임이나 영상에 쓰고 고칠 수 있으며, 상업적으로 써도 됩니다.
- **코드:** `viewer/`, `maps/*/warps/`, `maps/*/gravity/`, `maps/*/scale/`, `maps/*/hole/`, `maps/*/source/`의 스크립트는 [MIT](LICENSE-MIT)입니다.
- **외부 스캔 자료:** 출처 문서에 적힌 Poly Haven 파일은 그대로 CC0입니다.

출처는 이렇게 적으면 됩니다.

> "MOTTOM station" from Backrooms maps by totokim222111, https://github.com/totokim222111/backrooms-maps, CC BY 4.0
