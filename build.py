"""Build the Blink Product for the selected Luckfox Lyra Plus board profile."""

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

    generated = ROOT / ".evv"
    generated.mkdir(exist_ok=True)
    (generated / "pins.h").write_text(f"""#pragma once
namespace pins {{
constexpr int button = {button};
constexpr int led = {led};
constexpr char gpiochip[] = {json.dumps(gpio["device"])};
}}
""", encoding="utf-8", newline="\n")
    subprocess.run([
        os.environ.get("CXX", "arm-linux-gnueabihf-g++"),
        "-std=c++17", "-Os", "-pthread", "-static",
        "-I", str(board), "-I", str(app / "include"), "-I", str(generated),
        str(board / "linux.cpp"), str(app / "platform/blink_product.cpp"),
        "-o", str(generated / "blink"),
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Build failed: {error}") from error
