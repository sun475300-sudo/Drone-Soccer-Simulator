# Claude Code 인수인계 — 2026-12-24

클라우드 작업 공간에서 하던 일을 개발 PC의 Claude Code가 이어받기 위한 문서다. 저장소 규칙은 [AGENTS.md](../AGENTS.md), 오늘 시험한 내용은 [검증 기록](verification.md)에 있다. 끝낸 일은 "이어서 할 일"에서 지운다.

## 현재 상태

- `main`에 모든 브랜치를 합쳤다. PR 1~4, 6은 병합 완료, 5는 내용이 없어 닫혔다.
- `자율 훈련`(Enter)은 이제 SDACS 드론축구 세트를 시작한다. 예전 순찰은 `--play patrol`로 남아 있다.
- 개발 PC에만 있는 0.7.22는 `main`에 없다.
- 오늘 고친 C++는 **Unreal로 빌드한 적이 없다**. 아래 커밋을 실제 빌드로 확인해야 한다.

| 커밋 | 바뀐 내용 | 빌드 뒤 볼 것 |
|---|---|---|
| `0dcf55d` | 역할 표식 S/G를 스트라이커·가이드에만 표시 | 초기화, 자율 훈련, AI 연습 뒤 리베로·스위퍼·키퍼에 표식이 없는지 |
| `617788a` | 자율 훈련·위치 유지·귀환 알림 한국어 번역 | 알림이 한국어로 나오는지 |
| `c8f7e6b` | 충돌 알림에서 빨강 팀 이름을 `WG-01`처럼 표시 | 보호구 충돌 알림 |
| `705cea2` | 키를 길게 누르면 C, F9 화면이 저절로 닫히던 문제 | C와 F9를 2초쯤 눌러도 화면이 유지되는지 |
| `6151795` | 조종기 화면의 겹친 축 이름 | 조종기 설정, 고급 반응 화면 |
| `a5f86bb` | 안내 요청에 `autonomous`를 보내고 `notice`를 화면에 표시 | 세트 시작·종료 알림에 상대 실력이 나오는지, 사람이 맡은 기체를 바로 알아보는지 |

## 이어서 할 일

위에서부터 중요한 순서다.

1. <a id="goal-judgement"></a>**골 판정 고치기(사용자 확인 필요).** 골대를 완전히 통과한 공의 절반이 골로 세어지지 않는다. 실제 게임에서 날린 기록 세 개를 보면 통과 49번 중 25번만 득점으로 판정됐다([근거](verification.md#sdacs-soccer-20261224)). 원인은 `DroneSoccerRules.cpp`의 `ProcessMotion`이 골대 앞뒤 0.28 m 구간 전체에서 중심 0.10 m 안쪽을 요구하는 것이다.
   - 제안: `ClearSegment` 검사를 골대 두께 구간(±`GoalThickness/2`)에만 하고 여유를 0.11 m로 둔다. 같은 기록에서 49번이 모두 득점이 된다. 통과 완료 조건(공 전체가 뒤로 빠져나감)과 자기 골대 역진입 반칙은 그대로 둔다.
   - 함께 바꿀 곳: `Tests/soccer_rules_tests.cpp`의 `TestRolesAndEdges`, `Bridge/drone_soccer.py`의 `referee()`(심판 비교 시험이 차이를 잡는다), `docs/rules-sources-2026.md`의 "보수적으로 무효 처리" 문장.
   - 판정이 바뀌면 학습 결과도 달라지므로 [학습](#학습-이어서-하기)을 이어서 하고 단계를 새로 만든다.
2. **PC의 0.7.22를 `main`에 합치기.** 위 표의 수정이 빠지지 않게 병합하고 버전 번호와 소스 지문을 새로 기록한다. 합치기 전에 PC 작업본을 커밋해 둔다.
3. **Unreal 빌드와 확인.** `Scripts\Build.ps1 -Package` 뒤 위 표의 항목을 화면에서 본다.
4. **사람과 붙어 보기.** 키보드로 약 40초 겨룬 것까지만 확인했다. 실제 조종기로 3분 세트를 여러 번 하면서 본다.
   - 상대 단계가 실력에 맞게 오르내리는지. 기록은 `%LOCALAPPDATA%\ImperialWingsSimulator\Saved\soccer-rival.json`에 있다.
   - 가장 높은 단계(10)도 계속 지는지. 그렇다면 [학습을 더 하거나](#학습-이어서-하기) 자율 기체의 최고 속도 2.2 m/s를 게임과 `practice.py`에서 함께 올린다.
5. **새 미리보기 배포.** 공개 ZIP의 `ImperialGuidance.exe`는 옛 순찰만 한다. GitHub Actions `Tests`의 `guidance` 작업이 새 프로그램을 만들어 `Guidance-Windows`로 올려 두므로, 급하면 공개판의 `Guidance` 폴더만 그것으로 바꿔도 된다.
6. **브랜치 정리.** `main`만 남기기로 했다. 클라우드에서는 삭제가 막혀 있어 남아 있다. 사용자 확인을 받은 뒤 실행한다.

   ```powershell
   git fetch --prune
   git push origin --delete codex/ai-difficulty-20261028 codex/ai-training codex/korean-radio-12150ce-20261028 codex/pilot-feedback codex/product-ui-20261028 codex/r9-solver-probe codex/topgun-training docs/readme-refresh-20261224 feature/drone-video-lab plan/complete-2026-10-31 release/v0.7.15-dev-safety3 video-review/2026-11-15
   ```

   `codex/topgun-training`의 커밋 `92a233d`만 `main`에 없고 [패치](history/topgun-training-0.7.11.patch)로 보관했다. 릴리스 태그 `v0.7.15-dev-safety3`는 지우지 않는다.
7. **PR 7(Pillow 11.3.0 → 13.0.0).** GitHub가 알려 준 보안 경고 대부분이 영상 도구의 Pillow 11.3.0 때문으로 보인다(경고 목록은 권한이 없어 직접 보지 못함). `Tools/DroneVideoLab` 시험을 새 버전으로 돌린 뒤 병합한다.
8. **정식 경기에서 세트 시작 뒤 시동.** 준비 10초 동안 시동이 막히는 것까지만 직접 확인했다.
9. **실물 조종기, 다른 PC, DPI, 설치 화면** 시험과 [미구현 목록](master-development-plan.md#remaining-priorities).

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
- 사람 역할의 스트라이커는 속도와 습관을 무작위로 만든 것이다. 실제 비행 기록(F6)으로 바꾸면 사용자에게 더 맞는 상대가 된다. 다음 단계로 권한다.

## 주의할 점

- 공개판은 어느 기체를 사람이 조종하는지 알려 주지 않는다. 그래서 이륙 때 정해진 자리로 올라오지 않은 기체를 사람으로 본다. `autonomous`를 보내는 새 빌드에서는 추측하지 않는다.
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
