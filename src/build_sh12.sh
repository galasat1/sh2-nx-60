#!/bin/bash
# build_sh12.sh sh1|sh2|ca2 : va + build ban LSFG -> du_an\sh12_lsfg\{SilentHillPC,sh2-nx}.nro
export PYTHONUTF8=1 DEVKITPRO=/opt/devkitpro DEVKITA64=/opt/devkitpro/devkitA64 PATH=/opt/devkitpro/devkitA64/bin:/opt/devkitpro/tools/bin:/opt/devkitpro/portlibs/switch/bin:$PATH
T=/mnt/c/port/tools/lsfg/ports/sh12; O=/mnt/c/port/du_an/sh12_lsfg; mkdir -p $O
sh2() {
  python3 /mnt/c/port/tools/sh2/va_sh2.py ~/sh2_fps/src && python3 $T/va_lsfg_sh12.py sh2 || { echo VA_LOI; return; }
  cd ~/sh2_fps/src
  cmake -DPKG_CONFIG_EXECUTABLE=$HOME/sh4_lsfg/pkgcfg -S . -B build/switch -G Ninja -DCMAKE_TOOLCHAIN_FILE=$DEVKITPRO/cmake/Switch.cmake -DCMAKE_BUILD_TYPE=Release > ~/sh2_fps/cfg.log 2>&1 || { tail -20 ~/sh2_fps/cfg.log; echo CONFIG_LOI; return; }
  cmake --build build/switch -j 7 > ~/sh2_fps/build.log 2>&1 && { cp build/switch/sh2-nx.nro $O/; ls -la $O/sh2-nx.nro; echo SH2_BUILD_XONG; } || { grep -nE "error|undefined|multiple def" ~/sh2_fps/build.log | head -20; tail -5 ~/sh2_fps/build.log; echo SH2_BUILD_LOI; }
}
sh1() {
  python3 $T/va_lsfg_sh12.py sh1 || { echo VA_LOI; return; }
  cd ~/sh1_vi/pc_port; bash build_switch.sh build > ~/sh1_build.log 2>&1
  grep -nE ' error[: ]|CMake Error|FAILED|undefined ref|multiple def' ~/sh1_build.log | head -20
  ls -la --time-style=full-iso build_switch/SilentHillPC build_switch/SilentHillPC.nro
  cp build_switch/SilentHillPC.nro $O/sh1_moi.nro
}
case $1 in sh1) sh1;; sh2) sh2;; *) sh2; sh1;; esac
echo HET
