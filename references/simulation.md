# Run firmware without a board

`scripts/zsim` in this skill builds and runs an app in a Linux container. Nothing in the app changes. It needs Docker and the Zephyr
workspace, and `--arm` also needs the Zephyr SDK on this computer. Do not install QEMU.
`zsim --help` and `zsim run --help` list every option.

| Question | Use | Why |
|---|---|---|
| Is one plain C file right, with no Zephyr calls? | The project's own host test if it has one, with `cc -fsanitize=address,undefined` | About a second |
| Does the app or a module work, with threads, sockets, MQTT, TLS? | `zsim run APP` | Stops at a memory error with file and line. About 3 s after an edit |
| Do the test suites pass? | `zsim test FOLDER` | Twister. The folder has a `tests.yaml` |
| Does it hold with 32-bit pointers, the real Arm compiler, and enough stack? | `zsim run APP --arm` | Cortex-M33 in QEMU, the same core as STM32H5, U5 and L5 |
| Pins, SPI, I2C, radio, modem, clocks, DMA, flash timing, power, watchdog reset, real speed | The real board | Neither simulator has this hardware |

Work on native_sim, run `--arm` before calling a change done, then use the board. A pass in simulation is not a hardware result. Say which one was run.

## MQTT and TLS

```sh
zsim run APP --broker --ca ca.crt --cert broker.crt --key broker.key --send 3:some/topic=hello --drop 5:3 --seconds 15
```

`--broker` answers at the app's own `CONFIG_NET_CONFIG_PEER_IPV4_ADDR`, on 1883 plain and 8883 with TLS, and prints every message. `--send` publishes at a
time, and `hex:` sends bytes. `--drop 5:3` stops the broker at 5 s for 3 s, to see the app reconnect. `--freeze 3` with it
leaves the connection open but silent from 3 s, like a dead cellular link, so anything sent then is lost. The broker certificate must be signed by the CA built into
the app, name that address, and use SHA-256. macOS's own `/usr/bin/openssl` signs with SHA-1 unless given `-sha256`, and the app then rejects it.

The container has no network, so a wrong setting cannot reach a live server. `--net` lifts that. Ask the user first if the app could reach a production system.

Status 0 only means that nothing crashed. An app that never connects also ends with 0. To make a check, have a small script run `zsim`, look for the lines that must
and must not appear, and fail otherwise. Then break the firmware on purpose in a copy and see the check fail.

## An app that needs hardware

It will not build or will stop at the missing chip. Do not stub the drivers inside the app. Make a small test app in the same repository that compiles the real
source files and replaces only the hardware edge, for example a `main.c` that posts a made-up radio packet and accepts a transmit request. For logic, use a Ztest
suite with `platform_allow: native_sim/native/64`.

## Limits

- `native_sim` alone is 32-bit and does not build on an Apple chip. The guides use that name. `zsim` always uses `native_sim/native/64`.
- Stack figures from native_sim mean nothing. Read them from `--arm`, and confirm on the board.
- Time does not pass while code runs on native_sim, so it cannot show slow code or a missed deadline.
- The clock in `--arm` can run a quarter slower than real time, so leave wide gaps between `--send` and `--drop` times and what the app does.
- Random numbers are not secure in either mode.
- The first build of an app takes about a minute, and so does a changed setting. The container image takes a few minutes once per Zephyr version.
- `zsim` keeps its builds apart from the project's. Never flash one.
