#!/bin/sh
# Rebuild everything: sh tools/build.sh <KiCad folder> <folder of LCSC part outlines> <work folder>
set -e; K="$1/bin"; EE="$2"; T="$3"; cd "$(dirname "$0")/.."
"$K/python.exe" tools/make_sch.py
"$K/kicad-cli.exe" sch export netlist --format kicadxml -o tools/netlist.xml ir-relay.kicad_sch >/dev/null
"$K/python.exe" tools/make_pcb.py 2>/dev/null | tail -1
node tools/route.js
"$K/python.exe" tools/finish_pcb.py 2>/dev/null
"$K/python.exe" tools/export_fab.py "$EE"
rm -rf "$T/gerb"; mkdir -p "$T/gerb" factory
"$K/kicad-cli.exe" pcb drc --schematic-parity --format json --severity-all -o "$T/drc.json" ir-relay.kicad_pcb >/dev/null &
"$K/kicad-cli.exe" sch erc --format json --severity-all -o "$T/erc.json" ir-relay.kicad_sch >/dev/null &
"$K/kicad-cli.exe" pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --no-x2 -o "$T/gerb/" ir-relay.kicad_pcb >/dev/null &
"$K/kicad-cli.exe" pcb export drill --format excellon --excellon-separate-th --drill-origin absolute -o "$T/gerb/" ir-relay.kicad_pcb >/dev/null &
"$K/kicad-cli.exe" sch export pdf -o factory/schematic.pdf ir-relay.kicad_sch >/dev/null &
"$K/kicad-cli.exe" pcb export step --subst-models --no-dnp --force -o ir-relay.step ir-relay.kicad_pcb >/dev/null 2>&1 &
wait
node tools/drc_summary.js "$T/drc.json"; "$K/python.exe" tools/check_nets.py
rm -f factory/gerbers.zip; powershell -NoProfile -Command "Compress-Archive -Path '$T/gerb/*' -DestinationPath 'factory/gerbers.zip'"
