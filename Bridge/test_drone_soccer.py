"""Drone soccer over SDACS: rules, roles, team spacing, a person joining in and the adapting opponent."""
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"Bridge")]
import drone_soccer as soccer
from drone_soccer_levels import LEVELS
from sdacs_bridge import GuidanceBridge

REPO = Path(os.environ.get("SDACS_REPO", str(ROOT.parent/"swarm-drone-atc")))
PADS = np.array([[-6.5, y, 0.2] for y in (0, -1.25, -2.5, 1.25, 2.5)]
                + [[6.5, y, 0.2] for y in (0, 1.25, 2.5, -1.25, -2.5)])


class Court:
    """The game's side of the link: a plain autopilot, no contacts, and one aircraft flown by hand."""

    def __init__(self, bridge, person=None, newer=False):
        self.bridge, self.person = bridge, person
        self.more = [{"autonomous": not person or i != person[0]} if newer else {}  # the released game does not send this
                     for i in range(10)]
        self.p, self.v = PADS.copy(), np.zeros((10, 3))
        self.time, self.command, self.request, self.last = 0.0, 1, 0, None
        self.scoreboard = {}  # nor this

    def press(self, mode):
        self.command += 1
        self.mode = mode

    def ask(self, dt=0.1, **more):
        self.request += 1
        self.last = self.bridge.step({
            "protocol_version": 2, "session_id": "12345678-1234-4234-8234-123456789abc",
            "command_id": self.command, "request_id": self.request, "mode": self.mode, "dt": dt,
            "drones": [dict(id=i, position_m=self.p[i].tolist(), velocity_mps=self.v[i].tolist(),
                            home_m=(PADS[i]+[0, 0, .05]).tolist(), **{**self.more[i], **more.get(str(i), {})})
                       for i in range(10)], **self.scoreboard})
        return self.last

    def run(self, seconds, each=None):
        for _ in range(round(seconds*10)):
            answer = self.ask()
            targets = np.array([t["target_m"] for t in answer["targets"]])
            if self.person is not None:
                targets[self.person[0]] = self.person[1](self.time)
            for _ in range(4):
                wanted = np.clip(0.8*(targets-self.p), [-2.2, -2.2, -1.2], [2.2, 2.2, 1.5])
                self.v += np.clip(1.6*(wanted-self.v), -3.2, 3.2)*0.025
                self.p += self.v*0.025
                self.p[:, 2] = np.maximum(self.p[:, 2], 0.2)
            self.time += 0.1
            if each:
                each(answer)
        return self.last


class RefereeTests(unittest.TestCase):
    def judge(self, steps, released=False):
        transit, offside, score, penalties = np.zeros((10, 2, 2), int), *(np.zeros(2, int) for _ in range(3))
        for before, after in zip(steps, steps[1:]):
            soccer.referee(before, after, transit, offside, score, penalties, released=released)
        return score.tolist(), offside.tolist(), penalties.tolist()

    def path(self, drone, xs, y=0.0, z=3.0):
        steps = []
        for x in xs:
            p = PADS.copy()
            p[:, 0] *= 0.8  # everybody waits in the own half
            p[drone] = [x, y, z]
            steps.append(p)
        return steps

    def test_only_the_striker_scores_and_the_whole_ball_must_pass(self):
        self.assertEqual(self.judge(self.path(0, [6.0, 6.5, 7.0])), ([1, 0], [1, 0], [0, 0]))
        self.assertEqual(self.judge(self.path(1, [6.0, 6.5, 7.0])), ([0, 0], [0, 0], [0, 0]))
        self.assertEqual(self.judge(self.path(0, [6.0, 6.7])), ([0, 0], [0, 0], [0, 0]))
        self.assertEqual(self.judge(self.path(0, [6.0, 6.5, 7.0], y=0.12)), ([0, 0], [0, 0], [0, 0]))

    def test_a_ball_that_slides_over_the_rim_counts_except_in_the_released_game(self):
        steps = []
        for x, y in ((6.1, .4), (6.23, .27), (6.38, .12), (6.43, .09), (6.5, .05), (6.7, .03), (6.9, .2)):
            steps += self.path(0, [x], y=y)
        self.assertEqual(self.judge(steps), ([1, 0], [1, 0], [0, 0]))
        self.assertEqual(self.judge(steps, released=True), ([0, 0], [0, 0], [0, 0]))
        self.assertEqual(self.judge(self.path(0, [6.1, 6.9], y=0.8))[0], [0, 0])

    def test_the_team_stays_offside_until_everyone_is_home(self):
        there, back = self.path(0, [6.0, 7.0]), self.path(0, [7.0, 3.0, 0.1, -0.1, -0.3], y=2.0)
        self.assertEqual(self.judge(there+back[:4])[1], [1, 0])
        self.assertEqual(self.judge(there+back)[1], [0, 0])

    def test_scoring_again_while_offside_and_backing_into_the_own_ring_are_penalties(self):
        again = self.path(0, [6.0, 7.0])+self.path(0, [7.0, 6.0], y=2.0)+self.path(0, [6.0, 7.0])
        self.assertEqual(self.judge(again), ([1, 0], [1, 0], [1, 0]))
        self.assertEqual(self.judge(self.path(4, [-7.0, -6.5]))[2], [1, 0])

    @unittest.skipUnless(shutil.which("g++"), "needs a C++ compiler")
    def test_agrees_with_the_game_referee(self):
        """Both referees watch the same random flights through and around the rings."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)/"judge.cpp"
            source.write_text(r'''
#include "DroneSoccerRules.h"
#include <cstdio>
int main(){using namespace drone_soccer;MatchRules R;std::array<Vec3,10> P;int k=0;double x,y,z;
while(std::scanf("%lf %lf %lf",&x,&y,&z)==3){P[k++]={x,y,z};if(k==10){k=0;R.Update(P,.1);
std::printf("%d %d %d %d %d %d\n",R.Score(0),R.Score(1),int(R.IsOffside(0)),int(R.IsOffside(1)),R.Penalties(0),R.Penalties(1));}}}''')
            game = ROOT/"Source/ImperialWingsSimulator"
            subprocess.run(["g++", "-std=c++17", "-I", str(game), str(source), str(game/"DroneSoccerRules.cpp"),
                            "-o", folder+"/judge"], check=True)
            rng, p = np.random.default_rng(5), PADS.copy()
            p[:, 2] = 3.0
            flights, aim = [], p.copy()
            for _ in range(12000):
                for i in range(10):
                    if np.linalg.norm(aim[i]-p[i]) < 0.1:
                        side = rng.choice([-1, 1])
                        x = rng.choice([5.8, 6.5, 7.2])  # in the ring, or beside it so that some brush the rim
                        aim[i] = ([side*x, *rng.normal([0, 3], 0.05 if x == 6.5 else 0.1)] if rng.random() < .8
                                  else [side*rng.uniform(0.1, 1), 2, 3])
                p = p+np.clip(aim-p, -0.25, 0.25)
                flights.append(p.copy())
            text = "\n".join(" ".join(map(repr, map(float, q))) for step in flights for q in step)
            lines = subprocess.run([folder+"/judge"], input=text, capture_output=True, text=True, check=True).stdout
            game_says = [list(map(int, line.split())) for line in lines.splitlines()]
            transit, offside, score, penalties = np.zeros((10, 2, 2), int), *(np.zeros(2, int) for _ in range(3))
            for before, after, expected in zip(flights, flights[1:], game_says[1:]):
                soccer.referee(before, after, transit, offside, score, penalties)
                self.assertEqual([*score, *offside, *penalties], expected)
            self.assertGreater(min(score), 10)
            self.assertGreater(min(penalties), 10)


class SoccerOverSdacsTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.memory = Path(self.folder.name)/"memory.json"

    def court(self, **options):
        court = Court(GuidanceBridge(REPO, play="soccer", memory=self.memory), **options)
        court.press("mission")
        return court

    def test_ten_seconds_on_the_pads_then_everyone_plays_a_role(self):
        court = self.court()
        answer = court.run(9.5)
        self.assertEqual({t["stage"] for t in answer["targets"]}, {"ready"})
        self.assertLess(court.p[:, 2].max(), 0.3)
        self.assertLess(np.abs(court.p[:, :2]-PADS[:, :2]).max(), 0.02, "nobody slides about on the pads")
        stages = {t["stage"] for t in court.run(12)["targets"]}
        self.assertTrue(stages <= {"guard", "line-up", "shoot", "retreat"}, stages)
        self.assertGreater(court.p[:, 2].min(), 0.8)

    def test_a_scoring_team_goes_home_before_it_scores_again(self):
        for newer in (False, True):
            with self.subTest(newer_goal_judgement=newer):
                self.check_scoring(self.court(newer=newer))

    def check_scoring(self, court):
        seen, homes = [], []

        def watch(answer):
            state = answer["soccer"]
            if seen and state["score"] != seen[-1]["score"]:
                team = 0 if state["score"][0] != seen[-1]["score"][0] else 1
                self.assertFalse(seen[-1]["offside"][team], "scored while offside")
            if seen and seen[-1]["offside"][0] and not state["offside"][0]:
                homes.append(court.p[:5, 0].max())
            seen.append(state)
        court.run(100, watch)
        self.assertGreater(sum(seen[-1]["score"]), 2)
        self.assertEqual(seen[-1]["penalties"], [0, 0])
        self.assertTrue(homes and max(homes) < 0.1, homes)

    def test_team_mates_keep_apart(self):
        court, closest = self.court(), []

        def watch(_answer):
            if court.time > 16:
                closest.append(min(np.linalg.norm(court.p[i]-court.p[j])
                                   for i in range(10) for j in range(i) if i//5 == j//5))
        court.run(80, watch)
        self.assertGreater(min(closest), 0.45)
        self.assertGreater(np.percentile(closest, 5), 0.6)

    def test_the_set_ends_with_a_landing_and_the_next_press_starts_a_new_one(self):
        court = self.court()
        court.run(10+15+180)
        self.assertTrue(court.last["soccer"]["over"])
        court.run(50)
        parked = []
        court.run(60, lambda _answer: parked.append(np.linalg.norm(court.p-PADS, axis=1).max()))
        self.assertLess(max(parked), 0.35, "landed aircraft stay on their own pads")
        court.press("mission")
        self.assertEqual(court.run(1)["soccer"]["score"], [0, 0])
        self.assertFalse(court.last["soccer"]["over"])

    def test_hold_pauses_the_set_and_keeps_the_score(self):
        court = self.court()
        before = court.run(70)["soccer"]
        court.press("hold")
        self.assertEqual({t["stage"] for t in court.run(5)["targets"]}, {"hold"})
        court.press("mission")
        after = court.run(0.1)["soccer"]
        self.assertEqual(after["score"], before["score"])
        self.assertAlmostEqual(after["time_s"], before["time_s"]+0.1, places=3)
        self.assertNotIn("ready", {t["stage"] for t in court.last["targets"]})

    def test_a_person_who_takes_an_aircraft_is_noticed(self):
        court = self.court(person=(0, lambda t: [-6.5, 0, 0.2] if t < 16 else [0, 2, 2.5]))
        court.run(30)
        self.assertEqual(court.last["soccer"]["hand_flown"], [0])
        self.assertEqual(self.court().run(30)["soccer"]["hand_flown"], [])

    def test_the_game_can_say_who_flies_by_hand(self):
        court = self.court()
        for _ in range(3):
            court.ask(**{str(i): {"autonomous": i != 3} for i in range(10)})
        self.assertEqual(court.last["soccer"]["hand_flown"], [3])

    def test_opponents_get_stronger_after_a_loss_and_weaker_after_a_win(self):
        rival = soccer.Rival(self.memory, top=9)
        start = rival.level
        rival.record(3, 1)
        self.assertEqual(rival.level, start+1)
        self.assertEqual(soccer.Rival(self.memory, top=9).level, start+1, "remembered after a restart")
        rival.record(0, 5)
        self.assertEqual(rival.level, start-1)
        rival.record(2, 2)
        self.assertEqual(rival.level, start-1)
        for _ in range(20):
            rival.record(9, 0)
        self.assertEqual(rival.level, 9)
        self.memory.write_text("{broken", encoding="utf-8")
        self.assertEqual(soccer.Rival(self.memory, top=9).level, start)

    def test_only_sets_against_a_person_change_the_opponent(self):
        start = soccer.Rival(self.memory, top=9).level
        self.court().run(210)
        self.assertFalse(self.memory.exists())
        court = self.court(person=(0, lambda t: PADS[0]))  # never leaves the pad, so the red team wins
        court.run(210)
        result = json.loads(self.memory.read_text(encoding="utf-8"))
        self.assertLess(result["level"], start)
        self.assertEqual(len(result["sets"]), 1)

    def test_the_scoreboard_of_the_game_decides_the_next_opponent(self):
        start = soccer.Rival(self.memory, top=len(LEVELS)-1).level
        court = self.court(person=(0, lambda t: PADS[0]), newer=True)  # on its pad: by its own count red wins
        court.scoreboard = {"score": [2, 0]}  # from before kick-off, not part of the set

        def play(answer):
            if answer["soccer"]["time_s"] > 30:
                court.scoreboard = {"score": [5, 1]}
        court.run(210, play)
        result = json.loads(self.memory.read_text(encoding="utf-8"))
        self.assertEqual(result, {"level": start+1, "sets": [[start, 3, 1]]})
        self.assertEqual(court.last["soccer"]["score"], [3, 1])

    def test_a_set_broken_off_after_a_minute_still_counts(self):
        for seconds, sets in ((40, 0), (90, 1)):
            court = self.court(person=(0, lambda t: PADS[0]))
            court.run(seconds)
            court.p, court.v = PADS.copy(), np.zeros((10, 3))  # RESET
            court.press("hold")
            court.run(1)
            court.press("mission")
            court.run(1)
            self.assertEqual(self.memory.exists(), bool(sets))

    def test_an_aircraft_pushed_off_its_pad_while_landing_goes_round_and_lands_again(self):
        court = self.court()
        court.run(10+15+180+50)
        for press in (None, "return"):  # after a set, and with the RETURN button
            if press:
                court.press(press)
                court.run(1)
            court.p[9], court.v[9] = [7.4, -1.0, 0.45], 0  # measured on Windows: behind its parked neighbours
            for plan in [*court.bridge.sessions.values()]:
                plan.return_stages[9] = "return-land"
                if plan.soccer:
                    plan.soccer.parked.discard(9)
            court.run(60)
            self.assertLess(np.linalg.norm(court.p[9]-PADS[9]), 0.35)

    def test_the_next_set_starts_even_if_the_person_landed_elsewhere(self):
        court = self.court(person=(0, lambda t: [-6.5, 0, 0.2] if t < 16 else [1, 1, 0.2]))
        court.run(10+15+180+50)
        self.assertTrue(court.last["soccer"]["over"])
        court.person = None  # AUTO gives every aircraft back to SDACS
        court.press("mission")
        self.assertFalse(court.run(1)["soccer"]["over"])
        court.run(30)
        self.assertEqual({t["stage"] for t in court.last["targets"]} & {"ready", "launch", "return-land"}, set())

    def test_the_patrol_drill_is_still_there(self):
        court = Court(GuidanceBridge(REPO, play="patrol"))
        court.press("mission")
        self.assertIn("patrol", {t["stage"] for t in court.run(12)["targets"]})


if __name__ == "__main__":
    unittest.main(verbosity=2)
