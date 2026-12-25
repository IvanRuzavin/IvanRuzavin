<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/header_light.svg">
  <img src="assets/header_dark.svg" width="100%" alt="Ivan Ruzavin — Embedded Software Engineer @ MikroE">
</picture>

<a href="https://www.linkedin.com/in/ivan-ruzavin-825b20251/"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"></a>&nbsp;
<a href="mailto:ivan.ruzavin98@gmail.com"><img src="https://img.shields.io/badge/Email-1F2328?style=for-the-badge&logo=gmail&logoColor=CCEF00" alt="Email"></a>&nbsp;
<a href="https://www.mikroe.com"><img src="https://img.shields.io/badge/MikroE-1F2328?style=for-the-badge&logoColor=white" alt="MikroE"></a>&nbsp;
<a href="https://www.codewars.com/users/ladrian"><img src="https://img.shields.io/badge/Codewars-B1361E?style=for-the-badge&logo=codewars&logoColor=white" alt="Codewars"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider_light.svg">
  <img src="assets/divider_dark.svg" width="100%" alt="">
</picture>

</div>

## 🚀 About Me

I bring up microcontrollers. Lots of them, from lots of vendors, behind **one SDK**.

At [MikroE](https://www.mikroe.com) I work on [mikroSDK](https://github.com/MikroElektronika/mikrosdk_v2) and the [CORE packages](https://github.com/MikroElektronika/core_packages): the startup code, linker scripts, system libraries, clock setup and CMake toolchains that every NECTO Studio project builds on first. When a new vendor or MCU family joins the lineup, it usually passes through my hands, from the hardware database to a blinking LED and a working UART.

- 🧩 **Multi-vendor bring-up:** Arm Cortex-M (M0 → M85), RISC-V, PIC/dsPIC/PIC32, AVR, Renesas RX and RL78
- 🏗️ **SDK infrastructure:** portable HALs, code generated from a hardware database, CI pipelines that build and release thousands of MCU packages
- 🔌 **Drivers & middleware:** TinyUSB, CycloneTCP Ethernet, multi-architecture CAN, DMA
- 🦀 **Side quests:** an embedded Rust SDK and a VS Code environment for C/Rust on MikroE hardware, Click boards on Zephyr, and gadgets for home that talk to each other

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/orbit_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/orbit_light.svg">
  <img src="assets/orbit_dark.svg" width="100%" alt="MCU planet: the architectures and vendors I work with">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/numbers_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/numbers_light.svg">
  <img src="assets/numbers_dark.svg" width="100%" alt="22 vendors, 8 architectures, 13.3k MCUs, 3.5k+ commits">
</picture>

<sub>Vendor, architecture and MCU numbers are generated weekly from <a href="https://github.com/MikroElektronika/core_packages">core_packages</a>.</sub>

</div>

<details>
<summary><b>🔍 Vendor & MCU family details</b></summary>
<br>

<table align="center">
<tr><th>Vendor</th><th>Families</th></tr>
<tr><td align="center"><img src="vendors/stm32.png" width="120"></td><td><b>STMicroelectronics</b><br>Low-performance: STM32F0x, STM32F1x, STM32F3x, STM32L0x, STM32L1x, STM32C0x<br>High-performance: STM32F4x, STM32F7x, STM32L4x, STM32L5x, STM32H5x, STM32H7x, STM32U5x<br>Ultra-low-power and wireless: STM32U0x, STM32U3x, STM32WLx</td></tr>
<tr><td align="center"><img src="vendors/renesas.png" width="120"></td><td><b>Renesas Electronics</b><br>RA low-performance: RA0E2, RA0L1, RA2E3, RA2L2, RA2T1, RA4C1, RA4L1, RA4M1, RA4M3, RA6M3<br>RA high-performance: RA6B1, RA6M5, RA8D1, RA8D2, RA8E1, RA8E2, RA8M1, RA8M2, RA8P1, RA8T1, RA8T2<br>Also: RX family, RL78 family</td></tr>
<tr><td align="center"><img src="vendors/microchip.png" width="90"></td><td><b>Microchip</b><br>dsPIC30, PIC24, dsPIC33, PIC18, AVR, ATMEGA, ATSAM, PIC32MX, PIC32MZ, PIC32C, PIC32CX (dual-core)</td></tr>
<tr><td align="center"><img src="vendors/nxp.png" width="120"></td><td><b>NXP</b><br>MK1x–MK8x, MKV, MKL, MKE, MKW, K32L, MCX A, MCX C and LPC families</td></tr>
<tr><td align="center"><img src="vendors/gd32vf103.png" width="70"></td><td><b>GigaDevice</b><br>GD32A1, GD32A4, GD32A5, GD32C1, GD32C2, GD32E1, GD32E2, GD32E5, GD32F1, GD32F2, GD32F3, GD32F4, GD32F5<br>GD32EPRT, GD32G5, GD32H7, GD32L2, GD32M5, GD32VF, GD32VW, GD32W5</td></tr>
<tr><td align="center"><img src="vendors/toshiba.png" width="120"></td><td><b>Toshiba</b><br>TMPM0, TMPM3, TMPM4</td></tr>
<tr><td align="center"><img src="vendors/infineon.png" width="120"></td><td><b>Infineon</b><br>PSoC 4, FM0, FM3, FM4, XMC1, XMC4</td></tr>
<tr><td align="center"><img src="vendors/nuvoton.png" width="120"></td><td><b>Nuvoton</b><br>M02x, M04x, M05x, M09x, M2x, M4x, M5x (Cortex-M55), MINI, Nano, NUC</td></tr>
<tr><td align="center"><img src="vendors/ti.png" width="70"></td><td><b>Texas Instruments</b><br>TM4C123x, TM4C129x, MSPM0Lx, MSPM0Cx, MSPM0Gx, MSP432</td></tr>
<tr><td align="center"><img src="vendors/adi.png" width="120"></td><td><b>Analog Devices</b><br>MAX32690</td></tr>
<tr><td align="center"><b>Silicon Labs</b></td><td>EFM32 (Gecko series), EFR32 BG/FG/MG/SG/ZG, SiMG301 / SiBG301, BGM / MGM / FGM / ZGM / WGM modules</td></tr>
<tr><td align="center"><b>Holtek</b></td><td>HT32F0–F7, HT32L5–L6, HT50F/L</td></tr>
<tr><td align="center"><b>Artery</b></td><td>AT32F4xx, AT32F6xx, AT32F0/L0, AT32A4, AT32M4, AT32WB</td></tr>
<tr><td align="center"><b>ABOV</b></td><td>A31C/G/L/M/R/S/T, A33G/M, A34G/L/M, AC30M, AC33M</td></tr>
<tr><td align="center"><b>MindMotion</b></td><td>MM32F, MM32G, MM32L, MM32P, MM32W, MM32SPIN</td></tr>
<tr><td align="center"><b>Geehy</b></td><td>APM32F0/F1/F4, APM32E, APM32A, APM32M, APM32S, G32F, G32M</td></tr>
<tr><td align="center"><b>HDSC</b></td><td>HC32F0–F4, HC32L0–L1, HC32M1</td></tr>
<tr><td align="center"><b>CMSemicon</b></td><td>CMS32C/F/L/M, BAT32A/G/W</td></tr>
<tr><td align="center"><b>Sonix</b></td><td>SN32F1, SN32F2, SN32F7, SN32F8</td></tr>
<tr><td align="center"><b>Nordic</b></td><td>nRF51, nRF52, nRF53, nRF54L, nRF91</td></tr>
<tr><td align="center"><b>Espressif</b></td><td>RISC-V: ESP32-C3, C5, C6, C61, H2, P4, ESP8684/8685</td></tr>
<tr><td align="center"><b>HPMicro</b></td><td>RISC-V: HPM5301</td></tr>
</table>

</details>

## 🛠️ Skills

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/pinout_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/pinout_light.svg">
  <img src="assets/pinout_dark.svg" width="100%" alt="Skills drawn as an MCU pinout: peripherals on the left, platform and tooling on the right">
</picture>
</div>

<details>
<summary><b>🧰 Toolbox: cores, compilers, debuggers, languages</b></summary>
<br>

<table align="center">
<tr><th colspan="2">Cores / Architectures</th></tr>
<tr><td align="center"><img src="cortexes/Cortex-M-logo.png" width="120"></td><td><b>ARM Cortex</b><br>M0, M0+, M1, M23, M3, M33, M4, M55, M7, M85</td></tr>
<tr><td align="center"><img src="cortexes/riscv-gnu.png" width="90"></td><td><b>RISC-V</b><br>GD32VF, ESP32-C/H/P, HPM5300</td></tr>
<tr><td align="center"><img src="cortexes/pic.png" width="90"></td><td><b>PIC</b><br>PIC18, PIC24, dsPIC, PIC32</td></tr>
<tr><td align="center"><b>Renesas</b></td><td>RX, RL78</td></tr>
</table>

<table align="center">
<tr><th colspan="2">Compilers</th></tr>
<tr><td align="center"><img src="compilers/gcc_arm.png" width="90"></td><td>GCC for ARM</td></tr>
<tr><td align="center"><img src="compilers/clang.png" width="100"></td><td>Clang/LLVM (incl. RL78)</td></tr>
<tr><td align="center"><img src="compilers/riscv-gnu.png" width="100"></td><td>GCC for RISC-V</td></tr>
<tr><td align="center"><img src="compilers/xc-compiler.png" width="100"></td><td>XC8 / XC16 / XC32</td></tr>
<tr><td align="center"><img src="compilers/mikroc_arm.png" width="90"></td><td>mikroC</td></tr>
<tr><td align="center"><img src="compilers/rl78.png" width="100"></td><td>Renesas RL78 / RX GCC</td></tr>
</table>

<table align="center">
<tr><th colspan="2">Programming / Debugging</th></tr>
<tr><td align="center"><img src="prog_tools/codegrip.png" width="120"></td><td>CODEGRIP</td></tr>
<tr><td align="center"><img src="prog_tools/mikroprog_stm32.png" width="90"></td><td>mikroProg</td></tr>
<tr><td align="center"><img src="prog_tools/segger-logo.png" width="120"></td><td>SEGGER J-Link</td></tr>
<tr><td align="center"><img src="prog_tools/mplab-icd-4.png" width="80"></td><td>MPLAB ICD / PICkit</td></tr>
<tr><td align="center"><img src="prog_tools/gdb_general.png" width="90"></td><td>GDB, ST-Link, Renesas E2, others</td></tr>
</table>

<table align="center">
<tr><th colspan="2">Languages</th></tr>
<tr><td align="center"><img src="languages/C.png" width="150"></td><td>Embedded C / C++</td></tr>
<tr><td align="center"><img src="languages/Python.png" width="90"></td><td>Python</td></tr>
<tr><td align="center"><img src="languages/Rust.png" width="90"></td><td>Rust</td></tr>
</table>

</details>

## 💻 A Typical Day

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/terminal_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/terminal_light.svg">
  <img src="assets/terminal_dark.svg" width="100%" alt="Terminal: build with CMake, flash with J-Link, read the UART log">
</picture>
</div>

## 🧭 Journey

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/timeline_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/timeline_light.svg">
  <img src="assets/timeline_dark.svg" width="100%" alt="Journey: mikroBUS peripherals → complex peripherals → system support in CORE packages → automations, CI, Rust, new architectures and vendors">
</picture>
</div>

## 📌 Featured Work

<div align="center">

<a href="https://github.com/MikroElektronika/mikrosdk_v2"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo_mikrosdk_dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/repo_mikrosdk_light.svg"><img src="assets/repo_mikrosdk_dark.svg" width="49%" alt="mikroSDK v2"></picture></a>
<a href="https://github.com/MikroElektronika/core_packages"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo_core_dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/repo_core_light.svg"><img src="assets/repo_core_dark.svg" width="49%" alt="CORE packages"></picture></a>
<a href="https://github.com/IvanRuzavin/SoVa_DigiFrame"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo_digiframe_dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/repo_digiframe_light.svg"><img src="assets/repo_digiframe_dark.svg" width="49%" alt="SoVa DigiFrame"></picture></a>
<a href="https://github.com/IvanRuzavin/VoiceCommander"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo_voice_dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/repo_voice_light.svg"><img src="assets/repo_voice_dark.svg" width="49%" alt="VoiceCommander"></picture></a>
<a href="https://github.com/IvanRuzavin/Clickable_Zephyr"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo_zephyr_dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/repo_zephyr_light.svg"><img src="assets/repo_zephyr_dark.svg" width="49%" alt="Clickable Zephyr"></picture></a>
<a href="https://github.com/IvanRuzavin/SoVa_Mobile_App"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo_sova_dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/repo_sova_light.svg"><img src="assets/repo_sova_dark.svg" width="49%" alt="SoVa App"></picture></a>
<a href="https://github.com/IvanRuzavin/Computer_Vision"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo_vision_dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/repo_vision_light.svg"><img src="assets/repo_vision_dark.svg" width="49%" alt="Computer Vision"></picture></a>
<a href="https://github.com/IvanRuzavin/Computer_Graphics"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo_graphics_dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/repo_graphics_light.svg"><img src="assets/repo_graphics_dark.svg" width="49%" alt="Computer Graphics"></picture></a>

</div>

## 📊 Activity

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/activity_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/activity_light.svg">
  <img src="assets/activity_dark.svg" width="100%" alt="Contributions over the last year, with current and longest streak">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/IvanRuzavin/IvanRuzavin/output/snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/IvanRuzavin/IvanRuzavin/output/snake.svg">
  <img src="https://raw.githubusercontent.com/IvanRuzavin/IvanRuzavin/output/snake-dark.svg" width="100%" alt="Contribution snake">
</picture>

<img src="https://www.codewars.com/users/ladrian/badges/large?logo=false" alt="Codewars">

</div>

## ⚡ Off the Bench

🎵 Professional singer &nbsp;·&nbsp; 🥊 Boxing enthusiast &nbsp;·&nbsp; 🍺 Beer lover &nbsp;·&nbsp; 🌍 Travel addict

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider_dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider_light.svg">
  <img src="assets/divider_dark.svg" width="100%" alt="">
</picture>

<img src="https://komarev.com/ghpvc/?username=IvanRuzavin&style=for-the-badge&color=9BC400&label=PROFILE+VIEWS" alt="Profile views">

</div>
