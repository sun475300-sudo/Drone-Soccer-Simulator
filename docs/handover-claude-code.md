# Claude Code 인수인계 — 2026-12-24

클라우드 작업 공간에서 하던 일을 개발 PC의 Claude Code가 이어받기 위한 문서다. 저장소 규칙은 [AGENTS.md](../AGENTS.md), 오늘 시험한 내용은 [검증 기록](verification.md)에 있다. 끝낸 일은 "이어서 할 일"에서 지운다.

## 현재 상태

- `main`에 모든 브랜치를 합쳤다. PR 1~4, 6, 7은 병합 완료, 5는 내용이 없어 닫혔다.
- `자율 훈련`(Enter)은 이제 SDACS 드론축구 세트를 시작한다. 예전 순찰은 `--play patrol`로 남아 있다.
- 공개판 v0.7.15-dev-safety3에는 드론축구가 없다. 게임의 `Guidance` 폴더를 커밋 `8a10432`에서 만든 [`Guidance-Windows`](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/actions/runs/51546982163)로 바꾸면 쓸 수 있다. 받으려면 GitHub 로그인이 필요하고 2027-01-23에 지워진다.
- 개발 PC에만 있는 0.7.22(`02037bf`)와 그 위의 0.7.23(`bbce7dd`)은 `main`에 없다. 2026-12-25에 PC의 로컬 브랜치 `codex/korean-radio-12150ce-20261028`에 모두 커밋했고 GitHub에는 올리지 않았다.
- PC의 다른 작업 폴더 6곳에도 커밋하지 않은 변경이 있다. 그중 80여 개 파일은 같은 내용이 GitHub에 없다. 특히 R7 폴더의 네트워크 연습(`ImperialNetworkPractice`), 조종사 설정(`ImperialPilotPreferences`), 사진 기반 기체 모델(`AirframePhotoReference`)은 커밋된 적이 없으므로 폴더를 지우기 전에 보존한다.
- `main`에 여러 Claude 세션이 올리고 있다. 작업 전에 `git fetch`로 새 커밋을 확인하고, 한 번에 한 세션만 올린다.
- 오늘 고친 C++는 **Unreal로 빌드한 적이 없다**. 아래 커밋을 실제 빌드로 확인해야 한다.

| 커밋 | 바뀐 내용 | 빌드 뒤 볼 것 |
|---|---|---|
| `0dcf55d` | 역할 표식 S/G를 스트라이커·가이드에만 표시 | 초기화, 자율 훈련, AI 연습 뒤 리베로·스위퍼·키퍼에 표식이 없는지 |
| `617788a` | 자율 훈련·위치 유지·귀환 알림 한국어 번역 | 알림이 한국어로 나오는지 |
| `c8f7e6b` | 충돌 알림에서 빨강 팀 이름을 `WG-01`처럼 표시 | 보호구 충돌 알림 |
| `705cea2` | 키를 길게 누르면 C, F9 화면이 저절로 닫히던 문제 | C와 F9를 2초쯤 눌러도 화면이 유지되는지 |
| `6151795` | 조종기 화면의 겹친 축 이름 | 조종기 설정, 고급 반응 화면 |
| `a5f86bb` | 안내 요청에 `autonomous`를 보내고 `notice`를 화면에 표시 | 세트 시작·종료 알림에 상대 실력이 나오는지, 사람이 맡은 기체를 바로 알아보는지 |
| `2d25b52` | 골대 테두리를 스치고 들어간 공도 완전히 통과하면 득점([근거](verification.md#goal-judgement)) | 스치며 통과한 공이 득점이 되는지 |
| `4fb309f` | 안내 요청에 양 팀 점수를 함께 보냄 | 세트 종료 알림의 점수가 그 세트의 점수판과 같은지 |

## 이어서 할 일

위에서부터 중요한 순서다.

1. **드론축구 추가 파일을 릴리스에 붙이기.** 사용자가 공개를 요청했고 [화면으로 한 세트를 확인했다](verification.md#sdacs-soccer-20261224). 클라우드 세션은 GitHub로 압축 파일을 보낼 수 없어 PC나 브라우저의 [릴리스 편집 화면](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/edit/v0.7.15-dev-safety3)에서 붙인다. 개발 PC에는 `gh`가 없으므로 브라우저를 쓰거나 `gh`를 먼저 설치한다. ZIP과 `릴리스_설명.md`(기존 설명 뒤에 안내를 붙인 완성본)는 사용자에게 전달한 인수인계 폴더에 있다. SHA-256이 `a84ff727310588538ca5b980b54b171f8f7c2f8249c78af55f0a68f9bb4a03bf`인지 먼저 확인한다. PC에 있는 ZIP은 2026-12-25에 확인했다.

   ```powershell
   Get-FileHash ImperialWings-0.7.15-dev-safety3-DroneSoccer-AddOn.zip
   gh release upload v0.7.15-dev-safety3 ImperialWings-0.7.15-dev-safety3-DroneSoccer-AddOn.zip
   gh release edit v0.7.15-dev-safety3 --notes-file 릴리스_설명.md
   ```

   그 사이 릴리스 설명이 바뀌었으면 완성본에 먼저 반영한다. 끝나면 README 두 개의 `Guidance-Windows` 주소를 릴리스 주소로 바꾼다.
2. **PC의 0.7.22를 `main`에 합치기(사용자 확인 필요).** PC의 커밋 기록에 게임 코드 공개를 보류한다고 적혀 있으므로 먼저 확인받는다. 검증 기록이 있는 0.7.22(`02037bf`)만 합치고, 첫 실행에 실패한 뒤 다시 시험하지 않은 0.7.23은 PC 브랜치에 둔다. `main`의 `0dc30c3`과는 29개 파일이 충돌한다. 첫 비행 안내, 탑건, 중력, LOS 화면, 경기 연출을 양쪽에서 따로 만들었으므로 기능마다 어느 쪽을 남길지 정한 뒤 합친다. [AGENTS.md](../AGENTS.md)가 제외하라고 한 파일(실행 파일, 보고서, 보정 기록, 비밀번호)은 넣지 않는다. 위 표의 수정이 빠지지 않았는지 확인하고 버전 번호와 소스 지문을 새로 기록한다.
3. **Unreal 빌드와 확인.** `Scripts\Build.ps1 -Package` 뒤 위 표의 항목을 화면에서 본다.
4. **사람과 붙어 보기.** 키보드로 넘겨받아 62초로 줄인 세트를 마치고 상대 단계가 바뀌는 것까지 [확인했다](verification.md#sdacs-soccer-20261224). 실제 조종기로 3분 세트를 여러 번 하면서 본다.
   - 상대 단계가 실력에 맞게 오르내리는지. 기록은 `%LOCALAPPDATA%\ImperialWingsSimulator\Saved\soccer-rival.json`에 있다.
   - 단계는 새 빌드부터 게임 점수판으로 정한다(`4fb309f`). 공개판은 점수를 보내지 않아 추가 파일에서는 브리지가 센 점수를 쓴다. 판정에 3 cm 여유가 있어 한 골쯤 다를 수 있다(시험에서 점수판 0 : 3, 브리지 0 : 4).
   - 가장 높은 단계(10)도 계속 지는지. 그렇다면 [학습을 더 하거나](#학습-이어서-하기) 자율 기체의 최고 속도 2.2 m/s를 게임과 `practice.py`에서 함께 올린다.
5. **새 미리보기 배포.** 새 패키지에는 드론축구가 기본으로 들어간다. 배포하면 README의 추가 파일 안내를 지운다. 배포는 사용자 확인을 받은 뒤 한다.
6. **브랜치 정리.** `main`만 남기기로 했고 사용자가 2026-12-24에 삭제를 승인했다. 클라우드에서는 삭제와 태그 만들기가 막혀 있어 PC에서 실행한다. 개발 PC의 Git에는 GitHub 로그인이 없으므로 먼저 로그인해야 한다. 여섯 저장소를 한 번에 정리하려면 사용자의 인수인계 폴더에 있는 `cleanup-branches-20261225.ps1`을 쓴다. 입력을 받지 못하면 지우지 않으므로, 사용자가 목록을 확인한 뒤에만 `-Yes`를 붙인다. 20261224 버전은 이때 확인 없이 지우므로 쓰지 않는다.

   ```powershell
   git fetch --prune
   git push origin 92a233da8a133174ddcdd839f28477db23b61696:refs/tags/archive/topgun-training-0.7.11
   git push origin --delete codex/ai-difficulty-20261028 codex/ai-training codex/korean-radio-12150ce-20261028 codex/pilot-feedback codex/product-ui-20261028 codex/r9-solver-probe codex/topgun-training docs/readme-refresh-20261224 feature/drone-video-lab plan/complete-2026-10-31 release/v0.7.15-dev-safety3 video-review/2026-11-15 merge/latest-20261224 dependabot/pip/Tools/DroneVideoLab/pip-bbf36862e1 ci/windows-oneoff
   ```

   `codex/topgun-training`의 커밋 `92a233d`만 `main`에 없다. [패치](history/topgun-training-0.7.11.patch)로 보관했고(화면 사진 1장 제외), 위 첫 `push`가 지우기 전에 태그로도 남긴다. `ci/windows-oneoff`는 끝난 임시 Windows 시험이다. 릴리스 태그 `v0.7.15-dev-safety3`는 지우지 않는다.
7. **실물 조종기, 다른 PC, DPI, 설치 화면** 시험과 [미구현 목록](master-development-plan.md#remaining-priorities).

## SDACS 드론축구와 학습하는 상대

동작과 규칙은 [SDACS 연동 문서](sdacs-integration.md#drone-soccer)에 있다.

| 파일 | 역할 |
|---|---|
| `Bridge/drone_soccer.py` | 심판, 포지션별 전술 `decide()`, 세트 진행, 상대 실력 기억 `Rival` |
| `Bridge/drone_soccer_levels.py` | 학습으로 만든 상대 11단계. 손으로 고치지 않는다 |
| `Bridge/sdacs_bridge.py` | SDACS APF로 같은 팀 간격 유지, 게임과 통신 |
| `Tools/drone-soccer-training/practice.py` | 그래픽 없는 고속 연습장 |
| `Tools/drone-soccer-training/train.py` | 자가 대결 학습과 단계 만들기 |
| `Tools/drone-soccer-training/champions.json` | 지금까지의 챔피언 25개. 여기서 이어서 학습한다 |

### 학습 이어서 하기

```powershell
pip install -r Tools\drone-soccer-training\requirements.txt
python Tools\drone-soccer-training\train.py learn  Tools\drone-soccer-training\champions.json --minutes 60
python Tools\drone-soccer-training\train.py levels Tools\drone-soccer-training\champions.json
python Tools\drone-soccer-training\test_practice.py
```

- 클라우드(CPU 2코어)에서 약 16분 학습했다. 코어가 많은 PC에서 오래 돌리면 더 강해질 여지가 있다.
- 새 챔피언은 최근 네 명을 평균적으로 이겨야 인정한다. 그래도 가위바위보 관계가 남아 있다. 예를 들어 22번은 5번에게 조금 진다.
- `decide()`를 바꾸면 이전 챔피언의 성적도 달라진다. 다시 학습하고 단계를 새로 만든다.
- 연습장은 공개판의 옛 골 판정으로 점수를 센다. 새 판정으로 더 학습한 10명은 골대 테두리를 타고 들어가, 공개판 판정으로 시험하면 한 골도 넣지 못해 쓰지 않았다(`8a10432`).
- 새 빌드를 배포하면 `practice.py`의 `soccer.referee(...)`를 새 판정으로 바꾸고 다시 학습해 단계를 만든다. 지금 단계를 새 판정으로 세면 낮은 단계의 득점이 크게 는다([수치](verification.md#goal-judgement)).
- 사람 역할의 스트라이커는 속도와 습관을 무작위로 만든 것이다. 실제 비행 기록(F6)으로 바꾸면 사용자에게 더 맞는 상대가 된다. 다음 단계로 권한다.

## 주의할 점

- 공개판은 어느 기체를 사람이 조종하는지 알려 주지 않는다. 그래서 이륙 때 정해진 자리로 올라오지 않은 기체를 사람으로 본다. `autonomous`를 보내는 새 빌드에서는 추측하지 않는다. 브리지는 이 값이 없으면 골도 공개판의 옛 규칙으로 판정한다.
- 사람은 10초 대기 중에도 먼저 출발할 수 있다. 이때 넣은 골을 게임은 세고 브리지는 세지 않는다.
- 공중에서 Space를 누르면 모터가 꺼져 떨어진다. 넘겨받기는 패드에서 한다.
- 정식 경기는 사람만 조종한다. SDACS 드론축구는 연습 기능이다.
- 대소문자만 다른 문자열은 번역표에서 같은 칸을 쓴다(Unreal `FString` 키). `Scripts/check-localization.py`가 찾아 준다.
- 연습장 결과를 실제 기체 성능이라고 적지 않는다.

## 시험

```powershell
$env:SDACS_REPO = 'C:\경로\swarm-drone-atc'
python Bridge\test_drone_soccer.py
python Bridge\test_sdacs_bridge.py
python Tools\drone-soccer-training\test_practice.py
python Tests\test-check-localization.py
```

C++ 단위 시험은 `Tests\run-*-tests.ps1`이다. `main`에 올리면 GitHub Actions가 같은 검사를 Linux와 Windows에서 실행한다.
