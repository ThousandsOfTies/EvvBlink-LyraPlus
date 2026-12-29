# EvvBlink-LyraPlus

An Embedded Workbench Product for Luckfox Lyra Plus running Buildroot.
The LED changes state every 500 ms. Pressing the button switches between
500 ms and 125 ms.
Aligned to the [EvvKoyori-M5StickS3](../EvvKoyori-M5StickS3/README.md) layout (`build.py`, `simulate.py`, `simulation/server.py`, full `start`/`status`/`logs`/`stop` hooks). See [BUILD.md](BUILD.md).

| Component | Source |
| --- | --- |
| Application | [evv-app-blink](https://github.com/ThousandsOfTies/evv-app-blink), pinned in `repos/app/` |
| Board | Existing `evv-board-lyra-plus` repository, pinned in `repos/board/` |
| Product | `main`, with component paths and board profile in `product.json`, wiring in `hardware/connections.csv` |

The application is pinned to the same commit as the ESP32 and RP2350-PLUS
Products. The build reads the board's `buildroot-spinand` profile to map the
physical header pins in the Product wiring CSV to Linux GPIO line offsets.
The App headers define Blink behavior and interval log messages. This Product's
`src/main.cpp` implements the Linux entry point, selects the GPIO chip from
`.evv/pins.h`, and passes the active-low button's pressed state to the App.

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
The executable uses the GPIO chip selected in `product.json` at build time.

## Embedded Workbench · Linux GPIO simulation

Run on Linux or WSL with Embedded Workbench, Python 3.11+, g++ and Linux GPIO v2 headers.
The simulation links the Product's `src/main.cpp` and pinned Blink application with
a Linux host implementation of `board_io.h`. It uses the Product wiring and does
not require the target SDK. The host executable is separate from the target firmware.
It is a functional test of the application, not CPU or peripheral timing emulation.

```sh
git submodule update --init --recursive
evv product validate
evv sim list
evv sim build
```

On a dedicated Linux guest with gpio-sim, configfs and aiohttp, run the following
with permission to create virtual GPIO devices. Use one simulation at a time.
Open [WebPanel](http://127.0.0.1:8812/) while running.

```sh
evv sim start
evv sim status
evv sim test
evv sim logs
evv sim stop
```

The test checks LED transitions at 500 and 125 ms, including a held button.
The simulation binary and wiring are under `.evv/simulation/`. For the physical
target use `evv product build` with the prerequisites above.
