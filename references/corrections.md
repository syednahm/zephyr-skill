# Where the guides are wrong

Checked against Zephyr 4.5.0-rc3 and its MCUboot. The guides were written around 3.7. On another version, check again.

## Advice that would do harm

| Topic | The guide says | In fact |
|---|---|---|
| `security-updates` | `CONFIG_BOOT_UPGRADE_ONLY=y` prevents downgrades | It overwrites the old image, so **a bad update cannot roll back**. Downgrades are stopped by `CONFIG_MCUBOOT_DOWNGRADE_PREVENTION`, in MCUboot's own configuration. Keep a swap mode. Sysbuild's default is swap using offset |
| `security-updates` | Partition addresses and a scratch area, `imgtool --align 8` | Examples for another chip. Start from the board's own partitions. Swap using offset needs no scratch. Align is the flash's `write-block-size`, 16 on STM32H5. Sysbuild signs with the right value |
| `specialized` | `wdt_setup(dev, WDT_OPT_PAUSE_IN_SLEEP)`, result ignored | The STM32 independent watchdog returns `-ENOTSUP`, so **the watchdog never starts**. Check every return value, and pass only options the driver supports |
| `specialized` | Feed from the main loop | Feed only after each critical thread has reported in, as its last section says |
| `specialized` | Save fault details in `arch_system_halt()` | Override `k_sys_fatal_error_handler()`. Flash may not be usable in a fault. Prefer the coredump subsystem or retained RAM |
| `board-bringup` | `Kconfig.board` holding `bool` and `depends on`, and SoC symbols in the defconfig | The file is `Kconfig.<board>` and only selects the SoC. The defconfig has no SoC or board symbols. Copy the nearest board in `zephyr/boards` |
| `power-performance` | An app can add work in `pm_state_set()` | The SoC code owns that function. Use `pm_notifier_register()` |

## Names and signatures

| In the guides | In 4.5 |
|---|---|
| `zephyr/storage/nvs/nvs.h` | `zephyr/kvss/nvs.h`. `zephyr/fs/nvs.h` still works but is deprecated |
| `FIXED_PARTITION_OFFSET`, `_SIZE`, `_ID` | `PARTITION_OFFSET`, `_SIZE`, `_ID` |
| `compatible = "fixed-partitions"` on on-chip flash | `zephyr,mapped-partition` on each partition |
| `void` run function in `smf_state` | Returns `enum smf_state_result` |
| `void main(void)` | `int main(void)` |
| `native_sim` on an Apple chip | `native_sim/native/64`, see [simulation](simulation.md) |
| `zephyr/sys/spinlock.h` | `zephyr/spinlock.h` |
| `CONFIG_STACK_SENTINEL` always on | Arm boards use `CONFIG_HW_STACK_PROTECTION`, which catches an overflow at once. The sentinel cannot be combined with the MPU stack guard of older cores, and adds little on Cortex-M33 |
| `CONFIG_MP_NUM_CPUS` | `CONFIG_MP_MAX_NUM_CPUS` |
| `CONFIG_SHELL_BACKEND_UART` | `CONFIG_SHELL_BACKEND_SERIAL` |
| `CONFIG_CAN_STM32` | `CONFIG_CAN_STM32_BXCAN` or `CONFIG_CAN_STM32_FDCAN`, by chip |
| `CONFIG_NATIVE_UART_0_ON_STDINOUT` | `CONFIG_UART_NATIVE_PTY_0_ON_STDINOUT` |
| `CONFIG_SPEED_OPTIMIZED` | `CONFIG_SPEED_OPTIMIZATIONS` |
| `CONFIG_USB_DEVICE_STACK`, `usb_enable()` | Deprecated. New work uses `CONFIG_USB_DEVICE_STACK_NEXT` |
| `CONFIG_MCUMGR_IMG_DIRECT_UPLOAD` | `CONFIG_MCUMGR_GRP_IMG_DIRECT_UPLOAD` |
| `CONFIG_MODBUS_ETHERNET`, `CONFIG_MBEDTLS_ENABLE_ALL_256_CURVES`, `CONFIG_NET_ICMP`, `CONFIG_CANOPEN`, `CONFIG_LLEXT_STORAGE_FLASH` | Do not exist. Look the topic up |
