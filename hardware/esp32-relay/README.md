# ESP32 infrared relay board, revision A

USB-C powered board that replaces the hand-wired relay. It uses the same ESP32 chip and the same two pins
(receive GPIO 15, transmit GPIO 4), so the existing relay sketch should run without changes.

**Nobody has built this board yet.** It passed KiCad's design checks, but have someone who knows electronics
look over `factory/schematic.pdf` before you order, and order the smallest batch first.

## Try the receiver first (cheap, and worth doing)

The one part I can't prove on paper is the receiver, U5. The taggers send 2 ms and 6 ms pulses with only 2 ms
gaps, which is longer than its datasheet promises to handle. The common TSOP4838 is stricter still, and the
original project used the closely related TSOP4138, so it is expected to work. To be sure, buy one TSOP34138,
put it on the present relay (same three pins: OUT, GND, 3.3 V), and play a game before ordering boards.

## Order from JLCPCB

1. Go to jlcpcb.com, choose **Order now**, and upload `factory/gerbers.zip`.
   It should read 2 layers, 84 x 46 mm. Leave thickness at 1.6 mm. Smallest quantity is fine.
2. Turn on **PCB Assembly**. Choose **Standard** (the ESP32 module needs it), **top side**.
   Turn on **Confirm parts placement** if it is offered.
3. Upload `factory/BOM-parts.csv` and `factory/CPL-placement.csv`.
4. All 45 parts should match. J2 is left out on purpose: it is an empty spare header.
5. Paste this into the order remark:

   > U5 (TSOP34138): please bend the 3 leads 90 degrees so the part lies flat on the board as drawn in white,
   > with the round lens facing UP, away from the board. Pin 1 goes to the square pad.
   > D1-D4: seat flat on the board, pointing straight up; flat side of the LED to match the white outline.

6. Check their placement picture before paying:
   - the ESP32's antenna hangs over the top edge, away from the USB socket
   - U5 lies flat with its lens up
   - the flat side of D1-D4 matches the outline, and D5 and D6 have their minus (cathode) side on the right
   - C1 and C2 have their plus side toward the USB edge

Prices and stock change, so go by their quote. If a part is out of stock, don't accept a substitute for
U5, D1-D6, U2 or U4 without checking it first.

## First power-up

1. Before plugging in, look for solder bridges, mainly around the USB socket.
   With a meter, check that **5V to G** on J2 is not a short.
2. Plug into a USB port. The green POWER light should come on, and nothing should get hot. If a part
   does get hot, unplug it.
3. Install the CH340 driver if Windows does not add a COM port.
4. In the Arduino IDE choose **ESP32 Dev Module**, then upload the relay sketch the same way as before.
   It should reset by itself. If not, hold BOOT, tap RESET, release BOOT, and upload again.
5. Open the serial monitor at 115200 and check that it joins the Wi-Fi.
   Only one relay can use 192.168.4.100, so unplug the old one first.
6. Start a game. The red SENDING light should flicker. Then test the range with real taggers,
   straight ahead and off to each side, before relying on it.

## Case

Three printed parts: front shell, back cover, shelf stand. Not printed or test-fitted yet.

1. Print one front shell first and lay a bare board in it before printing the rest.
2. Open `case/ir-relay-case.3mf` in Bambu Studio. No supports, about 76 g of PETG. The layout suits a 256 mm bed.
   On an A1 mini, use auto-arrange or print the `.stl` parts one at a time.
3. **Colour matters.** Some dark plastics let infrared through. Before printing the case, hold a printed scrap of
   the same filament between a tagger and a receiver: it should block the signal.
4. Put the board in with the lights in their holes, add the back cover, and fasten with four M3 x 10 socket-head
   screws. They cut their own thread in the plastic, so stop when snug.
5. **On a wall:** two screws 60 mm apart, side by side, heads up to 7.5 mm.
   **On a shelf:** drop the case in the stand and screw the stand down with two 4 mm countersunk screws.
   Standing loose, it tips over with a light bump.
6. The cable's plug must be no bigger than about 12.5 x 7 mm. RESET and BOOT are pressed with a paperclip.

The editable 3D model is the "IR relay case" 3D Builds artifact.

## What is on it

| Part | Job |
|---|---|
| U4 ESP32-WROOM-32E-N4 | Same chip family as the present relay |
| D1-D4 TSAL6400 | Long-reach infrared LEDs, about 25 degrees either side |
| D5, D6 VSMB3940X01 | Wide infrared LEDs, about 60 degrees either side |
| U5 TSOP34138 | 38 kHz receiver, same signal type as the TSOP4138 in the original LazerTagHost parts list |
| Q3, R8-R10 | LED switch and current limit, roughly 85 mA in each of 3 strings |
| F1 | Resettable fuse, 0.75 A |
| U3, Q1, Q2 | USB programming with automatic reset |
| J2 | Spare: 5V, GPIO 16, GPIO 17, ground. Not used by the firmware |

Calculated power use is about 0.6 W idle and 0.85 W sending nonstop (not measured).

## Files

- `factory/` what JLCPCB needs, plus the schematic as a PDF
- `ir-relay.kicad_pro`, `.kicad_sch`, `.kicad_pcb` open in KiCad 10
- `ir-relay.step` 3D model of the board
- `case/` printable case: `.3mf` for Bambu Studio, `.stl` and `.step` for anything else
- `tools/` scripts that made the board. `tools/build.sh` rebuilds it and reruns the checks.
  Hand edits in KiCad are overwritten by a rebuild.

KiCad reports one known note: the CH340C's V3 pin is joined to the 3.3 V supply. That is how the chip is
meant to be wired when it runs on 3.3 V.
