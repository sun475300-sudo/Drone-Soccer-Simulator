# Imperial Wings · Drone Soccer Simulator

[한국어](README.md)

Imperial Wings is a Windows drone soccer simulator for practice with a keyboard or a USB controller. You fly from the pilot's line of sight (LOS) outside the court, and the default ANGLE mode returns the aircraft to level. Flight uses motor forces and rigid-body physics, but it is not a measured model of a real aircraft.

![First-flight guide](https://raw.githubusercontent.com/sun475300-sudo/Drone-Soccer-Simulator/v0.7.13-rc1/docs/images/v0.7.13-first-flight-en-720.png)

Screenshot from v0.7.13-rc1.

## What is drone soccer?

It is a five-a-side match in which a drone inside a round cage is the ball. You score by flying the 40 cm drone through the other team's ring-shaped goal, which has a 60 cm opening. Only one aircraft per team, the **striker**, can score. The others clear the way or guard the goal. A set lasts three minutes. The [rules summary](docs/rules-sources-2026.md) (Korean) lists the sources for these numbers.

This program lets you practise on a computer without a real drone.

![How to get started](docs/images/how-it-works-en.svg)

Start with [Download and run](#download-and-run) below and work down the page.

## Versions

| | Version | Status |
|---|---|---|
| Public preview | [v0.7.15-dev-safety3](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/tag/v0.7.15-dev-safety3) | Published 29 October 2026, not a finished release |
| Source on `main` | v0.7.15-dev-safety3 plus later fixes | Merged on 24 December 2026. The later fixes are not in a published build yet |
| Development build | 0.7.22 | As of 2 November 2026, on the development PC only and not yet on `main` |

Notes on earlier versions are in the [previous README](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/7b71d578902fb628a44e68be147bbead1fd7404f/README.md) and the [verification log](docs/verification.md), both in Korean.

## Download and run

[Installer EXE](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/download/v0.7.15-dev-safety3/ImperialWings-Setup-0.7.15-dev-safety3.exe) · [Windows ZIP](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/download/v0.7.15-dev-safety3/ImperialWings-0.7.15-dev-safety3.zip) · [SHA-256 list](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/download/v0.7.15-dev-safety3/SHA256SUMS-safety3.txt)

1. The installer asks whether to install into a new folder or update an existing installation. For the ZIP, extract everything into a new folder.
2. Run `ImperialWingsLauncher.exe`. Keep the `Windows`, `Guidance` and `Prerequisites` folders next to it.
3. If a Visual C++ component is missing, install `Prerequisites/vc_redist.x64.exe`.
4. On the controller screen choose the keyboard and close it, then press **F1** for the first-flight guide.

You need Windows 10 or 11 x64 and a graphics card that supports DirectX 12 with Shader Model 6. The installer also needs .NET Framework 4.8. The program is not signed, so Windows or your browser may show a warning. GitHub's `Source code` ZIP is for development and does not run as a game.

Settings and records are stored in `%LOCALAPPDATA%/ImperialWingsSimulator/Saved` and shared by every installation folder. Backup and removal are described in the [installer guide](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/v0.7.15-dev-safety3/Packaging/Installer/INSTALLER.md).

## First flight

| Key | Action |
|---|---|
| F1 | Open or close the first-flight guide |
| Space | Arm or disarm. Arming needs minimum throttle |
| ↑ / ↓ | Throttle up or down |
| W / S, A / D | Tilt forward or back, left or right |
| Q / E | Turn left or right |
| 1 to 5 | Pilot (LOS), observer, overview, audience and referee views |
| C | Controller setup |
| F5 / F6 | Save CSV / start and stop a flight recording |

Throttle stays where it is when you release ↑ or ↓. ANGLE levels the aircraft but does not hold height. Press Space after landing to stop the motors.

The guide goes through takeoff, hover, movement, landing, first goal and final landing. It never arms or flies for you; press **Next** yourself after each step. Before the first-goal step, lower the throttle and arm again.

## USB controller

1. Connect with a data USB cable and select Joystick mode on the controller.
2. In the game, choose the actual device and the stick layout. In **Mode 1** the right vertical stick is throttle; in **Mode 2** it is the left one.
3. Follow the stick setup to calibrate full range, neutral and minimum throttle.
4. Check and save the result. Set throttle to minimum and the other sticks to neutral, then enable the controller. Arming is a separate step.
5. Next time, use the saved controller or press **F8**. Connecting does not resume flight.

Calibrate again when the PC or controller changes. The [illustrated guide](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/v0.7.13-rc1/docs/controller-visual-guide-2026-10-28.md) (Korean) shows both modes.

## AI practice and records

- **Defence practice:** fly the blue striker against three or four red defenders.
- **Three-minute duel:** fly the blue striker against a red striker and two or three defenders.
- Difficulty is beginner, intermediate or advanced. Stopping the AI lands only the AI aircraft; land your own.
- Results are saved only on this PC. A failed save is shown on screen and can be retried.

You can compare two saved results from the AI settings. Results with different conditions are not compared; see the [comparison guide](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/blob/v0.7.15-dev-safety3/docs/ai-result-comparison.md) (Korean). Official 5v5 matches are flown manually.

## SDACS 5v5 drone soccer

`AUTO` (Enter) lets [SDACS](https://github.com/sun475300-sudo/swarm-drone-atc) fly all ten aircraft by drone soccer rules: ten seconds on the pads, three minutes of play, then a landing. It is a practice feature; official matches stay manual.

**You can fly one of them.**

1. Press `AUTO`, then `Space` within ten seconds. Only the selected aircraft becomes manual. Do this on the pad, because in the air it stops the motors.
2. Keep the throttle at its lowest point and press `Space` again to arm.
3. After the set press `RESET` and `AUTO` for the next one.

The opponents taught themselves by playing each other and have eleven levels. After a set you win they come back one level stronger, after a loss one weaker, and two levels when the margin is above three goals. The level is remembered between sessions.

The public v0.7.15-dev-safety3 does not include this. To add it, sign in to GitHub, download `Guidance-Windows` from the [test build](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/actions/runs/51546982163) (until 2027-01-23), rename the game's `Guidance` folder and put the downloaded one in its place. Put the original back before you update or uninstall.

The public game does not count a ball that touches the rim on its way in. Fly straight through, within 10 cm of the middle from 30 cm before the goal. This is fixed in `main` and takes effect with the next game build. See [the SDACS document](docs/sdacs-integration.md#drone-soccer) for how the opponents learn.

## Video review tools

Two separate 0.1.0 previews open match videos on your PC and record aircraft positions and events. They run apart from the simulator, and a person has to check the tracking.

- [Drone Soccer Lab](Tools/drone-soccer-lab/README.md): browser interface · [download](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/tag/review-v0.1.0-preview-43725533808)
- [Drone Video Lab](Tools/DroneVideoLab/README.md): Windows interface · [download](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/releases/tag/video-lab-v0.1.0-preview-build-2)

## What has been checked

For the public preview, v0.7.15-dev-safety3:

- Package hashes and source fingerprint, flight physics, attitude, collisions, input safety, controller setup, AI practice, duels and landing recovery, flight recording and a ten-aircraft autonomy run. Rerun on 24 December 2026 on Linux under Wine, without rendering.
- The feedback form was filled in and saved as TXT and JSON in Chrome.

Not yet checked:

- Calibration, flight, disconnection and reconnection with a physical controller
- Another PC, high-DPI screens, long sessions and the complete installer screens
- Measured thrust, drag, battery and sensor values

Automated checks use synthetic input and do not stand in for flying with a real controller. Details are in the [verification log](docs/verification.md#safety3-recheck-20261224) (Korean).

## Plans

1. Merge development build 0.7.22 into `main`, finish checking it and prepare the next preview
2. Test a physical controller, another PC and high-DPI screens
3. Improve net visibility and aircraft identification at a distance
4. Calibrate thrust, drag, battery and sensor values from measurements
5. Referee tools, mixed 5v5, LAN and online play, country and world rankings, more languages

## Folders

You do not need these to play. They are for development.

| Location | Contents |
|---|---|
| `Source/`, `Content/`, `Config/`, `ArtSource/` | Unreal game code, assets, settings and original textures |
| `Bridge/` | Autonomous practice program (SDACS link) |
| `Tools/` | Video review and training tools |
| `Scripts/`, `Packaging/`, `Tests/` | Building, packaging and testing |
| `docs/` | Guides, rules and verification records |

## Feedback

Report problems and ideas in [GitHub Issues](https://github.com/sun475300-sudo/Drone-Soccer-Simulator/issues). Include your version, steps, and what you expected and saw. You can also attach a report made with the `feedback-form.html` in the ZIP. The form only saves a file; it never sends anything. Do not attach personal data or controller calibration files.

## License

All rights reserved. The code and materials are published for viewing; [LICENSE](LICENSE) states what is allowed. Third-party components follow [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
