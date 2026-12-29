"""Build the Blink Product for the selected Luckfox Lyra Plus board profile."""

import argparse
import json
import os
from pathlib import Path
import subprocess

from embedded_workbench.wiring import connected_endpoint, read_connections

ROOT = Path(__file__).resolve().parent


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def gpio_line(wires, part, terminal, signal, lines_by_pin):
    peer = connected_endpoint(wires, (part, terminal), signal)
    if peer is None or peer[0] != "board":
        return -1
    if peer[1] not in lines_by_pin:
        raise ValueError(f"Header pin {peer[1]} is not listed for GPIO in the board profile")
    return lines_by_pin[peer[1]]


def check_lines(button, led):
    if min(button, led) < 0 or button == led:
        raise ValueError("Button and LED require distinct GPIO lines")
    if not (ROOT / "repos/tools/targets/linux-device/runtime/web-bridge/bridge.py").is_file():
        raise ValueError("Initialize repos/tools with git submodule update --init --recursive")


def simulation(button, led):
    import csv
    import hashlib
    import tempfile

    out = ROOT / ".evv/simulation"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as temporary:
        stage = Path(temporary)
        (stage / "pins.h").write_text(
            f"#pragma once\nnamespace pins {{ constexpr int button={button}, led={led}; "
            'constexpr char gpiochip[]="simulation-only"; }\n', encoding="ascii")
        subprocess.run([
            os.environ.get("HOST_CXX", "g++"), "-std=c++17", "-O2", "-pthread",
            "-Wall", "-Wextra", "-Werror", "-Irepos/app/include", "-Irepos/board",
            "-I", str(stage), "src/main.cpp", "simulation/gpio.cpp",
            "-o", str(stage / "blink")
        ], cwd=ROOT, check=True)
        with (stage / "gpio.csv").open("w", newline="", encoding="ascii") as file:
            rows = csv.writer(file)
            rows.writerow(["name", "chip", "line", "direction", "role", "active", "pull"])
            rows.writerow(["button", "evv-sim", button, "input", "button", "low", "pull-up"])
            rows.writerow(["led", "evv-sim", led, "output", "led", "high", ""])
        hashes = [hashlib.sha256((stage / f).read_bytes()).hexdigest() + "  " + f
                  for f in ("blink", "gpio.csv")]
        (stage / "SHA256SUMS").write_text("\n".join(hashes) + "\n", encoding="ascii")
        for filename in ("blink", "gpio.csv", "SHA256SUMS"):
            (stage / filename).replace(out / filename)
    print(out)


def main():
    manifest = read_json(ROOT / "product.json")
    app = ROOT / manifest["components"]["application"]
    board = ROOT / manifest["components"]["board"]
    definition = read_json(board / "board.json")
    profile = read_json(board / definition["profiles"][manifest["board_profile"]])
    device = manifest["hardware"]["gpio_device"]
    gpio = next((item for item in profile["gpio"] if item["device"] == device), None)
    if gpio is None:
        raise ValueError(f"GPIO device {device} is not in the board profile")
    if (profile["architecture"], profile["abi"]) != ("armv7l", "gnueabihf"):
        raise ValueError("Select the Lyra Plus ARMv7 hard-float board profile")

    wires = read_connections(ROOT / manifest["hardware"]["connections"],
                             {"board", "button", "led", "r1"})
    lines_by_pin = {str(pin): int(line) for line, pin in gpio["line_pins"].items()}
    button = gpio_line(wires, "button", "1.l", "button", lines_by_pin)
    led = gpio_line(wires, "r1", "2", "led", lines_by_pin)

    check_lines(button, led)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="build", choices=("build", "prepare", "validate", "simulation"))
    action = parser.parse_args().action
    if action == "validate":
        print(f"{device}: button={button}, led={led}")
        return
    if action == "simulation":
        return simulation(button, led)
    generated = ROOT / ".evv"
    generated.mkdir(exist_ok=True)
    pins_content = f"""#pragma once
namespace pins {{
constexpr int button = {button};
constexpr int led = {led};
constexpr char gpiochip[] = {json.dumps(gpio["device"])};
}}
"""
    pins_path = generated / "pins.h"
    if not pins_path.exists() or pins_path.read_text(encoding="utf-8") != pins_content:
        pins_path.write_text(pins_content, encoding="utf-8", newline="\n")
    if action == "prepare":
        print(f"{device}: button={button}, led={led}")
        return
    subprocess.run([
        os.environ.get("CXX", "arm-linux-gnueabihf-g++"),
        "-std=c++17", "-Os", "-pthread", "-static",
        "-I", str(board), "-I", str(app / "include"), "-I", str(generated),
        str(board / "linux.cpp"), "src/main.cpp",
        "-o", str(generated / "blink"),
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Build failed: {error}") from error
