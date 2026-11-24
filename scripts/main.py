from fairsample.config import load_config, validate_config, run
from fairsample.io import make_frame_from_aoi


def progress_callback(progress):
    print(progress)


def run_from_config():
    cfg = load_config("./data/kigali.yaml")
    notes = validate_config(cfg)                # warnings; no side effects
    result = run(cfg, stage="run", log=progress_callback)
    return result


def run_step_wise():
    path = ""
    make_frame_from_aoi(path, ctx=None, layer=None, mask=None)


if __name__ == "__main__":
    run_from_config()
