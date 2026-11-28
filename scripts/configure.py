
import argparse
import json
import shutil
import sys
import traceback
from pathlib import Path
from datetime import datetime
from uuid import uuid4

from motion_law import MotionLaw

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "baseline"
RUNS = ROOT / "runs"


def make_dynamic_mesh(model):

    S = float(model.stroke)
    VD = float(model.down_speed)
    VU = float(model.up_speed)
    TAU = float(model.tau)
    DOWN = float(model.down)
    PERIOD = float(model.period)
    END = float(model.motion_end)

    return f"""
FoamFile
{{
    version 2.0;
    format ascii;
    class dictionary;
    object dynamicMeshDict;
}}

dynamicFvMesh dynamicOversetFvMesh;

solver multiSolidBodyMotionSolver;

multiSolidBodyMotionSolverCoeffs
{{
    movingZone1
    {{
        solidBodyMotionFunction oscillatingLinearMotion;

        oscillatingLinearMotionCoeffs
        {{
            amplitude (0 0 0);
            omega 0;

            verticalShift
            {{
                type coded;
                name openWaveMotion;

                code
                #{{
                    const scalar S = {S:.17g};
                    const scalar VD = {VD:.17g};
                    const scalar VU = {VU:.17g};
                    const scalar tau = {TAU:.17g};
                    const scalar down = {DOWN:.17g};
                    const scalar period = {PERIOD:.17g};
                    const scalar stop = {END:.17g};

                    if (x <= 0 || x >= stop)
                        return vector::zero;

                    const scalar t =
                        x - period*label(x/period);

                    const bool descending = t < down;
                    const scalar V = descending ? VD : VU;
                    const scalar z = descending ? t : t-down;
                    const scalar L = S/V + tau;

                    scalar d;

                    if (z <= 0)
                    {{
                        d = 0;
                    }}
                    else if (z >= L)
                    {{
                        d = S;
                    }}
                    else if (z < tau)
                    {{
                        const scalar u = z/tau;

                        d = V*tau*(
                            2.5*pow4(u)
                            - 3*pow(u,5)
                            + pow(u,6)
                        );
                    }}
                    else if (z <= L-tau)
                    {{
                        d = V*(z-tau/2);
                    }}
                    else
                    {{
                        const scalar u = (L-z)/tau;

                        d = S-V*tau*(
                            2.5*pow4(u)
                            - 3*pow(u,5)
                            + pow(u,6)
                        );
                    }}

                    return vector(
                        0,
                        descending ? -d : -S+d,
                        0
                    );
                #}};
            }}
        }}
    }}
}}
""".lstrip()


def configure():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--settings",
        type=Path,
        default=ROOT / "settings.json"
    )

    args = parser.parse_args()

    model = MotionLaw(args.settings)

    reference = MotionLaw(ROOT / "settings.json")

    if model.settings["geometry"] != reference.settings["geometry"]:
        raise ValueError("Geometry changes are not supported")

    if model.settings["simulation"] != reference.settings["simulation"]:
        raise ValueError("Simulation changes are not supported")

    if model.settings["analysis"] != reference.settings["analysis"]:
        raise ValueError("Analysis changes are not supported")

    if model.stroke != 4:
        raise ValueError("Baseline stroke must be 4 m")

    if model.cycles != 5:
        raise ValueError("Baseline requires five cycles")

    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")

    name = (
        f"D{float(model.down_speed):g}"
        f"_U{float(model.up_speed):g}"
        f"_R{float(model.tau):g}"
        f"_{stamp}_{uuid4().hex[:6]}"
    )

    case = RUNS / name

    RUNS.mkdir(exist_ok=True)

    required = [
        "0",
        "constant",
        "system",
        "sphereWave.foam"
    ]

    for item in required:
        if not (BASELINE / item).exists():
            raise FileNotFoundError(BASELINE / item)

    reserve = model.settings["execution"]["disk_reserve_gib"]

    free = shutil.disk_usage(ROOT).free / 1024**3

    if free < reserve:
        raise RuntimeError(
            f"Insufficient disk space: "
            f"{free:.2f} GiB available, "
            f"{reserve} GiB required"
        )

    print(f"Creating case: {case}", flush=True)

    case.mkdir(exist_ok=False)

    for item in required:

        src = BASELINE / item
        dst = case / item

        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)

    target = case / "constant" / "dynamicMeshDict"

    target.write_text(
        make_dynamic_mesh(model),
        encoding="utf-8"
    )

    (case / "settings.json").write_text(
        json.dumps(model.settings, indent=2),
        encoding="utf-8"
    )

    (case / "motion_summary.json").write_text(
        json.dumps(model.summary(), indent=2),
        encoding="utf-8"
    )

    print(json.dumps(model.summary(), indent=2))
    print(f"Free disk: {free:.2f} GiB")
    print(f"CASE: {case}")
    print("CONFIGURE: OK")


if __name__ == "__main__":

    try:
        configure()

    except Exception:
        error = traceback.format_exc()

        print(error, file=sys.stderr)

        with open(
            ROOT / "log.configure.error",
            "a",
            encoding="utf-8"
        ) as f:
            f.write(datetime.now().isoformat() + "\n")
            f.write(error + "\n")

        sys.exit(1)

