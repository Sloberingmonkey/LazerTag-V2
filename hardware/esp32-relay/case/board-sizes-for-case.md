# Relay board envelope for the case (mm)

This is a plain shelf/wall electronics box for an infrared relay circuit board. Nothing handheld.

Axes: x to the right, y DOWN from the board's top-left corner, looking at the front (parts side). z = height above the board's front face.

- Board 84 x 46 x 1.6, corner radius 3. Parts only on the front. Solder tails on the back up to 2.5.
- Mounting holes, 3.2 dia for M3: (4,4) (80,4) (4,42) (80,42). Keep 7 dia clear around each.
- ESP32 module: x 33..51. It HANGS OVER the top edge by about 6.3 (y -6.3 to 0), z 0..3.3. That overhang is the
  antenna: leave air around it, no metal within 15, and only thin plastic in front/behind/above.
- Infrared LEDs, 5 mm round, pointing straight out of the board (tips at z 8.7, flange 5.8 dia at the base):
  (59.4,7.6) (70.4,7.6) (59.4,17.6) (70.4,17.6). Beam +/-25 deg.
- Wide LEDs, flat, top at z 1.9: (60.4,26.6) (70.4,26.6). They want +/-50 deg or more left-right clear view.
- Infrared receiver: body x 10..16, y 7.6..14.6, lens centre (13, 10.9), lens top at z about 5.6 to 6.5. Wants +/-45 deg clear view.
- An opaque wall is needed between the LED side (x > 52) and the receiver side (x < 32), from the board to the front plate.
  Free strip for it: x 23.5..24.5 is clear of parts for y 6..22; otherwise ring the receiver on x 8.6..18.4, y 5.5..16.2 with its own shroud.
- Tallest other parts: two round capacitors to z 5.6 at (61.5,36.4) and (69.8,36.4), 7 square.
- USB-C socket: centre x 42, on the bottom edge, face flush with y 46, shell 9 wide, z 0..3.3 (centre z about 1.7).
  Leave a 13 x 8 opening for the cable's moulded plug.
- Paperclip buttons, top at z 1.5: RESET (8.4,27.6), BOOT (8.4,34.6).
- Indicator lights: green power (15.4,42.6), red sending (76.6,34.4). A 2 mm see-through hole each is enough.
- Heat: about 0.5 W in total, warmest at (52.6,30.4). A few vents are plenty.

Use: indoors, on a shelf or screwed to a wall, front facing the room. The cable leaves downwards, so a shelf stand must lift it.
Material PETG, on a Bambu Lab printer (model not known; it must fit an A1 mini's 180 bed).
