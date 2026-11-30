# 안산 다큐 영상 등장인물 명단

모든 인물은 AI 영상 제작·공개에 본인 동의를 확인함 (2026-11-16 대화).
힉스필드(Higgsfield) Elements 와 업로드 사진(media_input) ID — 새 세션에서 사진을 다시 첨부하지 않고 재사용할 때 사용.

| 등록 이름 | 직함 / 역할 | 이름 자막 | Higgsfield Element ID | 사진 media ID | 쓴 장면 |
|---|---|---|---|---|---|
| 김민주 | 대표 | 대표 김민주 | 9ce50302-bf4c-4f18-b06f-7868bcd3c294 | 4f20a40a-5b93-4d22-ad04-7101e349f1c1 | 다문화 거리, 지하철역, 일출 호숫가(엔딩) |
| 권순태 | 사무국장 · 노인 요양원 운영 | 사무국장 권순태 | 6d4d9cfc-5973-41a6-bb71-5a1a39f3922f | 0b5f4865-5615-4a10-b868-7af1ae066043 | 창밖 야경, 공장 옆길, 편의점 앞 테이블, 요양원 어르신 돌봄 |
| 한용섭 | 기획위원장 · 치과 상담 직원(의사 아님) | 기획위원장 한용섭 | 2319df71-9378-4f50-a1ff-34c8ffed57f9 | 49c51f4b-b44a-4d0f-8431-9ad1a26d2b9c | 치과 상담실 |
| 페인트여성 | 페인트 판매업 | 없음 | 495bb920-5f75-4117-97d1-9d7ae2523fb5 | 01dd0859-6e76-42c5-ba96-eee5ad8b5aea | 페인트 매장 |
| 카키여성 | (직업 미상) | 없음 | 7676b0a9-ed9e-4377-90ba-cb34044470fb | e864a6d1-0c32-4bd7-86ad-54d475e43c3f | 골목 벤치에서 이웃과 대화 |

## 목소리

| 이름 | 종류 | ID | 비고 |
|---|---|---|---|
| 안산 내레이션 (내 목소리) | 사용자 본인 복제 목소리 (element) | 3730d134-8a3a-4e75-982a-382a67073f25 | seed_audio 와 함께 사용 |
| Sterling | 남성 기본 목소리 (preset) | dc382508-c8bd-443c-8cb2-46e57b8d2e6f | 최종본은 text2speech_v2 + ElevenLabs 엔진 |
| Sienna | 여성 기본 목소리 (preset) | 41023a48-71ab-478a-bea7-c7b5a78f6b36 | |

## 사용 메모

- 영상 생성(Seedance 2.5)에는 `mode: omni_reference` + `medias: [{role: image_references, value: <사진 media ID>}]` 로 사진을 참조.
- Element ID(`<<<element_id>>>`)는 Seedance 2.0, Kling 3.0(시작 이미지 필요), Cinema Studio 등 Elements 지원 모델에서 프롬프트에 넣어 사용.
- 크레딧 절약: 시안은 Seedance 2.0 Mini(5) → 확정은 Seedance 2.5 720p(35) → 마무리 업스케일(1).
