# EvvBlink-LyraPlus

An Embedded Workbench Product for Luckfox Lyra Plus running Buildroot.
The LED changes state every 500 ms. Pressing the button switches between
500 ms and 125 ms.

| Component | Source |
| --- | --- |
| Application | This repository's `app` branch, pinned in `sources/app/` |
| Board | Existing `gar-board-lyra-plus` repository, pinned in `sources/board/` |
| Product | `main`, with component paths and board profile in `product.json`, wiring in `hardware/connections.csv` |

The application is pinned to the same commit as the ESP32 and RP2350-PLUS
Products. The Product's Linux entry point is in `platform/lyra_gpio.cpp`.
The build reads the board's `buildroot-spinand` profile to map the physical
header pins in the Product wiring CSV to Linux GPIO line offsets.

## Build and try it

Use Linux or WSL with Python 3.11+, the Embedded Workbench Python package,
and an ARMv7 hard-float C++ cross compiler. The default compiler is
`arm-linux-gnueabihf-g++`. Set `CXX` to use another compatible compiler.
Its Linux UAPI headers must include GPIO character-device API v2.

```sh
git clone --recurse-submodules https://github.com/ThousandsOfTies/EvvBlink-LyraPlus.git
cd EvvBlink-LyraPlus
python build.py
```

Connect the button between physical header pin 20 and GND. Connect pin 19
to the LED anode through a 330 Ω resistor, and the cathode to GND. The
selected board profile maps these pins to lines 2 and 3 of `gpiochip0`.

Transfer `.evv/blink` to the board and run it as a user with GPIO access.
On a compatible Linux simulation environment with gpio-sim lines 2 and 3,
run the application with `--gpiochip /dev/gpiochipN` to select its virtual chip.
