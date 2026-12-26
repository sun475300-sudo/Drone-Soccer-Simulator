# Imperial Wings · 드론축구 시뮬레이터

[English](README.en.md)

Windows에서 키보드나 USB 조종기로 연습하는 드론축구 시뮬레이터입니다. 경기장 밖 조종자 시점(LOS)에서 조종하고, 기본 비행은 기체를 수평으로 되돌려 주는 ANGLE입니다. 모터 힘과 강체 물리로 비행하지만, 실제 기체의 실측 특성을 보증하는 모델은 아닙니다.

![첫 비행 안내 화면](https://raw.githubusercontent.com/sun475300-sudo/Drone-Soccer-Simulator/v0.7.13-rc1/docs/images/v0.7.13-first-flight-ko-720.png)

화면은 v0.7.13-rc1에서 촬영했습니다.

## 드론축구가 뭔가요?

둥근 보호망을 두른 드론이 공이 되는 5대5 경기입니다. 지름 40 cm인 드론을 조종해 상대 팀의 둥근 골대(안지름 60 cm)를 통과하면 점수를 얻습니다. 골을 넣을 수 있는 기체는 팀마다 한 대인 **스트라이커**뿐이고, 나머지는 길을 열거나 골대를 막습니다. 한 세트는 3분입니다. 수치의 출처는 [규정 정리](docs/rules-sources-2026.md)에 있습니다.

이 프로그램에서는 실제 드론 없이 컴퓨터로 연습할 수 있습니다.

![처음 시작하는 순서](docs/images/how-it-works-ko.svg)

아래 [다운로드와 실행](#download-steps)부터 차례로 따라 하면 됩니다.

## 버전 현황

| 구분 | 버전 | 상태 |
|---|---|---|
| 공개 시험판 | [v0.7.15-dev-safety3](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/tag/v0.7.15-dev-safety3) | 2026-10-29 공개, 정식 완성판 아님 |
| `main` 소스 | v0.7.15-dev-safety3 + 이후 수정 | 2026-12-24에 통합. 이후 수정한 내용은 아직 실행 파일로 배포하지 않음 |
| 개발본 | 0.7.22 | 2026-11-02 기준, 개발 PC에만 있음. `main`에 아직 없음 |

이전 버전의 개발 기록은 [이전 README](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/7b71d578902fb628a44e68be147bbead1fd7404f/README.md)와 [검증 기록](docs/verification.md)에 있습니다.

<a id="download-steps"></a>
<a id="run-steps"></a>
<a id="windows-run"></a>
## 다운로드와 실행

[설치 EXE](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/download/v0.7.15-dev-safety3/ImperialWings-Setup-0.7.15-dev-safety3.exe) · [Windows ZIP](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/download/v0.7.15-dev-safety3/ImperialWings-0.7.15-dev-safety3.zip) · [SHA-256 목록](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/download/v0.7.15-dev-safety3/SHA256SUMS-safety3.txt)

1. 설치 EXE는 실행한 뒤 **새 폴더 설치**나 **기존 버전 업데이트**를 고릅니다. ZIP은 새 폴더에 전체를 압축 해제합니다.
2. `ImperialWingsLauncher.exe`를 실행합니다. 같은 폴더의 `Windows`, `Guidance`, `Prerequisites`가 함께 있어야 합니다.
3. Visual C++ 구성 요소가 없다는 안내가 나오면 `Prerequisites/vc_redist.x64.exe`를 설치합니다.
4. 조종기 화면에서 **키보드 사용 → 닫기**를 누르고 **F1 첫 비행 안내**로 시작합니다.

Windows 10/11 x64와 DirectX 12(Shader Model 6)를 지원하는 그래픽카드가 필요합니다. 설치 EXE에는 .NET Framework 4.8도 필요합니다. 서명되지 않은 프로그램이라 Windows나 브라우저 경고가 나올 수 있습니다. GitHub의 `Source code` ZIP은 개발용이라 바로 실행할 수 없습니다.

설정과 기록은 `%LOCALAPPDATA%/ImperialWingsSimulator/Saved`에 저장되며, 설치 폴더가 달라도 같은 곳을 씁니다. 백업과 제거 방법은 [설치 안내](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/v0.7.15-dev-safety3/Packaging/Installer/INSTALLER.md)에 있습니다.

## 첫 비행

| 키 | 동작 |
|---|---|
| F1 | 첫 비행 안내 열기·닫기 |
| Space | 시동(ARM)·정지(DISARM). 스로틀이 최저일 때 켜짐 |
| ↑ / ↓ | 스로틀 올리기·내리기 |
| W / S, A / D | 앞·뒤, 좌·우 기울기 |
| Q / E | 기수 회전 |
| 1 ~ 5 | 조종자(LOS)·관찰·전체·관중·심판 시점 |
| C | 조종기 설정 |
| F5 / F6 | CSV 저장 / 비행 기록 시작·저장 |

↑/↓에서 손을 떼도 스로틀은 그대로 유지됩니다. ANGLE은 자세만 수평으로 되돌리므로 높이는 직접 맞춥니다. 착륙한 뒤 Space로 모터를 끕니다.

첫 비행 안내는 이륙, 제자리 비행, 이동, 착륙, 첫 골, 마지막 착륙 순서로 진행합니다. 모터를 대신 켜거나 조종하지 않으며, 단계를 마치면 **다음**을 직접 누릅니다. 착륙한 뒤 첫 골 단계로 넘어갈 때는 스로틀을 내리고 직접 다시 시동합니다.

<a id="first-controller-setup"></a>
## USB 조종기 설정

![USB 조종기 연결 안내 화면](https://raw.githubusercontent.com/sun475300-sudo/Drone-Soccer-Simulator/v0.7.13-rc1/docs/images/v0.7.13-usb-connection-ko-720.png)

1. 데이터 전송용 USB 케이블로 연결하고 조종기에서 Joystick 모드를 고릅니다.
2. 게임에서 실제 장치를 고르고 스틱 배치를 정합니다. **모드 1**은 오른쪽 위아래, **모드 2**는 왼쪽 위아래가 스로틀입니다.
3. **스틱 설정** 순서대로 전체 범위, 중립, 최저 스로틀을 보정합니다.
4. 결과를 확인하고 저장합니다. 스로틀을 최저로, 나머지 스틱을 중립에 두고 **조종기 사용**을 누릅니다. 시동은 따로 해야 합니다.
5. 다음부터는 **저장한 조종기 연결**이나 **F8**로 불러옵니다. 연결만으로 비행을 다시 시작하지 않습니다.

PC나 조종기가 바뀌면 다시 보정합니다. 모드별 그림은 [조종기 그림 안내](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/v0.7.13-rc1/docs/controller-visual-guide-2026-10-28.md)를 참고하세요.

## AI 연습과 기록

- **수비 연습:** 파란 공격수를 조종해 빨간 수비 3대 또는 4대를 상대합니다.
- **3분 대전:** 파란 공격수로 빨간 공격수 1대와 수비 2대 또는 3대를 상대합니다.
- 난이도는 초급, 중급, 고급입니다. **AI 종료**는 AI 기체만 착륙시키므로 내 기체는 직접 착륙합니다.
- 결과는 이 PC에만 저장됩니다. 저장에 실패하면 화면에 표시되고 다시 저장할 수 있습니다.

AI 설정의 **저장 기록 비교**에서 기록 두 개를 골라 비교할 수 있습니다. 조건이 다른 기록끼리는 비교하지 않습니다. 자세한 조건은 [비교 안내](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/v0.7.15-dev-safety3/docs/ai-result-comparison.md)에 있습니다. 공식 5대5 경기는 수동으로 조종합니다.

## SDACS 5대5 드론축구

`자율 훈련`(Enter)을 누르면 [SDACS](https://github.com/sun475300-sudo/swarm-drone-atc)가 10대를 드론축구 규칙대로 날립니다. 패드에서 10초 기다린 뒤 3분 동안 경기하고 스스로 착륙합니다. 연습 기능이며 정식 경기는 계속 사람이 조종합니다.

**사람도 한 대를 맡아 겨룰 수 있습니다.**

1. `자율 훈련`을 누르고 10초 안에 `Space`를 누릅니다. 선택한 기체만 수동으로 바뀝니다. 공중에서 누르면 떨어지므로 패드에서 바꾸세요.
2. 스로틀을 최저로 두고 `Space`를 한 번 더 눌러 시동을 겁니다.
3. 세트가 끝나면 `초기화`를 누르고 다시 `자율 훈련`을 누릅니다.

상대 팀은 자기들끼리 경기하며 배운 11단계 실력을 갖고 있습니다. 사람이 이기면 다음 세트에 한 단계 강해지고 지면 한 단계 약해집니다. 네 골 이상 차이 나면 두 단계씩 움직입니다. 이 기록은 게임을 껐다 켜도 남습니다.

공개판 v0.7.15-dev-safety3에는 이 기능이 들어 있지 않습니다. 게임 본체는 그대로 두고 안내 프로그램만 바꾸면 쓸 수 있습니다.

1. GitHub에 로그인하고 [시험 빌드](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/actions/runs/51546982163) 아래쪽 Artifacts에서 `Guidance-Windows`를 받습니다. 2027-01-23까지 받을 수 있습니다.
2. 게임을 끄고 게임 폴더의 `Guidance` 폴더 이름을 `Guidance_원래`로 바꾼 뒤, 받은 파일 안의 `Guidance` 폴더를 넣습니다.
3. 설치 EXE로 설치했다면 업데이트하거나 제거하기 전에 원래 폴더로 되돌립니다.

공개판 게임은 골대 테두리를 스치고 들어간 공을 골로 세지 않습니다. 골대 앞 30 cm부터 중심에서 10 cm 안쪽으로 곧게 통과해야 득점이 됩니다. `main` 소스에서는 고쳤고 다음 게임 빌드부터 적용됩니다.

학습 방법은 [SDACS 연동 문서](docs/sdacs-integration.md#drone-soccer)에 있습니다.

## 영상 복기 도구

경기 영상을 PC에서 열어 기체 위치와 이벤트를 기록하는 별도 프로그램의 0.1.0 시험판입니다. 시뮬레이터와 따로 실행하며, 추적 결과는 사람이 확인해야 합니다.

- [Drone Soccer Lab](Tools/drone-soccer-lab/README.md): 브라우저 화면 · [내려받기](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/tag/review-v0.1.0-preview-43725533808)
- [Drone Video Lab](Tools/DroneVideoLab/README.md): Windows 창 화면 · [내려받기](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/tag/video-lab-v0.1.0-preview-build-2)

## 확인 범위

공개 시험판 v0.7.15-dev-safety3 기준입니다.

**확인한 것**

- 배포 파일 해시와 소스 지문, 비행 물리, 자세, 충돌, 입력 안전, 조종기 설정, AI 연습·대전·착륙 복구, 비행 기록, 자율비행 10대 연동. 2026-12-24에 Linux(Wine)에서 화면 없이 다시 검사했습니다.
- 피드백 양식은 Chrome에서 작성부터 TXT·JSON 저장까지 확인했습니다.

**아직 확인하지 못한 것**

- 실물 조종기의 보정, 비행, 분리와 재연결
- 다른 PC, 고 DPI 화면, 장시간 성능, 설치 프로그램의 전체 화면 흐름
- 추력, 항력, 배터리, 센서의 실측값 반영

자동 검사는 합성 입력을 쓰므로 실물 조종을 확인한 것이 아닙니다. 항목별 결과는 [검증 기록](docs/verification.md#safety3-recheck-20261224)에 있습니다.

## 앞으로의 계획

1. 개발본 0.7.22를 `main`에 합치고 남은 검증을 마친 뒤 다음 시험판 준비
2. 실물 조종기, 다른 PC, 고 DPI 화면 확인
3. 원거리에서 보이는 철망과 기체 식별 개선
4. 실측값으로 추력, 항력, 배터리, 센서 계수 보정
5. 심판 기능, 혼합 5대5, LAN·온라인 대전, 국가·세계 순위, 추가 언어

[전체 개발 계획](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/v0.7.14-rc1/docs/master-development-plan.md) · [상세 기능 명세](docs/simulator-feature-plan.md) · [작업 체크리스트](IMPERIAL_WINGS_CODEX_TASKS.md)

## 폴더 안내

게임만 하려면 이 폴더들을 볼 필요가 없습니다. 개발할 때 참고하세요.

| 위치 | 내용 |
|---|---|
| `Source/`, `Content/`, `Config/`, `ArtSource/` | Unreal 게임 코드, 화면 자산, 설정, 원본 텍스처 |
| `Bridge/` | 자율 훈련 프로그램(SDACS 연동) |
| `Tools/` | 영상 복기 도구와 학습 도구 |
| `Scripts/`, `Packaging/`, `Tests/` | 빌드, 배포, 시험 |
| `docs/` | 설명서, 규정, 검증 기록 |

<a id="feedback-form"></a>
## 의견 보내기

오류나 개선 의견은 [GitHub Issues](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/issues)에 남겨 주세요. 버전, 재현 순서, 기대한 동작과 실제 동작을 적어 주시면 됩니다. ZIP에 들어 있는 `feedback-form.html`로 보고서를 만들어 첨부해도 됩니다. 양식은 파일로 저장만 하며 자동으로 보내지 않습니다. 개인정보나 조종기 보정 파일은 첨부하지 마세요.

## 라이선스

저작권자가 모든 권리를 보유합니다. 코드와 자료는 열람용으로 공개하며, 허용 범위는 [LICENSE](LICENSE)에 있습니다. 제3자 구성 요소는 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)를 따릅니다.
