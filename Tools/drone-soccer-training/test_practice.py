"""The practice court must fly like the game, steer like the bridge and hold teams that really learned."""
import json
import os
from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE)]
import practice
import train
from practice import soccer
from drone_soccer_levels import LEVELS
import sdacs_bridge

REPO = Path(os.environ.get("SDACS_REPO", str(ROOT.parent/"swarm-drone-atc")))


class PracticeCourtTests(unittest.TestCase):
    def test_flies_like_the_released_game(self):
        """Replay the targets of a measured flight and compare the paths."""
        measured = json.loads((HERE/"measured-flight.json").read_text())
        p = np.zeros((3, 3))
        p[0, 0], p[1, 1], p[2, 2] = measured["positions"][0]
        v, lag, thrust, trim = (np.zeros((3, 3)) for _ in range(4))
        changes, target, errors = dict((row[0], row[1:]) for row in measured["targets"]), p.copy(), []
        for frame in range(3*len(measured["positions"])-2):
            if frame % 3 == 0:
                errors.append([p[a, a]-measured["positions"][frame//3][a] for a in range(3)])
            for _ in range(practice.HZ//30):
                for i in range(3):
                    practice._move(p, v, lag, thrust, i, practice.autopilot(p, v, trim, target, i),
                                   practice.TILT_LAG, practice.LIFT_LAG)
            if frame in changes:  # an answer arrives one frame after the question
                target[0, 0], target[1, 1], target[2, 2] = changes[frame]
        rms = np.sqrt(np.mean(np.square(errors), axis=0))
        self.assertLess(rms[0], 0.05, "along the court")
        self.assertLess(rms[1], 0.02, "half-metre steps sideways")
        self.assertLess(rms[2], 0.05, "climbs and descents")

    def test_spacing_equals_the_sdacs_potential_field(self):
        bridge = sdacs_bridge.GuidanceBridge(REPO)
        params = {**bridge.params, **sdacs_bridge.SOCCER_PARAMS}
        self.assertEqual(practice.SPACING, (params["k_rep_drone"], params["d0_drone"], params["k_rep_obs"],
                                            params["max_force"]))
        rng = np.random.default_rng(1)
        for _ in range(50):
            p = rng.uniform([-7, -3, 0.3], [7, 3, 4.2], (10, 3))
            p[1] = p[0]+rng.uniform(-0.5, 0.5, 3)
            v, goal = rng.uniform(-2, 2, (10, 3)), p+rng.uniform(-1.5, 1.5, (10, 3))
            stage, avoid, force = np.full(10, soccer.GUARD), rng.uniform(0, 1, 10), np.zeros((10, 3))
            stage[rng.integers(10)] = soccer.SHOOT
            avoid[rng.integers(10)] = 0
            practice.field(p, v, goal, avoid, stage, force, *practice.SPACING)
            np.testing.assert_allclose(force, bridge.potential_field(p, v, goal, avoid, stage), atol=1e-9)

    def test_the_learned_teams_beat_the_untrained_one(self):
        untrained = train.tactics((train.UNTRAINED-train.LOW)/(train.HIGH-train.LOW))
        own, other, points = train.goals(LEVELS[-1][0], untrained, 24, 5)
        self.assertGreater(own-other, 3)
        self.assertGreater(points, 0.9)

    def test_higher_levels_are_harder_to_beat(self):
        mates = LEVELS[len(LEVELS)//2][0]
        leads = [train.lead_over_people(*LEVELS[level], mates, 40) for level in (0, len(LEVELS)//2, len(LEVELS)-1)]
        self.assertGreater(leads[1], leads[0]+1)
        self.assertGreater(leads[2], leads[1]+1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
