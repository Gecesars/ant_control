# Mechanical design

The enclosure is intentionally spacious and serviceable: 380 × 280 × 130 mm,
3 mm aluminum, an eight-point RF-board mount, an elevated controller tray and
a removable detector shield. The RF board stays horizontal with a copper-plane
keepout below the inductor bank; the control PCB sits on a 60 mm mezzanine.

Rear-panel apertures provide two SO-239 bulkheads, DC power, station I/O and a
fuse drawer. The front supports a 2.42-inch display, encoder, two buttons and
four status light pipes.

## Materials

- Base, lid and tray: 5052-H32 aluminum; deburr and bond electrically.
- Detector shield: 0.8–1.0 mm tinplate or copper-clad sheet.
- Knob and bezel: PETG, 0.20 mm layers, four perimeters, 35% infill.
- Coax clamp: PA-CF preferred; PETG acceptable for prototypes.
- Hardware: M3 stainless machine screws, internal-tooth washers and brass
  standoffs. Bond every removable panel to chassis.

## Regeneration

Run `./tools/generate-mechanical.sh`. The authoritative parametric source is
`source/generate_mechanical.py`. The same command generates the dimensional
Pyboard model from `source/generate_pyboard_model.py` into
`hardware/libraries/AC_RF.3dshapes`. It also builds the checked Rev-B carrier
assembly from `source/generate_pyboard_carrier_assembly.py` as native FCStd and
STEP files. Generated native, STEP and STL files are committed for review
without FreeCAD.

Before fabrication verify bulkhead footprints against the exact purchased
connectors and maintain at least 10 mm clearance between live RF nodes and the
chassis.
