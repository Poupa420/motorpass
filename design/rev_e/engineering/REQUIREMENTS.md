# MotorPass Rev E: design requirements (2026-12-24)

DESIGN ONLY. Nothing is built, measured or certified. Status codes: **SRC** = source opened, **SEC** = secondary (standard or table not opened), **A** = assumption / engineering choice, **U** = unsourced.

## 1. Motors served (IEC 71-100, single-phase, uncoupled, 0.37-3.0 kW)

SRC: ABB "General purpose motors / Single phase GB 09-2003", p. 199 (PSC data) and p. 206 (dimensions), https://library.e.abb.com/public/e30e9b929a6ae3fac1257b130056f12b/General%20Purpose%20Motors%20Single%20Phase%20GB%20092003.pdf . Aluminium motors, up to 2.2 kW only.

| Frame | H | A | B | C | K (hole) | AB | BB | L (B35) | HD | shaft D | ABB PSC mass, kg |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 71 | 71 | 112 | 90 | 45 | 7 | 136 | 110 | 238 | 176 | 14 | 6-7.5 |
| 80 | 80 | 125 | 100 | 50 | 10 | 154 | 125 | 265 | 190 | 19 | 9.5-11.5 |
| 90S / 90L | 90 | 140 | 100 / 125 | 56 | 10 | 170 | 125 / 150 | 282 / 307 | 217 | 24 | 12-17 |
| 100L | 100 | 160 | 140 | 63 | 12 | 197 | 172 | 349 | 237 | 28 | 21-24 |

- **Design motor mass: 45 kg** (A: cast-iron pump motors / monoblocks and 3.0 kW are heavier than this table; weigh the shop's heaviest before build). Static check mass 60 kg.
- **Envelope to clear:** 450 long x 300 wide x 320 high above the bed (A, includes a monoblock pump). Capacitors sit on the side of the frame.
- **Clamping:** A adjustable 100-250 mm, B 80-200 mm, bolts **M6, M8 and M10** (K = 7/10/12). An M12-only T-slot does not fit frame 71. Pumps without B3 feet need a strap or V-block option.
- Shaft centre height = bed top + H. No coupling, no alignment datum is needed (uncoupled only).

## 2. Excitation and vibration architecture

Excitation: 1x at about 24-25 Hz (4-pole) and 48-50 Hz (2-pole); 100 Hz (2 x 50 Hz line). Lower speeds occur during run-up, coast-down and the variac sweep; resonances are crossed transiently. 60 Hz supply is not used.

### Choice (honest comparison)

| Option | What it does | Cost / risk | Verdict |
|---|---|---|---|
| A. Stiffer anchored frame (Rev D line) | pushes modes above 110 Hz | Rev D: about 457 kg fabricated steel and still 122 Hz only if ideally pinned, **102 Hz** with realistic anchoring, **39-49 Hz** free standing. Result depends on floor/anchor stiffness that is unknown, and the 100 Hz band **cannot be checked** with the MPU6050 stream (about 100 Hz sampling) | reject |
| B. Heavy bed bolted rigidly to a frame | adds mass | added mass **lowers** frame modes toward 50 Hz; worse than A unless the frame grows further | reject |
| C. **Separate inertia base on 4 rubber mounts**, frame separate | all 6 rigid-body modes well below 24 Hz; base own bending far above 100 Hz; frame, guard, console receive little motor vibration | about 110-140 kg concrete (cheap) plus steel shell; needs matched mounts, flexible cable loops, earth braid; base moves a few tenths of a mm at start | **choose** |

C is also **checkable with owned means**: static mount deflection by ruler/caliper (f ~ 15.8 / sqrt(deflection in mm) Hz, linear spring) and a tap test below the MPU Nyquist limit.
C does not make the station an IEC 60034-14 measurement set-up (SEC, not opened). Claim only "same support for every motor", i.e. comparable screening readings.

### Numeric targets

| Item | Target |
|---|---|
| Inertia base suspended mass, without motor | **120-160 kg** (at least 3 x design motor) |
| Construction | welded steel tray/perimeter (RHS 100x40x4 or 100x50x4 ring + 2 cross members, 2-3 mm bottom sheet) filled with concrete, about 900 x 500 x 100 mm; welded studs/rebar tie concrete to steel. Motor clamp rails welded to the steel, not into bare concrete. A thick steel plate (30 mm, about 106 kg) is the alternative: dearer, not in the local published range |
| Base first flexible mode | **> 150 Hz** (FEA; concrete section of this size gives several hundred Hz) |
| Mounts | 4 rubber buffers, static axial stiffness **70-110 N/mm each**, rating >= 60 kg each, static deflection **3.5-5.5 mm** under base + motor; studs M10/M12; fail-safe stop (through-bolt with 3-5 mm clearance, or lips) so the base cannot leave the frame |
| Rigid-body modes, all six | vertical **7-8 Hz**, rocking and yaw **<= 12 Hz**, none below 4 Hz (24 Hz stays at least 2 x above); check with rubber dynamic stiffness 1.0-1.5 x static |
| Mount layout | longitudinal spacing 0.55-0.60 x base length (near the bending nodes), transverse **380-420 mm c/c, under the base, not wider** (wider raises the roll mode: 570 mm c/c gives about 14-16 Hz); mount plane as close to the combined centre of gravity as practical (side brackets), to limit rocking |
| Clearance base to anything else | >= 15 mm all round; guard, console and cables must not bridge it |
| Frame | separate welded frame, 6 adjustable feet M16 (4 corners + 2 mid), footprint >= 1000 x 650 mm under the base zone; SHS 50x50x3 legs, RHS 80x40x3 rails, at least one braced bay each way; first frame mode > 30 Hz on its feet (FEA). Target frame + guard steel <= 100 kg. Rev D's 100x50x4 rails are not needed |
| Console | on the frame (never on the inertia base) |

Indicative motion (A: unbalance grade G16 on a 10 kg rotor at 3000 r/min, so about 50 N, design **100 N**): amplitude about m_r e / M = 3 um on a 180 kg suspended mass. Grades SEC (ISO 21940-11 not opened).

## 3. Loads and structural limits (static, load factor 1.5, S235, fy 235 MPa SEC)

| Case | Value | Status |
|---|---|---|
| Gravity | all masses | - |
| Motor set-down on bed (handling shock) | 1200 N on one end | A |
| Person leaning on a front corner of worktop/frame | 1500 N down | A |
| Push at console top | 300 N horizontal | A |
| Unbalance | 100 N rotating (serviceability) | A |
| Motor torque reaction | 40 Nm about the shaft axis (above breakdown torque of a 3 kW 2-pole) | A |
| Lifting the inertia base | 4 x M12 lifting points, dynamic factor 2, any 2 carry all | A |

Limits: von Mises <= 0.6 fy factored; frame deflection <= 1 mm; bed deflection under motor <= 0.05 mm; tipping safety factor >= 1.5 for push and lean cases; station stable with the base removed.

## 4. Guard and safety

- Contains: loose key, fan fragment, loose washer. Design impact energy **20 J** (A; 20 g at 28 m/s fan tip speed is about 8 J). 4 mm polycarbonate and/or welded mesh with openings <= 8 mm at >= 40 mm from moving parts (SEC: ISO 13857 / ISO 14120 not opened; no compliance claimed). Hinged, interlocked (2 NC), opens without tools but cannot run open. Shaft end fully covered.
- E-stop latching, within reach from the front; contactor in series with the SSR (SSR alone is not an isolation device); lockable isolator; RCD 30 mA type A + MCB ahead; key enable. The automatic SSR cut-off stays; its hardware is not validated.
- Variac is an autotransformer: the output is **not isolated** from mains.
- The motor under test stays on its own PE lead.

## 5. Electrical separation, earthing, IP

- Two compartments: **mains** (isolator, RCD, MCB, contactor, SSR on heat sink, terminals, PZEM and CT) and **SELV** (Arduino, MAX6675, MPU, USB, 24 V logic), with an earthed metal partition or separate boxes; separate glands and ducts; >= 6 mm clearance where the PZEM bridges domains (SEC: IEC 60664-1 not opened). PZEM USB side: isolation as per the module, not verified.
- PE: frame, inertia base (**flexible braid across the mounts**), guard door, console door, plates, variac case. Continuity target <= 0.1 ohm (SEC); the owned multimeter only indicates, it is not a 10 A bond test.
- Enclosures >= IP54; operator devices IP65; glands IP68; motor bed area IP2X is not enough near water: keep electrics above bed level or on the side away from the pump.
- Sensor leads: 3 thermocouples + MPU with strain relief and flexible loop from base to frame.

## 6. Ergonomics, handling, transport

- Bed top **800-850 mm** (standing bench work, A); operator controls 900-1400 mm; screen top <= 1600 mm; toe space >= 100 mm.
- Motor loading from the front over a lip no higher than the bed; motors > 25 kg: two people or hoist (SEC: HSE manual-handling guidance, not opened).
- Base filled **in place** or lifted out by 4 eyes; frame moved without the base. 28 days concrete cure before loading.
- Total target mass <= 320 kg; floor must take about 6 feet x 55 kg.

## 7. Local stock and manufacture

- Use RHS/SHS in 6 m bars and sheet **<= 3 mm** (Velis Trade, Lefkosa: box profiles 4-10 m and flat sheet 0.3-3 mm; SRC velisltd.com read 2026-12-07 in Rev C). No flat bar, angle or plate > 3 mm is listed locally: keep those few, or quote them / buy in Turkey.
- Sheet 1000 x 2000 (design nesting on it). Priced sections in Turkey (SRC kutuprofilfiyatlari.com.tr, December 2026): 30x30x2, 40x40x2/3, 50x50x2/3, 40x60, 40x80, 50x100 and others.
- Shop methods: saw, drill, MIG/stick welding, simple bends; no machining of the bed assumed. Clamp rails must be flat enough by shimming/grinding (flatness target 0.5 mm, A).

## 8. Must be measured before cutting (not known)

Heaviest motor/pump mass and size, variac size and mass, laptop, floor level, door width of the workshop, actual mount stiffness (load test).
