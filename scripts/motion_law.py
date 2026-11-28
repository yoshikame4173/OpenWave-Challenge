
import json
import math
import sys
import traceback
from pathlib import Path
from fractions import Fraction

ROOT = Path(__file__).resolve().parent.parent


class MotionLaw:

    def __init__(self, settings_path=None):

        path = settings_path or ROOT / "settings.json"

        with open(path, encoding="utf-8") as f:
            self.settings = json.load(f)

        m = self.settings["motion"]
        g = self.settings["geometry"]
        s = self.settings["simulation"]

        self.stroke = Fraction(str(g["stroke_m"]))
        self.down_speed = Fraction(str(m["down_speed_mps"]))
        self.up_speed = Fraction(str(m["up_speed_mps"]))
        self.tau = Fraction(str(m["ramp_s"]))
        self.cycles = m["cycles"]
        self.end_time = Fraction(str(s["end_time_s"]))

        self.validate()

        self.down = self.stroke / self.down_speed + self.tau
        self.up = self.stroke / self.up_speed + self.tau
        self.period = self.down + self.up
        self.motion_end = self.period * self.cycles

        if self.motion_end > self.end_time:
            raise ValueError(
                "Motion exceeds simulation end time: "
                f"{float(self.motion_end)} > "
                f"{float(self.end_time)}"
            )

        self.bounds = [
            float(self.period * i)
            for i in range(self.cycles + 1)
        ]

    def validate(self):

        if min(
            self.stroke,
            self.down_speed,
            self.up_speed,
            self.tau,
            self.end_time
        ) <= 0:
            raise ValueError("Motion parameters must be positive")

        if type(self.cycles) is not int or self.cycles < 1:
            raise ValueError("cycles must be a positive integer")

        if self.tau > self.stroke / max(
            self.down_speed, self.up_speed
        ):
            raise ValueError(
                "Ramp time is too long for stroke and speed"
            )

        m = self.settings["motion"]

        if m["initial_position"] != "top":
            raise ValueError("Only top start is supported")

        if m["profile"] != "quintic_smoothstep":
            raise ValueError("Unsupported motion profile")

    @staticmethod
    def ramp(u):
        return min(1.0, max(
            0.0, 10*u**3 - 15*u**4 + 6*u**5
        ))

    @staticmethod
    def integ(u):
        return 2.5*u**4 - 3*u**5 + u**6

    def segment(self, t, speed):

        V = float(speed)
        S = float(self.stroke)
        tau = float(self.tau)
        L = S / V + tau

        if t <= 0:
            return 0.0, 0.0, 0.0

        if t >= L:
            return S, 0.0, 0.0

        if t < tau:
            u = t / tau
            return (
                V*tau*self.integ(u),
                V*self.ramp(u),
                V/tau*30*u*u*(1-u)**2
            )

        if t <= L - tau:
            return V*(t-tau/2), V, 0.0

        u = (L-t)/tau

        return (
            S-V*tau*self.integ(u),
            V*self.ramp(u),
            -V/tau*30*u*u*(1-u)**2
        )

    def motion(self, t):

        t = float(t)
        T = float(self.period)
        down = float(self.down)
        end = float(self.motion_end)

        phase = min(
            self.cycles*2*math.pi,
            max(0.0, t/T*2*math.pi)
        )

        if t <= 0 or t >= end:
            return 0.0, 0.0, 0.0, phase, 0.0, 0.0

        z = t - T*int(t/T)

        if z < down:
            d, v, a = self.segment(z, self.down_speed)
            y, v, a = -d, -v, -a
        else:
            d, v, a = self.segment(
                z-down, self.up_speed
            )
            y = -float(self.stroke) + d

        return y, v, a, phase, 0.0, 0.0

    def cycle(self, t):

        t = float(t)

        if t >= float(self.motion_end):
            return 0

        return min(
            self.cycles,
            max(1, sum(t >= b for b in self.bounds))
        )

    def summary(self):

        return {
            "stroke_m": float(self.stroke),
            "down_speed_mps": float(self.down_speed),
            "up_speed_mps": float(self.up_speed),
            "ramp_s": float(self.tau),
            "down_duration_s": float(self.down),
            "up_duration_s": float(self.up),
            "period_s": float(self.period),
            "cycles": self.cycles,
            "motion_end_s": float(self.motion_end),
            "simulation_end_s": float(self.end_time),
            "post_motion_s": float(
                self.end_time - self.motion_end
            ),
            "max_down_acceleration_mps2": float(
                Fraction(15, 8)*self.down_speed/self.tau
            ),
            "max_up_acceleration_mps2": float(
                Fraction(15, 8)*self.up_speed/self.tau
            ),
            "cycle_boundaries_s": self.bounds
        }


if __name__ == "__main__":
    try:
        model = MotionLaw()
        print(json.dumps(model.summary(), indent=2))
        print("MOTION LAW: OK")

    except Exception:
        error = traceback.format_exc()
        print(error, file=sys.stderr)

        with open(
            ROOT / "log.motion_law.error",
            "a",
            encoding="utf-8"
        ) as f:
            f.write(error + "\n")

        sys.exit(1)

