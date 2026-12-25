"""Drone soccer tactics for the SDACS bridge: a practice aid under FIDA Class 40 rules.

decide() gives every aircraft a destination that suits its position in the team. The bridge passes the
destinations to the SDACS potential field, which keeps team mates apart, and steer() turns the result
into targets for the game. These functions only loop over arrays, so Tools/drone-soccer-training/train.py
compiles the same code and plays thousands of sets with it.
"""
import json
import math
from collections import namedtuple
from pathlib import Path

import numpy as np

# Same geometry as Source/ImperialWingsSimulator/DroneSoccerRules.h
GOAL_X, GOAL_Z, OPENING, BALL = 6.5, 3.0, 0.30, 0.20
PASSAGE = 0.16/2+BALL  # half the ring thickness plus the ball
READY_S, SET_S = 10.0, 180.0
READY, LAUNCH, GUARD, LINE_UP, SHOOT, RETREAT = range(6)
STAGES = ("ready", "launch", "guard", "line-up", "shoot", "retreat")

# Everything a team learns. Distances in metres, times in seconds, speeds in m/s.
Tactics = namedtuple("Tactics", (
    "line_up swing dip aim carrot shot_speed gap patience give_up avoid way_back "  # striker
    "escort wide screen "                                                     # guide
    "libero libero_follow sweeper sweeper_follow keeper keeper_follow lead press push "
    "grip damp"))                                                             # how hard each one steers


def referee(before, after, transit, offside, score, penalties, slack=0.0, released=False):
    """MatchRules::Update for fixed goals. Changes transit, offside, score and penalties in place.

    released judges like v0.7.15-dev-safety3, which missed goals that touched the rim first.
    """
    for i in range(10):
        for attacking in range(2):
            sign = 1.0-2.0*attacking
            a, b = sign*before[i, 0]-GOAL_X, sign*after[i, 0]-GOAL_X
            own_ring = i//5 != attacking
            if transit[i, attacking, 0] == 0:
                if a <= -PASSAGE < b:
                    transit[i, attacking, 0], transit[i, attacking, 1] = 1, 1
                elif a >= PASSAGE > b:
                    transit[i, attacking, 0], transit[i, attacking, 1] = -1, 1
                    if own_ring and _fits(before[i], after[i], (PASSAGE-a)/(b-a), slack):
                        penalties[i//5] += 1
            direction = transit[i, attacking, 0]
            if direction == 0:
                continue
            if not _clear(before[i], after[i], a, b, slack, released):
                transit[i, attacking, 1] = 0
            if direction*b >= PASSAGE:
                if transit[i, attacking, 1] and not own_ring and i % 5 == 0 and abs(b-a) > 1e-9:
                    team = i//5
                    if direction == 1:
                        if offside[team]:
                            penalties[team] += 1
                        else:
                            score[team] += 1
                    offside[team] = 1
                transit[i, attacking, 0] = 0
            elif direction*b <= -PASSAGE:
                transit[i, attacking, 0] = 0
    for team in range(2):
        if offside[team]:
            home = True
            for i in range(team*5, team*5+5):
                if (1-2*team)*after[i, 0]+BALL >= -1e-9:  # touching the line is not home yet
                    home = False
            if home:
                offside[team] = 0


def _clear(before, after, a, b, slack, released):
    """The ball fits the opening wherever this movement is inside the hoop. a, b: distances past its middle."""
    reach, slack = (PASSAGE, slack) if released else (PASSAGE-BALL, slack+0.01)
    if max(a, b) < -reach or min(a, b) > reach:
        return True
    if abs(b-a) < 1e-9:
        return _fits(before, after, 0.0, slack) and _fits(before, after, 1.0, slack)
    return _fits(before, after, (-reach-a)/(b-a), slack) and _fits(before, after, (reach-a)/(b-a), slack)


def _fits(before, after, t, slack):
    """The whole ball is inside the opening at fraction t of this movement."""
    t = min(1.0, max(0.0, t))
    y = before[1]+(after[1]-before[1])*t
    z = before[2]+(after[2]-before[2])*t-GOAL_Z
    return y*y+z*z < (OPENING-BALL+slack)**2-1e-9


def _apart(p, i, j):
    return math.sqrt((p[i, 0]-p[j, 0])**2+(p[i, 1]-p[j, 1])**2+(p[i, 2]-p[j, 2])**2)


def _round_the_ring(x, y, z, gx, gy, gz, angle):
    """Next way point of a path that passes beside a goal ring, never into it."""
    for plane in (-GOAL_X, GOAL_X):
        if abs(x-plane) >= 0.4 and (x-plane)*(gx-plane) > 0.0:
            continue
        if math.hypot(y, z-GOAL_Z) >= 0.9:
            return plane+math.copysign(0.5, gx-plane), y, z
        # In the mouth of the ring: keep off it and slide outwards first.
        return (plane+math.copysign(max(0.5, abs(x-plane)), x-plane),
                0.95*math.cos(angle), GOAL_Z+0.95*math.sin(angle))
    return gx, gy, gz


def decide(p, v, offside, stage, clock, side, tactics, dt, goal, speed, avoid):
    """Fill goal, speed and avoid for ten aircraft; stage, clock and side carry over between calls.

    Each team is worked out as if it attacked towards +x, so both play the same way.
    """
    for i in range(10):
        team, role = i//5, i % 5
        s, k = 1.0-2.0*team, tactics[team]
        x, y, z = s*p[i, 0], s*p[i, 1], p[i, 2]
        clock[i] += dt
        speed[i], avoid[i], through = 2.2, 0.0, False
        if z < 0.45 and stage[i] != LAUNCH:
            stage[i], clock[i] = LAUNCH, 0.0
        if stage[i] == LAUNCH and z > 1.1:
            stage[i], clock[i] = (LINE_UP if role == 0 else GUARD), 0.0
        if stage[i] == LAUNCH:
            gx, gy, gz, through = x, y, 1.3, True
        elif role == 0:
            to_ring, miss = GOAL_X-x, math.hypot(y, z-GOAL_Z)
            drift = math.hypot(v[i, 1], v[i, 2])
            if offside[team] and stage[i] != RETREAT:
                stage[i], clock[i] = RETREAT, 0.0
            elif not offside[team] and stage[i] == RETREAT:
                stage[i], clock[i] = LINE_UP, 0.0
            # Give up a blocked shot. One that has reached the ring gets the time to pass through it.
            entering = to_ring < PASSAGE+0.1
            if stage[i] == SHOOT and ((miss > k.aim+0.25 and not entering)
                                      or clock[i] > k.give_up+1.5*entering):
                stage[i], clock[i], side[i] = LINE_UP, 0.0, -side[i]
            if stage[i] == LINE_UP and 0.4 < to_ring < k.line_up+0.35 and miss+0.4*drift < k.aim:
                gap = 9.0
                for j in range(5-5*team, 10-5*team):
                    if x < s*p[j, 0] < GOAL_X+0.3:
                        gap = min(gap, math.hypot(p[j, 1], p[j, 2]-GOAL_Z))
                if gap > k.gap or clock[i] > k.patience:
                    stage[i], clock[i] = SHOOT, 0.0
            if stage[i] == SHOOT:
                gx, gy, gz = min(x+k.carrot, GOAL_X+1.0), 0.0, GOAL_Z
                speed[i], through = k.shot_speed, True
            elif stage[i] == RETREAT:
                gx, gy, gz = -1.0, side[i]*1.2, 2.0
                avoid[i] = k.avoid
            else:
                far = min(1.0, max(0.0, (to_ring-k.line_up)/3.0))
                gx, gy, gz = GOAL_X-k.line_up, side[i]*k.swing*far, GOAL_Z+k.dip*far
                avoid[i] = k.avoid
        elif role == 1:
            striker = team*5
            if offside[team] or stage[striker] == LAUNCH:
                gx, gy, gz = -1.2, side[i]*1.6, 2.4
                avoid[i] = k.avoid
            else:
                sx, nearest, blocker = s*p[striker, 0], 0.8, -1
                if GOAL_X-sx < k.screen:
                    for j in range(5-5*team, 10-5*team):
                        if sx < s*p[j, 0] < GOAL_X+0.3:
                            miss = math.hypot(p[j, 1], p[j, 2]-GOAL_Z)
                            if miss < nearest:
                                nearest, blocker = miss, j
                if blocker >= 0:  # shoulder it off the shooting line
                    bx, by, bz = s*p[blocker, 0], s*p[blocker, 1], p[blocker, 2]
                    length = max(0.2, math.sqrt((bx-x)**2+(by-y)**2+(bz-z)**2))
                    gx, gy, gz = bx+0.3*(bx-x)/length, by+0.9*(by-y)/length, bz+0.9*(bz-z)/length
                else:
                    gx = min(sx+k.escort, GOAL_X-0.9)
                    gy, gz = s*p[striker, 1]+side[i]*k.wide, p[striker, 2]
        else:
            threat = 5-5*team
            reach, follow = ((k.libero, k.libero_follow) if role == 2 else
                             (k.sweeper, k.sweeper_follow) if role == 3 else (k.keeper, k.keeper_follow))
            dx = s*(p[threat, 0]+k.lead*v[threat, 0])+GOAL_X
            dy = s*(p[threat, 1]+k.lead*v[threat, 1])
            dz = p[threat, 2]+k.lead*v[threat, 2]-GOAL_Z
            distance = max(0.2, math.sqrt(dx*dx+dy*dy+dz*dz))
            gx, gy, gz = reach-GOAL_X, 0.0, GOAL_Z
            if dx > 0.3 and not offside[1-team]:
                share = min(1.0, reach/distance)
                gx += follow*(dx*share-reach)
                gy, gz = follow*dy*share, GOAL_Z+follow*dz*share
                # One of the two outer defenders meets the striker and pushes it back out.
                other = i+1 if role == 2 else i-1
                if role != 4 and distance < k.press and (
                        _apart(p, i, threat), i) < (_apart(p, other, threat), other):
                    gx = dx-GOAL_X+k.push*dx/distance
                    gy, gz = dy+k.push*dy/distance, GOAL_Z+dz+k.push*dz/distance
            gx = min(-0.5, max(0.45-GOAL_X, gx))
        if not through:
            gx, gy, gz = _round_the_ring(x, y, z, gx, gy, gz, k.way_back)
        # Full speed needs 2.75 m of distance. A nearer point leaves the potential field room to act.
        dx, dy, dz = gx-x, gy-y, gz-z
        near = min(1.0, 2.75/max(1e-9, math.sqrt(dx*dx+dy*dy+dz*dz)))
        goal[i, 0] = s*min(7.7, max(-7.7, x+dx*near))
        goal[i, 1] = s*min(3.2, max(-3.2, y+dy*near))
        goal[i, 2] = min(4.2, max(0.3, z+dz*near))


def steer(p, v, force, speed, tactics, target):
    """Turn potential-field advice into game targets. The game flies at 0.8 m/s per metre of distance."""
    for i in range(10):
        k = tactics[i//5]
        cx, cy, cz = (k.grip*force[i, 0]-k.damp*v[i, 0], k.grip*force[i, 1]-k.damp*v[i, 1],
                      k.grip*force[i, 2]-k.damp*v[i, 2])
        scale = min(1.0, speed[i]/max(1e-9, math.hypot(cx, cy)))
        target[i, 0] = min(7.75, max(-7.75, p[i, 0]+cx*scale/0.8))
        target[i, 1] = min(3.25, max(-3.25, p[i, 1]+cy*scale/0.8))
        target[i, 2] = min(4.25, max(0.25, p[i, 2]+min(1.5, max(-1.2, cz))/0.8))


class SoccerSet:
    """One press of AUTO: ten seconds on the pads, three minutes of play, then everyone goes home."""

    def __init__(self):
        self.time, self.play_from, self.over = -READY_S, None, False
        self.score, self.penalties, self.offside = (np.zeros(2, np.int64) for _ in range(3))
        self.transit = np.zeros((10, 2, 2), np.int64)
        self.stage, self.clock = np.full(10, READY), np.zeros(10)
        self.side = np.array([1.0, -1.0]*5)
        self.goal, self.speed, self.avoid = np.zeros((10, 3)), np.zeros(10), np.zeros(10)
        self.before, self.hand_flown, self.parked, self.earlier = None, [], set(), None

    def advance(self, dt, p, v, homes, by_hand, tactics, pace, scoreboard=None):
        """Judge the last movement and choose ten destinations. Returns False once the set is over."""
        self.time += dt
        if by_hand is not None:
            self.hand_flown = by_hand
        if self.play_from is None:
            self.earlier = scoreboard
            self._kick_off(p, v, homes, by_hand is None)
        elif self.time-self.play_from >= SET_S:
            self.over = True
        else:
            if self.before is not None:
                # Ten samples a second blur the edge of the opening. Counting a near miss as a passage only
                # sends the team home once too often, while the opposite could earn it a penalty.
                # Only builds that say who flies by hand also have the newer goal judgement.
                referee(self.before, p, self.transit, self.offside, self.score, self.penalties, 0.03, by_hand is None)
            decide(p, v, self.offside, self.stage, self.clock, self.side, tactics, dt,
                   self.goal, self.speed, self.avoid)
            self.speed *= np.repeat(pace, 5)
        if self.earlier is not None and scoreboard is not None:
            # The set ends the way the game shows it. The count above is generous on purpose.
            self.score[:] = scoreboard-self.earlier
        self.before = p.copy()
        return not self.over

    def _kick_off(self, p, v, homes, guess):
        """Wait on the pads, hover above them, and start when everyone SDACS can reach is up."""
        self.speed[:], self.avoid[:] = 2.2, 0.0
        if self.time < 0:
            self.stage[:], self.goal[:] = READY, p
            self.goal[:, 2] = 0.25
            return
        self.stage[:], self.goal[:], self.goal[:, 2] = LAUNCH, homes, 1.3
        up = np.linalg.norm(p-self.goal, axis=1) < 0.4
        if (up & (np.linalg.norm(v, axis=1) < 0.4)).sum() >= 9 or self.time > 12.0:
            self.play_from = self.time
            if guess:  # the released game does not say which aircraft a person has taken over
                self.hand_flown = np.flatnonzero(~up).tolist()


class Rival:
    """Remembers how strong the opponents have to be for close sets against this person."""

    def __init__(self, path, top):
        self.path, self.top, self.level, self.sets = path and Path(path), top, top//3, []
        try:
            saved = json.loads(self.path.read_text(encoding="utf-8"))
            self.level, self.sets = min(top, max(0, int(saved["level"]))), list(saved["sets"])
        except (AttributeError, OSError, ValueError, KeyError, TypeError):
            pass  # nothing remembered yet, or the file is damaged: start from the beginning

    def record(self, person, opponents):
        """A lost set makes the opponents one level stronger, a won set one weaker; clear results count double."""
        person, opponents = int(person), int(opponents)
        self.sets = (self.sets+[[self.level, person, opponents]])[-200:]
        margin = person-opponents
        self.level = min(self.top, max(0, self.level+(margin > 0)-(margin < 0)+(margin > 3)-(margin < -3)))
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            partial = self.path.with_suffix(".tmp")
            partial.write_text(json.dumps({"level": self.level, "sets": self.sets}), encoding="utf-8")
            partial.replace(self.path)
