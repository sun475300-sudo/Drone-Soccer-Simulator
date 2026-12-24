"""A fast practice court: the game's autopilot, court, contacts and FIDA scoring without graphics.

The flight model copies ASoccerDronePawn::CalculateAutonomousRate. Its lags were fitted to 17.7 s of
full-precision telemetry from the released game (v0.7.15-dev-safety3): a run along the whole court was
reproduced within 2.5 cm (rms) and half-metre steps within 1 cm. It is not a model of a real aircraft.
"""
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"Bridge"))
import drone_soccer as soccer

try:
    from numba import njit
except ImportError:  # the tests run without it, only slower
    def njit(**_options):
        return lambda function: function

for _name in ("_fits", "_clear", "referee", "_apart", "_round_the_ring", "decide", "steer"):
    setattr(soccer, _name, njit(nogil=True)(getattr(soccer, _name)))

PADS = np.array([[-6.5, y, 0.2] for y in (0, -1.25, -2.5, 1.25, 2.5)]
                + [[6.5, y, 0.2] for y in (0, 1.25, 2.5, -1.25, -2.5)])
HZ = 60
TILT_LAG, LIFT_LAG = 0.137, 0.064  # seconds, fitted
# SOCCER_PARAMS of the bridge: repulsion, its range, ground repulsion and the largest total
SPACING = (3.0, 1.5, 0.015, 6.0)


@njit(nogil=True)
def field(p, v, goal, avoid, stage, force, k_rep, d0, k_ground, limit):
    """Same numbers as SDACS batch_compute_forces for a team, plus its repulsion from opponents."""
    for i in range(10):
        fx, fy, fz = goal[i, 0]-p[i, 0], goal[i, 1]-p[i, 1], goal[i, 2]-p[i, 2]
        length = math.sqrt(fx*fx+fy*fy+fz*fz)
        if length > 10.0:
            fx, fy, fz = fx*10/length, fy*10/length, fz*10/length
        ox = oy = oz = 0.0
        for j in range(10):
            strength = k_rep*avoid[i]
            if i//5 == j//5:  # a striker that is shooting has the lane to itself: the others give way
                strength = 0.0 if stage[i] == soccer.SHOOT else k_rep
            if j == i or strength == 0.0:
                continue
            x, y, z = p[i, 0]-p[j, 0], p[i, 1]-p[j, 1], p[i, 2]-p[j, 2]
            distance = math.sqrt(x*x+y*y+z*z)
            if distance < 1e-3 or distance >= d0:
                continue
            x, y, z = x/distance, y/distance, z/distance
            push = strength*(1/distance-1/d0)/distance**2
            closing = -((v[i, 0]-v[j, 0])*x+(v[i, 1]-v[j, 1])*y+(v[i, 2]-v[j, 2])*z)
            if closing > 0:
                push *= min(1+closing/3, 3.0)
            if i//5 == j//5:
                fx, fy, fz = fx+push*x, fy+push*y, fz+push*z
            else:
                ox, oy, oz = ox+push*x, oy+push*y, oz+push*z
        fz += k_ground*(1/max(p[i, 2], 0.1)-0.2)
        length = math.sqrt(fx*fx+fy*fy+fz*fz)
        scale = min(1.0, limit/max(length, 1e-9))
        force[i, 0], force[i, 1], force[i, 2] = fx*scale+ox, fy*scale+oy, fz*scale+oz


@njit(nogil=True)
def play(tactics, pace, person, seed, seconds, spacing, trace):
    """One set. person = (speed, acceleration, wobble) of a person-like blue striker, or zeros for none.

    Returns goals, penalties and shots for both teams and how long team mates were within 0.6 m.
    """
    np.random.seed(seed)
    p, v = PADS.copy(), np.zeros((10, 3))
    lag, thrust, trim = np.zeros((10, 3)), np.zeros((10, 3)), np.zeros((10, 3))
    target, pending, goal, force = p.copy(), p.copy(), p.copy(), np.zeros((10, 3))
    speed, avoid, clock, side = np.zeros(10), np.zeros(10), np.zeros(10), np.zeros(10)
    stage, transit = np.full(10, soccer.LAUNCH), np.zeros((10, 2, 2), np.int64)
    offside, score, penalties = np.zeros(2, np.int64), np.zeros(2, np.int64), np.zeros(2, np.int64)
    shots, crowded, wobble = np.zeros(2, np.int64), np.zeros(2), np.zeros(3)
    for i in range(10):
        side[i] = 1.0 if np.random.random() < 0.5 else -1.0
        clock[i] = -np.random.random()*0.5
    # Vary what is only known roughly, so that a tactic cannot rely on one exact aircraft.
    slow, quick = TILT_LAG*np.random.uniform(0.8, 1.3), LIFT_LAG*np.random.uniform(0.8, 1.5)
    bounce, delay = np.random.uniform(0.15, 0.35), np.random.randint(1, 6)
    for tick in range(int(seconds*HZ)):
        if tick % 6 == 0:
            before = stage.copy()
            soccer.decide(p, v, offside, stage, clock, side, tactics, 0.1, goal, speed, avoid)
            for i in range(10):
                speed[i] *= pace[i//5]
                if stage[i] == soccer.SHOOT and before[i] != soccer.SHOOT:
                    shots[i//5] += 1
            field(p, v, goal, avoid, stage, force, *spacing)
            soccer.steer(p, v, force, speed, tactics, pending)
            for a in range(3):
                wobble[a] = 0.87*wobble[a]+0.5*person[2]*np.random.normal()
        if tick % 6 == delay:
            target[:] = pending
        old = p.copy()
        for i in range(10):
            if i == 0 and person[0] > 0:
                _move(p, v, lag, thrust, i, _hand_flown(p, v, goal, wobble, person), 0.1, 0.1)
            else:
                _move(p, v, lag, thrust, i, autopilot(p, v, trim, target, i), slow, quick)
            _walls_and_rings(p, v, i)
        for i in range(10):
            for j in range(i+1, 10):
                x, y, z = p[j, 0]-p[i, 0], p[j, 1]-p[i, 1], p[j, 2]-p[i, 2]
                distance = math.sqrt(x*x+y*y+z*z)
                if i//5 == j//5 and distance < 0.6:
                    crowded[i//5] += 1/HZ
                if distance >= 0.4 or distance < 1e-6:
                    continue
                n = (x/distance, y/distance, z/distance)
                closing = sum([(v[i, a]-v[j, a])*n[a] for a in range(3)])
                for a in range(3):
                    p[i, a] -= n[a]*(0.4-distance)/2
                    p[j, a] += n[a]*(0.4-distance)/2
                    if closing > 0:
                        v[i, a] -= n[a]*closing*(1+bounce)/2
                        v[j, a] += n[a]*closing*(1+bounce)/2
        # The stricter judgement of the released game: what counts there counts in newer builds too.
        # Teams that learned under the newer one dived along the rim and never scored in the released game.
        soccer.referee(old, p, transit, offside, score, penalties, 0.0, True)
        if tick % 6 == 0 and tick//6 < len(trace):
            trace[tick//6] = p
    return score, penalties, shots, crowded


@njit(nogil=True)
def autopilot(p, v, trim, target, i):
    """Acceleration the game's position controller asks for."""
    vx, vy, vz = 0.8*(target[i, 0]-p[i, 0]), 0.8*(target[i, 1]-p[i, 1]), 0.8*(target[i, 2]-p[i, 2])
    scale = min(1.0, 2.2/max(math.hypot(vx, vy), 1e-9))
    error = (vx*scale-v[i, 0], vy*scale-v[i, 1], min(1.5, max(-1.2, vz))-v[i, 2])
    for a in range(3):
        trim[i, a] = min(0.8, max(-0.8, trim[i, a]+0.25*error[a]/HZ))
    ax, ay = 1.6*error[0]+trim[i, 0], 1.6*error[1]+trim[i, 1]
    scale = min(1.0, 3.2/max(math.hypot(ax, ay), 1e-9))
    return ax*scale, ay*scale, min(4.0, max(-3.0, 1.6*error[2]+trim[i, 2]))


@njit(nogil=True)
def _move(p, v, lag, thrust, i, wanted, tilt, lift):
    """The aircraft tilts and spins up towards the wanted acceleration, then drifts for one step."""
    drag = 0.02*math.sqrt(v[i, 0]**2+v[i, 1]**2+v[i, 2]**2)
    for a in range(3):
        if a < 2:
            lag[i, a] += (wanted[a]-lag[i, a])/HZ/tilt
            thrust[i, a] += (lag[i, a]-thrust[i, a])/HZ/tilt
        else:
            thrust[i, a] += (wanted[a]-thrust[i, a])/HZ/lift
        v[i, a] += (thrust[i, a]-drag*v[i, a])/HZ
        p[i, a] += v[i, a]/HZ


@njit(nogil=True)
def _hand_flown(p, v, goal, wobble, person):
    """A person flies the same plan faster and less exactly than the autopilot."""
    vx, vy, vz = (2.0*(goal[0, 0]+wobble[0]-p[0, 0]), 2.0*(goal[0, 1]+wobble[1]-p[0, 1]),
                  2.0*(goal[0, 2]+wobble[2]-p[0, 2]))
    scale = min(1.0, person[0]/max(math.hypot(vx, vy), 1e-9))
    ax, ay, az = (4*(vx*scale-v[0, 0]), 4*(vy*scale-v[0, 1]), 4*(min(2.0, max(-2.0, vz))-v[0, 2]))
    scale = min(1.0, person[1]/max(math.hypot(ax, ay), 1e-9))
    return ax*scale, ay*scale, min(6.0, max(-5.0, az))


@njit(nogil=True)
def _walls_and_rings(p, v, i):
    for a, low, high in ((0, -7.8, 7.8), (1, -3.3, 3.3), (2, 0.2, 4.3)):
        if p[i, a] < low:
            p[i, a], v[i, a] = low, max(v[i, a], -0.1*v[i, a])
        elif p[i, a] > high:
            p[i, a], v[i, a] = high, min(v[i, a], -0.1*v[i, a])
    for plane in (-soccer.GOAL_X, soccer.GOAL_X):
        x = p[i, 0]-plane
        if abs(x) > 0.28:
            continue
        y, z = p[i, 1], p[i, 2]-soccer.GOAL_Z
        radius = math.hypot(y, z)
        nx, nr = x-min(0.08, max(-0.08, x)), radius-min(0.5, max(0.3, radius))
        distance = math.hypot(nx, nr)
        if distance >= 0.2 or distance < 1e-6 or radius < 1e-6:
            continue
        n = (nx/distance, nr/distance*y/radius, nr/distance*z/radius)
        inward = v[i, 0]*n[0]+v[i, 1]*n[1]+v[i, 2]*n[2]
        for a in range(3):
            p[i, a] += n[a]*(0.2-distance)
            if inward < 0:
                v[i, a] -= 1.2*inward*n[a]
