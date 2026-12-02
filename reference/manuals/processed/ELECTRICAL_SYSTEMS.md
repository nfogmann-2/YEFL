# Electrical Systems Overview — VX110 (2005) vs VX1100 (2010)

System-level map of both manuals. Pin-level detail: `ECU_PINOUTS.md`; wiring diagrams: `2005_WIRING_DIAGRAMS.md` / `2010_WIRING_DIAGRAMS.md`.

**Confidence key:** `DOCUMENTED`, `VISUALLY_IDENTIFIED`, `INFERRED`, `UNKNOWN`.

---

## 1. Where electrical content lives

| Topic | 2005 (PDF pages) | 2010 (PDF pages) |
|---|---|---|
| Electrical components overview | Ch.7 printed 7-1 (PDF 460) | 7-1…7-3 (PDF 246–248) |
| Fuse box | 7-2…7-6 (PDF 462–469) | 7-4…7-5 (PDF 249–250) |
| ECM & rectifier removal | 7-7…7-8 (PDF 472–474) | 7-6 (PDF 251) |
| Electrical analysis methods | 7-9…7-11 (PDF 476–480) | 7-7…7-8 (PDF 252–253) |
| Ignition system | 7-12…7-18 (PDF 482–494) | 7-9…7-10 (PDF 254–255) |
| Fuel control system | 7-31…7-34 (PDF 520–526) | 7-27…7-28 (PDF 272–273) |
| Starting system | 7-35…7-42 (PDF 528–542) | 7-28…7-35 (PDF 273–280) |
| Charging system | 7-43…7-44 (PDF 544–546) | 7-11…7-14 (PDF 256–259) |
| Off-throttle steering (OTS) | 7-45…7-47 (PDF 548–552) | folded into control system + steering sensor 7-25 |
| Control system (sensors) | scattered in Ignition section (7-19…7-30) | dedicated "Control system" 7-14…7-27 (PDF 259–271) |
| Indication system / meter | 7-48…7-57 (PDF 554–572) | 7-39…7-42 (PDF 284–288) |
| Remote control system | 7-58…7-63 (PDF 574–584), Deluxe only | 7-36…7-38 (PDF 281–283), Cruiser & Deluxe |
| Diagnostics (YDIS) | Ch.9 (PDF 666–695) | Ch.9 (PDF 325–342) |
| Main wiring diagram | foldout PDF 703/704 (printed none) | foldout PDF 347/348 (printed A-2/A-3) |

---

## 2. Power distribution

- **Battery:** 12 V / 19 Ah fluid battery. Positive cable → fuse box (30 A main). Black tape marks positive battery cable, white tape marks starter-motor lead (2005: 7-3/7-4 `DOCUMENTED`; 2010: 7-4/7-5).
- **Fuses:** 30 A main, 20 A main+fuel-pump relay (main side), 10 A relay coil/main side, 10 A ETV, 3 A remote control (Deluxe/Cruiser only).
- **Relays in fuse box:** starter relay, main and fuel pump relay (dual circuit), ETV relay, slant detection switch (mounted with "UP" mark), fuse puller.
- **Grounds:** chassis ground symbols throughout; 2010 adds an explicit **earth plate** (continuity test printed 7-27, PDF 272) and a **B/O ground bus through Joint coupler 4** (`VISUALLY_IDENTIFIED`).
- **Mermaid:**

```mermaid
flowchart TB
    B[Battery 12V] --> F30[30A main]
    F30 --> SR[Starter relay] --> SM[Starter motor]
    F30 --> MR[Main and fuel pump relay]
    MR --> F20[20A main side]
    F20 --> SW[Switched R/Y bus] --> COILS[Ignition coils / ECM power / injectors / meter]
    MR --> FP[Fuel pump module]
    ETVR[ETV relay] --> F10E[10A ETV] --> TB[Throttle valve circuit]
    RCR[Remote control receiver] --> F3[3A] --> RCV[Receiver internals]
    G[Ground: B/O bus, earth plate, chassis] -.-> B
```

## 3. Ignition system (TCI)

- 4 ignition coils, one per cylinder, fed from **R/Y**; ECM sinks each primary: **#1 B/R, #2 B/W, #3 B/Y, #4 B/G** (both years).
- Trigger: pickup coil (**W/B ↔ B/O**, 459–561 Ω) + cam position sensor (**G/O ↔ B/O** output, two sensors in one body).
- ECM output peak voltage (loaded): 2005 ≥90/130/140 V (crank/2000/3500); 2010 =94/120/148 V.
- Spark: CR9EB, gap 0.7–0.8 mm; firing order 1–2–4–3 (2010 published).
- Diagnostic flow: weak spark → check ECM output peak → pickup coil peak → lighting/stator (2005: 7-14…7-16; 2010: 7-9…7-10).

## 4. Fuel control system

- ECM drives 4 injectors (R/Y feed, Pu/R, Pu/B, Pu/Y, Pu/G returns), fuel pump module via main/fuel pump relay (L feed), reads MAP/IAT sensor assy, ECT, thermoswitches, oil pressure switch, TPS, APS, fuel sender.
- ETV relay powers the electronic throttle valve circuit; TPS1/TPS2 are the throttle-shaft sensors, APS1/APS2 are the lever sensors (dual-channel redundancy, difference checks1.9–2.1 V TPS, ≤0.75 V APS).
- 2010 priming: pump runs3 s after unlock.

## 5. Starting system

- Circuit: start switch (R ↔ Br) → starter relay coil → ECM/relay logic; relay switch carries battery to starter motor.
- Safety chain: engine shut-off switch (lanyard) in series; stop switch (W ↔ B); 2010 adds security-lock interlock (Cruiser/Deluxe: must be unlocked).
- 2005 Sport ECM powering for diagnostics: lanyard + start & stop pressed together (2010 printed 7-8 documents this method; 2005 equivalent at 9-5 connection notes).

## 6. Charging system

- Lighting/stator coil (**G ↔ G**, 0.23–0.29 Ω) → rectifier/regulator → battery (R out, B ground), output 13 V.
- Peak voltage windows differ by year — see `SENSOR_SPECIFICATIONS.md` §7.
- Minimum charging current 14 A @6000 r/min published only in 2005.

## 7. Off-throttle steering (OTS) system

- 2005 devotes a section (7-45…7-47): steering sensor + pickup coil + TPS/APS inputs allow steering correction at idle/off-throttle; functional test =10 kgf pull, YDIS Engine Monitor OFF→ON.
- 2010: steering sensor test retained (7-25); no separate OTS wiring diagram (folded into main diagram). Lead colors documented 2010: O/R, W/L, B/O.

## 8. Indication system

- Multifunction meter: speed (speed sensor pulses2/rev), tach, hour, voltage, fuel level (sender R ↔ B), warnings: low oil pressure, overheat, check engine, fuel, L-MODE/SECURITY (Deluxe/Cruiser).
- Buzzer: intermittent→continuous on overheat/oil; beep codes for security (1/2/3 beeps).
- Warning activation tests: disconnect thermoswitch/ECT/oil switch and jumper the harness side → indicators must blink (2005: 7-55…7-57; 2010: 7-41…7-42).
- Diagnostic display: select button8 s shows stored code.

## 9. Remote control / security system

- 2005: **VX110 Deluxe only** — remote control unit + antenna, entry box, L-MODE, Yamaha Security System; output L/Y 11–13 V.
- 2010: **VX Cruiser and VX Deluxe** (not Sport) — receiver R/B supply, L/Y output11–12 V, CR2016 transmitter, up to5 IDs, entry box at2-pin communication coupler; powers ECM on unlock.
- Sport (2010) has no receiver; ECM power-up uses start/stop switches.

## 10. Diagnostics (YDIS)

- Functions: Diagnosis, Diagnosis record, Engine monitor, Stationary test, Active test (cylinder drop), Data logger (78 s), ECM record data graph (2010 only), "Some files".
- Engine-monitor items (2010): engine speed, ignition timing, oil press switch, intake pressure, battery voltage, start switch, TPS1/2, fuel injection duration, steering sensor, throttle valve opening (0–90), engine temperature, main relay, APS1/2, lanyard switch, fuel pump relay, overheat thermoswitch, atmospheric pressure, slant detection switch, intake temperature, ETV relay, ETC.
- Connection: communication coupler (3-pin) at wiring harness/meter (2005 printed 9-5; 2010 printed 9-4).
- YDIS kit part numbers: 60V-85300-04; CD-ROM60V-WS853-04 (v1.30) / -05 (v1.32).

## 11. Known system-level ambiguities

1. **2005 Trouble Analysis Chart cell marks** (which × for which trouble mode) are graphical dots — not in the text layer; re-render PDF 678–681 if the matrix is needed (`UNKNOWN` until visually read).
2. **2005 steering-sensor lead colors** not stated (`UNKNOWN`).
3. **Joint coupler 1–3 routing** (2010) not traced (`UNKNOWN`).
4. **2005 vs 2010 ETV relay terminal numbering** differs — verify per year.
5. Neither manual publishes ECU internal topology, calibration tables, or code-setting thresholds — out of scope for service documentation (`UNKNOWN` by design).
