"""Local Linux gpio-sim WebPanel server for EvvBlink-LyraPlus."""
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / ".evv/simulation"
PORT = int(os.getenv("EVV_PANEL_PORT", "8812"))


def verify():
    hashes = [hashlib.sha256((OUTPUT / f).read_bytes()).hexdigest() + "  " + f
              for f in ("blink", "gpio.csv")]
    if (OUTPUT / "SHA256SUMS").read_text(encoding="ascii").splitlines() != hashes:
        raise ValueError("Rebuild with evv sim build")
    return hashes[0]


def run():
    if sys.platform != "linux":
        raise SystemExit("Local gpio-sim simulation requires Linux or WSL root.")
    from embedded_workbench.linux_sim import local_devices
    manifest = json.loads((ROOT / "product.json").read_text(encoding="utf-8"))
    runtime = ROOT / manifest["components"]["tools"] / "targets/linux-device/runtime"
    print(verify(), flush=True)
    with local_devices(runtime=runtime, hardware=OUTPUT, binaries=OUTPUT, port=PORT) as sim:
        sim.start_bridge(ROOT / "panel")
        sim.launch([str(OUTPUT / "blink")], env={"EVV_SIM_CHIP": str(sim.chip)})
        sim.wait()


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        pass
    except (OSError, KeyError, ValueError, RuntimeError) as error:
        raise SystemExit(f"Blink simulation: {error}")
