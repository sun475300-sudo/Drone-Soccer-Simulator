"""Let the drone soccer teams teach themselves by playing sets against their own champions.

  python train.py learn  champions.json --minutes 10     start, or continue from the last champion in the file
  python train.py levels champions.json                  turn the champions into Bridge/drone_soccer_levels.py
  python train.py score  champions.json                  show how each level does against a person-like striker

Needs numpy and numba (pip install -r requirements.txt). Nothing here talks to the game.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import time

import numpy as np

import practice
from practice import soccer

LEVELS_FILE = Path(practice.soccer.__file__).with_name("drone_soccer_levels.py")
LEVEL_COUNT = 11
# lowest, highest and untrained value of every number a team may choose
RANGES = dict(
    line_up=(0.6, 4, 1.5), swing=(0, 2.5, 0.8), dip=(-1.5, 1, 0), aim=(0.05, 0.9, 0.15), carrot=(0.5, 2.5, 1),
    shot_speed=(0.6, 2.2, 1.2), gap=(0, 0.9, 0.45), patience=(0, 12, 8), give_up=(0.8, 8, 4), avoid=(0, 1, 0.5),
    way_back=(-3.1, 3.1, -1.57), escort=(-1.2, 3, 1.5), wide=(0, 1.8, 1), screen=(0, 6, 2.5),
    libero=(1.5, 7, 3.5), libero_follow=(0, 1, 0.8), sweeper=(0.9, 4, 2), sweeper_follow=(0, 1, 0.7),
    keeper=(0.45, 2, 0.8), keeper_follow=(0, 1, 0.5), lead=(0, 0.8, 0.2), press=(0, 5, 2.5), push=(-0.5, 1.5, 0.3),
    grip=(0.8, 5, 1.6), damp=(0, 2.5, 0.5))
LOW, HIGH, UNTRAINED = np.array([RANGES[name] for name in soccer.Tactics._fields], float).T
NOBODY = (0.0, 0.0, 0.0)
pool = ThreadPoolExecutor(os.cpu_count())


def tactics(x):
    return soccer.Tactics(*map(float, LOW+(HIGH-LOW)*np.clip(x, 0, 1)))


def play(blue, red, seed, person=NOBODY, pace=(1.0, 1.0)):
    return practice.play((blue, red), np.array(pace), np.array(person), seed, soccer.SET_S,
                         practice.SPACING, np.zeros((0, 10, 3)))


def person_like(seed):
    """Speed, acceleration and wobble of a person-like striker, and the habits it brings along."""
    rng = np.random.default_rng(seed)
    speed = rng.uniform(1.8, 5.0)
    return (speed, 1.4*speed, rng.uniform(0.03, 0.12)), dict(
        line_up=rng.uniform(0.8, 3), swing=rng.uniform(0, 2), dip=rng.uniform(-1.5, 1), aim=rng.uniform(0.08, 0.6),
        carrot=rng.uniform(0.6, 2), shot_speed=rng.uniform(1, speed), gap=rng.uniform(0, 0.6),
        patience=rng.uniform(0, 6), give_up=rng.uniform(1, 4))


def against_a_person(team, mates, seed, pace=1.0):
    """The red team meets a different person-like blue striker for every seed."""
    person, habits = person_like(seed)
    return play(mates._replace(**habits), team, seed, person, (1.0, pace))


def goals(own, other, sets, seed):
    """Average goals for and against, and points (1 win, 0.5 draw). Sides alternate."""
    results = list(pool.map(lambda i: play(own, other, seed+i)[0] if i % 2 == 0 else
                            play(other, own, seed+i)[0][::-1], range(sets)))
    results = np.array(results)
    return (*results.mean(0), np.mean((results[:, 0] > results[:, 1])+0.5*(results[:, 0] == results[:, 1])))


def worth(result, me):
    """Goals decide. Penalties cost one each; shots and team mates in each other's way count a little."""
    score, penalties, shots, crowded = result
    return (1.1*score[me]-score[1-me]-penalties[me]+0.05*(shots[me]-shots[1-me])-0.03*crowded[me])


class Evolution:
    """Covariance matrix adaptation (Hansen's CMA-ES): sample around a team, move towards what worked."""

    def __init__(self, x, step, size, rng):
        n, half = len(x), size//2
        self.x, self.step, self.size, self.rng, self.rounds = np.array(x, float), step, size, rng, 0
        weights = math.log(half+0.5)-np.log(np.arange(1, half+1))
        self.weights = weights/weights.sum()
        m = self.mass = 1/np.sum(self.weights**2)
        self.c_step, self.c_path = (m+2)/(n+m+5), (4+m/n)/(n+4+2*m/n)
        self.damping = 1+2*max(0, math.sqrt((m-1)/(n+1))-1)+self.c_step
        self.c_one = 2/((n+1.3)**2+m)
        self.c_many = min(1-self.c_one, 2*(m-2+1/m)/((n+2)**2+m))
        self.shape, self.path, self.step_path = np.eye(n), np.zeros(n), np.zeros(n)
        self.normal = math.sqrt(n)*(1-1/(4*n)+1/(21*n*n))

    def ask(self):
        width, self.axes = np.linalg.eigh(self.shape)
        self.width = np.sqrt(np.maximum(width, 1e-12))
        self.moves = (self.rng.standard_normal((self.size, len(self.x)))*self.width)@self.axes.T
        return self.x+self.step*self.moves

    def tell(self, fitness):
        self.rounds += 1
        best = self.moves[np.argsort(-fitness)[:len(self.weights)]]
        move = self.weights@best
        self.x = np.clip(self.x+self.step*move, 0, 1)
        c = self.c_step
        self.step_path = (1-c)*self.step_path+math.sqrt(c*(2-c)*self.mass)*(self.axes@((self.axes.T@move)/self.width))
        length = np.linalg.norm(self.step_path)
        steady = length/math.sqrt(1-(1-c)**(2*self.rounds)) < (1.4+2/(len(self.x)+1))*self.normal
        c = self.c_path
        self.path = (1-c)*self.path+steady*math.sqrt(c*(2-c)*self.mass)*move
        self.shape = ((1-self.c_one-self.c_many)*self.shape+self.c_one*np.outer(self.path, self.path)
                      + self.c_many*(best.T*self.weights)@best)
        self.step = min(0.18, self.step*math.exp((self.c_step/self.damping)*(length/self.normal-1)))


def learn(path, minutes, seed):
    rng, began = np.random.default_rng(seed), time.time()
    champions = json.loads(path.read_text()) if path.exists() else [((UNTRAINED-LOW)/(HIGH-LOW)).tolist()]
    search, failures = Evolution(champions[-1], 0.15, 22, rng), 0
    while time.time()-began < minutes*60:
        teams = [tactics(x) for x in champions]
        # The current champion, older ones so that nothing is forgotten, and four person-like strikers.
        rivals = [teams[-1]]*2+[teams[rng.integers(max(0, len(teams)-8), len(teams))] for _ in range(6)]
        seeds = rng.integers(1, 2**31, len(rivals))
        candidates = search.ask()

        def trial(job):
            candidate, rival, number, place = job
            if place >= 4:
                return worth(against_a_person(tactics(candidate), rival, number), 1)
            if place % 2:
                return worth(play(tactics(candidate), rival, number), 0)
            return worth(play(rival, tactics(candidate), number), 1)
        jobs = [(c, rival, int(number), place) for c in candidates
                for place, (rival, number) in enumerate(zip(rivals, seeds))]
        fitness = np.array(list(pool.map(trial, jobs))).reshape(len(candidates), -1).mean(1)
        outside = np.maximum(0, np.abs(candidates-0.5)-0.5)
        search.tell(fitness-4*np.sum(outside**2, axis=1))
        if search.rounds % 8:
            continue
        # A new champion has to beat the last four, not just find a trick against the latest one.
        recent, number = teams[-4:], int(rng.integers(1, 2**30))
        own, other, points = np.mean([goals(tactics(search.x), team, 64//len(recent), number) for team in recent],
                                     axis=0)
        news, failures = "", failures+1
        if own-other > 0.3 and points > 0.54:
            champions.append(search.x.tolist())
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(champions))
            news, failures = f"  new champion {len(champions)-1}", 0
        elif own-other < -1.5 or failures >= 6:
            search, failures = Evolution(champions[-1], 0.12, 22, rng), 0
            news = f"  back to champion {len(champions)-1}"
        print(f"{time.time()-began:5.0f} s  {own:.2f} : {other:.2f} against the last champions{news}", flush=True)


def lead_over_people(team, pace, mates, sets=60):
    """Average goal lead of a red team over person-like blue strikers with the given team mates."""
    results = np.array(list(pool.map(lambda i: against_a_person(team, mates, 7000+i, pace)[0], range(sets))))
    return float(np.mean(results[:, 1]-results[:, 0]))


def make_levels(path):
    """Pick evenly spaced opponents from the champions, slowed down for beginners."""
    teams = [tactics(x) for x in json.loads(path.read_text())]
    mates = teams[len(teams)//2]
    table = sorted((lead_over_people(team, pace, mates), number, pace)
                   for number, team in enumerate(teams) for pace in (0.4, 0.55, 0.7, 0.85, 1.0))
    leads = np.linspace(table[0][0], table[-1][0], LEVEL_COUNT)
    chosen = [min(table, key=lambda row: abs(row[0]-lead)) for lead in leads]
    lines = ['"""Learned by Tools/drone-soccer-training/train.py. One line per level, weakest first:',
             "tactics, share of full speed, and the average goal lead over person-like strikers in practice.",
             '"""', "from drone_soccer import Tactics", "", "LEVELS = ("]
    for lead, number, pace in chosen:
        values = ", ".join(f"{name}={float(f'{value:.3g}')}" for name, value in teams[number]._asdict().items())
        lines.append(f"    (Tactics({values}), {pace}),  # champion {number}, {lead:+.1f}")
    LEVELS_FILE.write_text("\n".join(lines)+"\n)\n", encoding="utf-8")
    print("\n".join(line[-28:] for line in lines[6:]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["learn", "levels"])
    parser.add_argument("champions", type=Path)
    parser.add_argument("--minutes", type=float, default=10)
    parser.add_argument("--seed", type=int, default=1)
    options = parser.parse_args()
    if options.action == "learn":
        learn(options.champions, options.minutes, options.seed)
    else:
        make_levels(options.champions)
