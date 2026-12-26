#!/usr/bin/env bash
# PR #436 only. Operate on the runner's disposable checkout, never on
# the release workflow's inputs. All four jobs start from separate checkouts.
set -euo pipefail
case "${1:?expected kernel or image}" in
    kernel)
        test -s packages/kernel/patches/7.4/tb322fc/series
        # build.sh sources BASE.env even when KERNEL_VERSION is set.
        printf '\nVERSION=7.4\n' >> packages/kernel/BASE.env
        ;;
    image)
        python3 - <<'PY'
import json
from pathlib import Path

config = Path("build_files/edl-devices.json")
devices = json.loads(config.read_text())
profile = devices["profiles"]["TB322FC"]
if profile["dtb"] != "qcom/sm8750-lenovo-elden.dtb":
    raise SystemExit("Unexpected TB322FC device tree")
devices["profiles"] = {"TB322FC": profile}
config.write_text(json.dumps(devices, indent=2, ensure_ascii=False) + "\n")
Path("system_files/usr/lib/armada/supported-dtbs").write_text("sm8750-lenovo-elden\n")
PY
        test "$(python3 -B build_files/edl_device_config.py --config build_files/edl-devices.json --format models)" = TB322FC
        ;;
    *) exit 2 ;;
esac
