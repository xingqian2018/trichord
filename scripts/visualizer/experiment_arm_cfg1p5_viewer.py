from __future__ import annotations

import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).with_name("qimagebench_s3_viewer.py")), init_globals={"VIEW_MODE": "experiment_arm", "ARM_CFG": "1.5"}, run_name="__main__")
