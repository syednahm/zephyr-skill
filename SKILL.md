---
name: zephyr
description: Zephyr RTOS reference and how-to for any project, covering devicetree and bindings, west, Kconfig, CMake and sysbuild, custom boards, drivers, kernel, Zbus, state machines, networking, MQTT, BLE, USB, CAN, storage, power, Ztest, Twister, simulation, debugging, MCUboot, signing and over-the-air updates. Includes zsim, which runs and tests firmware on this computer without a board, with an MQTT broker. Use for any Zephyr firmware question, design, change, test or review. If the repository has its own Zephyr skill, read that too, and it wins.
---

# Zephyr

The guides are an unmodified clone of [zephyr-agent-skills](https://github.com/beriberikix/zephyr-agent-skills) (Apache 2.0) at
`~/Developer/zephyr-agent-skills`. If that folder is missing, clone it there and check out `ed63cdf`, the version the corrections
were checked against. Use the guides to find the right subsystem and terms, not as proof. The Zephyr source and its samples decide.

1. Read the project's own Zephyr skill, `west.yml` and docs first. They win over these guides.
2. Pick the one or two topics that match, and read `~/Developer/zephyr-agent-skills/skills/TOPIC/SKILL.md`, then only the reference it points to.
3. Read that topic's rows in [corrections](references/corrections.md) first. Some of the guides' advice is wrong, and following it can stop a watchdog or make
   an update unrecoverable. Then check names against the project's Zephyr, as below.
4. After changing firmware, run it without a board where that can show something. See [simulation](references/simulation.md).

Do not use or install `zephyr-cli`, which the clone's own entry page asks for. Nothing needs to be copied into the project.

| Task | TOPIC |
|---|---|
| Workspace, west, Kconfig, CMake, sysbuild | `build-system` |
| Overlays, bindings, pins | `devicetree` |
| New custom board | `board-bringup` |
| GPIO, sensors, pin control | `hardware-io` |
| C patterns, locking, error handling | `zephyr-foundations` |
| Threads, logging, shell | `kernel-basics` |
| Zbus, state machines, work queues, settings | `kernel-services` |
| IP, MQTT, CoAP, LwM2M | `connectivity-ip` |
| LoRaWAN basics, OpenThread, Matter, Golioth | `iot-protocols` |
| Bluetooth | `connectivity-ble` |
| USB, CAN | `connectivity-usb-can` |
| Modbus, CANopen | `industrial` |
| Flash partitions, saved data | `storage` |
| Sleep, power, speed | `power-performance` |
| Ztest, Twister, tracing, stack use | `testing-debugging` |
| Running on a computer without a board | [simulation](references/simulation.md), not the guide's `native-sim` |
| MCUboot, signing, update, rollback, crypto | `security-updates` |
| Watchdog, faults, displays, audio | `specialized` |
| Several cores, loadable extensions | `multicore` |
| Out-of-tree modules and drivers | `zephyr-module` |

## Check names first

The guides were written around Zephyr 3.7. Before using a setting, header or function from them, find it in the project's checkout (`$Z`):

```sh
grep -rnE 'config NAME$' $Z --include='Kconfig*'      # a setting, without CONFIG_
grep -rnw NAME $Z/include $Z/subsys                    # a function or header
```

If it is missing or marked deprecated, use what that version's own docs and samples use. Do not guess a replacement.
