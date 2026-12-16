<!-- ETDEL © 2026 — Pytheas overview (English translation; the French README is authoritative) -->
<div align="center">

# Pytheas — ship bridge and manoeuvring simulator

**Physics first: a ship that answers like the real one, then the bridge around it.**

![Version](https://img.shields.io/badge/version-0.29.0-2ea44f)
![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![Godot](https://img.shields.io/badge/Godot-4.7-478CBF?logo=godotengine&logoColor=white)
![numpy](https://img.shields.io/badge/numpy-RK4%206DOF-013243?logo=numpy&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-4a4a4a)
![Licence](https://img.shields.io/badge/licence-to%20be%20decided-lightgrey)
![Status](https://img.shields.io/badge/status-0.28.0%20in%20progress-orange)

</div>

[Français](README.md) · **English**

---

> [!NOTE]
> **Version 0.29.0; Channel world as a tile pyramid.** The simulation server, the ships (MMG physics validated on the
> test bench, 3D models) and the Phileas stations are in place; the world (S-57 charts and 3D scenery of the English
> Channel, pilot area Le Havre) is produced separately and arrives step by step. Meanwhile only the synthetic test area ships.

Pytheas is a bridge and manoeuvring simulator for merchant ships, inspired in the way it works by
professional simulators (their functions, not their names or interfaces). A **headless simulation
server**, written in Python, computes everything: ship physics, environment, traffic, sensors,
scenarios (radar upcoming). **Display clients**, written with Godot 4, show the bridge and send the controls,
on one or several screens, on one or several PCs.

Technical principle: **Python computes, Godot displays.** Everything goes through the network, even on a
single PC.

Current version: 0.29.0 — the release history is in [CHANGELOG.md](CHANGELOG.md) (in French).

## Contents

- [1. Components](#1-components)
- [2. Progress](#2-progress)
- [3. Requirements](#3-requirements)
- [4. Installation](#4-installation)
- [5. Usage](#5-usage)
- [6. Architecture](#6-architecture)
- [7. Conventions](#7-conventions)
- [8. Determinism and real time](#8-determinism-and-real-time)
- [9. Data, sources and attributions](#9-data-sources-and-attributions)
- [10. Trademarks](#10-trademarks)
- [11. Licence](#11-licence)
- [References](#references)

## 1. Components

| Name | Role | Origin of the name |
|---|---|---|
| **Pytheas** | The suite and its simulation server (Python, `pytheas/` folder) | Pytheas of Massalia, Greek navigator, the first to link the tides to the Moon |
| **Phileas** | The conning station (Godot 4, a separate repository, in the neighbouring `..\Phileas` folder): bridge view, ECDIS, radar, conning, controls | Phileas Fogg, Jules Verne's traveller: the one at the helm |
| **Gnomon** | The hardware console: a home-made USB joystick (levers on servomotors, illuminated take-command buttons), electronics and firmware, in a separate repository; Phileas reading it is upcoming (J25) | The instrument Pytheas used to measure latitude |

Real areas are produced separately, by a distinct project (Monde, not published); only the synthetic test area is in this
repository (`monde\essai`). Planned pilot area: Le Havre. Validation ship: KVLCC2. First played ship: 215 m ferry, based on the E-Flexer class.

## 2. Progress

| Milestone | Content | Status |
|---|---|---|
| **J0 Foundations** | 6-DOF state, module contract, RK4, real-time loop, geodesy, `navire.toml` format, Godot skeleton | **delivered (0.1.0)** |
| **J1 KVLCC2 in deep water** | MMG hull, propeller, rudder; turning circle and zig-zag compared with published values | **delivered (0.2.1)**: 18/20 within tolerance, 2 deviations recorded |
| **J1b Minimal 2D station** | Network protocol v0, all-in-one 2D station, synthetic test area, launcher, executables; adjustable wind and current, manoeuvring predictor, session logs and replay | **delivered (0.3.0), completed (0.4.0)**, to be validated |
| Twin-screw (outside the milestones) | 100 m twin-screw ferry (Okuda et al., Hiroshima University): two shaft lines, equivalent rudder, bow thruster; configurable keys, top-down console | **delivered (0.5.0)**: turning and zig-zags match the published computation |
| E-Flexer (ahead of J5) | Estimated E-Flexer class ferry: two controllable-pitch propellers (B-series), separate flap rudders, three bow thrusters, engines limited to 12,600 kW per shaft, Holtrop & Mennen resistance calibrated on 22.4 knots | **delivered (0.6.0)**, astern in 0.7.0; without shallow water |
| **J4 Astern and low speed** | Four-quadrant propeller, low-speed hull blended with the MMG, dynamic engines (reversible KVLCC2 with starting air, Hiroshima ferry reversing, E-Flexer in combinator and manoeuvring modes), continuous levers; ECDIS predictor drawn by the station | **delivered (0.7.0)**, 4 deviations recorded, to be validated |
| **J2 Full test bench** | Full report from a single command (all ships, J1 and J4 trials: trajectories, time series, compliance, references); diagnosis of the starboard turning deviation | **delivered (0.8.0)**: no non-compliance, 10 recorded deviations; cause of the starboard deviation established (propeller wake in turning), recorded as a reproduction limit |
| **J3 Roll (4-DOF)** | Coupled roll (Okuda et al. 2019): heel in turns and under wind, effect of heel on manoeuvring (Hiroshima ferry), heel on the conning display; bench: roll decay, turning, beam wind | **delivered (0.9.0)**, to be validated: heel in turns on the right side, roll period consistent with GM, ferry model at −0.72° against −0.73° published |
| **J5 Shallow water** | Shallow-water (h/d) corrections of hull, wake, thrust deduction and resistance (Kijima, Ankudinov, Amin & Hasegawa, Lackenby), Barrass squat; test area: buoyed dredged channel and shoals; depth, under-keel clearance and squat on the conning display, depth contours and soundings on the chart | **delivered (0.10.0)**, to be validated: KVLCC2 more course-stable with its tactical diameter doubled at h/T = 1.2, Hiroshima ferry turning in shallow water within ±10 % of the published computation; deviation recorded on the speed loss |
| **J12a 3D bridge (test area)** | 3D view from the wheelhouse and bridge wings, 360° look-around, day, twilight, night, fog; lights with their character and range, buoys, landmarks, leading lights; fictitious port in the test area; mini-chart and console overlays | **delivered (0.11.0)**, to be validated |
| **J5b Ship data sheets** | One PDF manoeuvring data sheet per played ship (KVLCC2, Hiroshima ferry, E-Flexer), generated by the test bench: wheelhouse-poster summary, then manoeuvring booklet (speeds per setting, engine, turning circles, stopping, zig-zags, shallow water, squat); simulator values, estimates flagged | **delivered (0.12.0)**, to be validated; limiting beam wind not computed |
| **J6a Instructor station and cabins** | Pytheas (server and the instructor station it opens itself, without a key) separated from Phileas (trainee cabin); the instructor picks the area, places ships with a click on the chart, assigns them to cabins, sets the environment and the start time, starts, pauses, stops, saves or loads a scenario; several played ships, one cabin per ship, several windows per cabin (all-in-one, conning, 3D view; ECDIS and radar to come); contacts: grounding, collision, overloaded fender or bare structure freeze the ship, released by the instructor; physical fenders, dolphins and turning basin at the Port de la Rade; bow thrusters on a common control; two-folder build | **delivered (0.13.0)**, to be validated |
| **J7 Conning and tabs** | Compact conning with round dials (heading on a compass card, rate of turn, revolutions and pitch of each shaft line, load gauge), status and alarm row and the console controls, dark and light themes; tabs Echo sounder (depths, seabed history, trainee-set alarms), Lights (navigation lights panel, state published by the server), Signals (whistle and COLREG sound signals, heard by every cabin according to distance), View (viewpoint and gaze of the 3D view, even on another PC), Anchoring and Mooring to come; each tab is also a window of its own, and a window can group several; forward and aft mooring stations as viewpoints | **delivered (0.14.0)**, to be validated |
| **J8 Realistic ships and improved 3D view** | Ships generated to the scale of their description (real hull forms, superstructures, funnels, masts, deck fittings, windows): E-Flexer, KVLCC2, 100 m ferry, in liveries without names or logos; ships' navigation lights in 3D (sectors, range, manoeuvring light with the whistle); three rendering levels (compatibility by default, standard, high); new sea, wake, sky with clouds, moon and stars; detailed terrain, quays, buildings and landmarks; full-size IALA buoyage; binoculars; movable mini-map; furnished wheelhouse | **delivered (0.15.0)**, to be validated |
| 0.15.1 touch-ups of J7 and J8 | E-Flexer class ferry rebuilt after the real class (enclosed bridge wings), names and logos removed from the ships, 3D day shapes, models checked piece by piece for coherence; sea from a spectrum driven by wind and current (FFT ocean at the standard and high levels), whitecaps, foam, weather-dependent colour, rain; conning as a mimic panel (illuminated buttons without status words, per-tab alarms), new Lights tab, autopilot, selectable bow thrusters (manoeuvring mode only on the E-Flexer), coupled or split rudders, forward and aft echo sounder; provisional ECDIS (2D chart of own ship); viewpoints at the ship's side on the mooring stations; rendering settings in the cabin; server address on the instructor station | **delivered (0.15.1)**, to be validated |
| **J9a Instruments and controls separated from the view** | Two server streams: “world” for the views, “instruments” (controls, alarms) and NMEA 0183 in IEC 61162-450 format (measurements of the instruments in service only, AIS) for the instrument windows, which never receive the ground truth; two applications, **Phileas Vue** (3D, full screen; view + conning role on one screen) and **Phileas Instruments** (conning, tabs, instruments, provisional ECDIS, no 3D); new GPS, Doppler log, anemometer, gyrocompass, magnetic compass (variation and deviation), inclinometer and AIS transponder instruments, each with its power switch, in the OpenBridge visual language; instruments in service per ship; command station and take-over button; four-stage exercise flow (loading, started paused, time released, live); lighting time adjustable live; autopilot on gyro or magnetic compass, set course to a tenth of a degree, revised law; provisional ECDIS by OpenCPN on S-57 charts of the test area | **delivered (0.16.0)**, to be validated |
| **J9b Drawn cabin, panoramic view, Android** | Phileas started on each screen of the cabin announces itself and shows its large number; instructor station, Cabins tab: top view of the cabin, screens placed, named, given their roles and freely chosen tabs, then switched to simulation; configurations saved per cabin and ship type (export, import); screens recognised from one session to the next; seamless panoramic view (azimuth and field derived from the screen's place, linked gaze and binoculars); free tabs (Conduite alone, or any tabs); controls redrawn in the OpenBridge visual language; Phileas Instruments on Android (tablet, phone) | **delivered (0.17.0)**, to be validated |
| **J10 Scripted ships with routes** | At the instructor station, ships without a cabin (NPC) added or removed during preparation and live (model, livery chosen or random, position by a click, heading, speed); route drawn on the chart (waypoints, speed per leg, departure at a given exercise time, wait at a waypoint, turn radius or rudder angle, end: stop, loop, vanish), editable live; kinematic NPC (straight legs and arcs, speed over ground, smooth acceleration, illustrative motions in the sea state; no rudder nor propeller: lighter on the processor), frozen by a collision; NPC lights and shapes set by the server (night, restricted visibility, aground); several liveries per model; playable 16 m trawler, also as NPC; finer instructor chart; flat screens in the configurator; import chain for downloaded 3D models (glTF, Collada), our models as fallback | **delivered (0.18.0)**, to be validated |
| **J11 Schematic Calais** | Calais zone (old harbour and Calais Port 2015, access channel, Ridens banks, approaches) built by the **zone workshop** (`python -m pytheas.outils.construire_zone --zone calais`) from a frozen OpenStreetMap / OpenSeaMap extract (coastline, docks, jetties, port buildings, buoyage and lights) and the SHOM TANDEM elevation model (depths at chart datum through the SHOM RAM): physics (depths, land, structures), S-57 cell for OpenCPN, cabin chart and simple 3D scenery from the same extract; tide at a fixed height (zone or scenario); **S-57 nautical chart at the instructor station** (S-57 reader, S-52-style rendering day, dusk and night, thin lines, soundings, buoyage, lights and sectors, graticule); two example scenarios; not for navigation | **delivered (0.19.0)**, to be validated; Calais zone and zone workshop removed in 0.25.0 |
| **J11b Instruments modelled on real equipment** | Bridge equipment redrawn from its public description (front panel, keys, screen, simplified menus; no logo): Furuno FA-170 AIS (plotter, target and dangerous-target lists, CPA and TCPA computed by the unit from received messages, voyage data), FE-700 echo sounder, RD-50 remote display (wind, heading, rudder, rate of turn, speed, depth), DS-80 Doppler log, GP-170 GPS (MOB, track), Sperry Marine NAVIPILOT 4000 autopilot (heading knob, preset, turns by rate or radius, TAKE OVER) and its steering mode selector, Zöllner-style sound signal automaton (rules 34 and 35, automatic, SOS), Glamox / Aqua Signal NL95-style navigation light panel; day, dusk, night dimming; equipment alarms; each unit is a selectable tab next to the OpenBridge instruments, several units side by side on one screen (example console) | **delivered (0.20.0)**, to be validated |
| **J11c Dover Strait and Seine Bay areas** | Two large real areas built by the area workshop from open data: **Dover Strait** (from 10 nautical miles north of Dunkirk to 10 miles south of Cap Blanc-Nez, from Folkestone to the Belgian border: Dunkirk East and West, Gravelines, Calais, Dover, Folkestone, the Dover Strait TSS) and **Seine Bay** (from 10 miles north of Antifer to Deauville: Antifer, Le Havre and Port 2000, Honfleur, Trouville-Deauville, the estuary and the Seine up beyond Port-Jérôme); depths merged by priority from several DEMs (SHOM TANDEM, HOMONIM and Litto3D, EMODnet, IGN), soundings referred to each port's chart datum, Seine channel at its published depth; several S-57 cells (coastal, approach, harbour) for OpenCPN and the instructor station (levels of detail, SCAMIN); cabin chart and **real 3D scenery in tiles** (relief and cliffs from IGN RGE ALTI and Environment Agency LiDAR, orthophotos, BD TOPO buildings, Normandie and Tancarville bridges, lighthouses and landmarks) loaded around the ship and sent over the network on demand; import chain for Microsoft Flight Simulator sceneries supplied by the user; example scenarios; not for navigation | **delivered (0.21.0)**, to be validated; areas and area workshop removed in 0.25.0, the world being produced separately |
| **J12 Environment** | **Predicted tide** at the exercise date (harmonic constants from the REFMAR and BODC tide gauges, interpolated between ports; propagation up the Seine to Caudebec, with delay and wave distortion), **tidal streams** from the SHOM atlases, **wind, current, visibility and gust areas drawn by the instructor** (in preparation and live), **gusts** (adjustable gust factor), **bank effect**, brackish then fresh water in the Seine, Moon computed by the server; instructor station: Windy-style fields, tide curves, forces per module; 3D view: sea level follows the tide, local fog; zone workshop: `construire_zone --parties maree`; not for navigation | **delivered (0.22.0)**, to be validated; zone workshop removed in 0.25.0 |
| **Reorganisation** (0.25.0) | Separate projects (Pytheas, Phileas, Monde, Gnomon), `monde\essai` the only area shipped; code brought in line with the specifications: server time everywhere, NMEA rates in simulated time, one random generator per subsystem, `--sans-module`, ship lights per COLREG Annex I, route end "keep course and speed" | **delivered (0.25.0)** |
| **Ships, closing** (0.26.0) | Controllable pitch in manoeuvring mode and load limiter, autopilot tuned per ship, navigation status and livery of traffic changed live (lights, shapes, AIS), eye height and lights of the models, physics tests (MMG reduction, test-bench fingerprints and criteria) | **delivered (0.26.0)** |
| **Instruments** (0.27.0) | Furuno everywhere (FA-170 AIS, RD-33 anemometer, FE-700 echo sounder shared with the ECHO SOUNDER tab), gyrocompass and magnetic compass in one window, FA-170 without CPA or TCPA, NAVIPILOT set by − and +, autopilot refused without a heading source, manoeuvring light lit by the whistle, everything on board in English | **delivered (0.27.0)** |
| **Areas and ships outside the program** (0.24.0) | One folder per area and per ship next to the program, seen without restarting the server; simulator delivered empty; starter scenarios removed; “PNJ” becomes “trafic”; `NOTICE_ZONES_NAVIRES.md` | **delivered (0.24.0)** |
| **S-57 charts of the ports** (0.23.0) | Le Havre, Port 2000, Honfleur, Trouville-Deauville, Antifer, Calais, Gravelines, Dunkirk East and West redone: land and dock depths corrected from SHOM charts, all lock gates open (the instructor plays with the tide), names of docks and quays, SHOM aids to navigation and wrecks, Seine channel on its charted line | **delivered (0.23.0)**; charts removed in 0.25.0 with their areas |
| Next | In order: 0.28.0 world, phase 0: foundation, in progress (Lambert Channel projection for the whole world, spring and neap tides); 0.29.0 world, phase 1: Le Havre, pilot area; 0.30.0 operation; 0.31.0 instructor and cabins; 0.32.0 world: further patches and Channel base; then, from 0.33.0 to 0.45.0 and beyond: J13 swell; J14 anchoring; J15 mooring; J16 sensors on measurements; J17 replay; J18 ECDIS; J20 radar; J21 dense traffic; J22 full instructor station; J23 libraries and editors; J24 assessment; J25 joysticks; J26+ options |

Each milestone delivers a usable, tested version; the physics is validated by quantified trials before
any change to the display.

## 3. Requirements

- Windows 10 or 11, 64-bit (the Python code also runs on Linux, except Windows-specific functions).
- **Python 3.13 or later, 64-bit** (developed with Python 3.15).
- **Godot 4.7.2**, standard version (GDScript): installed by the supplied script (§ 4).
- Git.

## 4. Installation

**Phileas** — the conning station is a separate repository: its `Phileas` folder sits next to the Pytheas
repository (`..\Phileas` as seen from Pytheas), where the launcher and `installation\construire.ps1` look for it.

**Simplest** — with Python installed, double-click `installation\installer_dependances.bat`. The script
creates the `.venv` environment at the repository root, installs the `pytheas` package into it (extras
`serveur`, `outils`, `banc`, `dev`, `construction`), then installs Godot. It can be run again safely. Arguments, which
can be combined: `modeles` (Godot export templates, about 1 GB), `sans_pause`,
`a_blanc` (dry run: shows what would be done without installing anything).

**Python, by hand** — from the repository root:

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
pip install -e ".[serveur,outils,banc,dev,construction]"
```

Dependencies are declared by use in `pyproject.toml`: `serveur` (simulation), `outils` (Pillow, ship estimation),
`banc` (report charts), `dev` (pytest), `construction` (PyInstaller). The core only uses numpy.

**Godot, by hand** — double-click `installation\installer_godot.bat`, or:

```powershell
installation\installer_godot.bat
```

The script downloads Godot 4.7.2 from the official release page (github.com/godotengine/godot), checks
its SHA-512 checksum, installs it in `%LOCALAPPDATA%\Programs\Godot\` without administrator rights, and
creates the `godot` command, the `GODOT_PYTHEAS` user variable and a Start menu shortcut. It can be run
again safely. `installer_godot.bat modeles` also installs the Godot export templates (about 1 GB), needed
to build the executables.

**Executables** — no published release contains a compiled file; they are built locally:

```powershell
installation\installer_godot.bat modeles
installation\construire.bat
```

`construire.bat` produces, in the `_SIMU_ESSAI` folder (next to the folder that holds `Pytheas` and `Phileas`), **two folders**, each self-contained and copyable as is to another Windows PC, without
Python or Godot:
- `_SIMU_ESSAI\Pytheas\` (instructor PC): `Pytheas.exe` (launcher, server, test bench and replay, built by PyInstaller),
  `Pytheas-Instructeur.exe` (instructor station, exported by Godot), the cabin examples (`bibliotheque\`), empty
  `monde\` and `navires\` folders to fill (`NOTICE_ZONES_NAVIRES.md`); a `config_locale.toml` and `enregistrements\`,
  `monde\` and `navires\` folders already there are kept from one build to the next;
- `_SIMU_ESSAI\Phileas\` (one cabin per PC, or the same PC): `Phileas-Vue.exe` (3D view, and the all-in-one test window)
  and `Phileas-Instruments.exe` (conning, tabs, instruments, provisional ECDIS; no 3D), exported from the
  neighbouring `..\Phileas` folder, and their notice.

`_SIMU_ESSAI\Phileas-Android\` (`Phileas-Instruments.apk` and its notice) is added when the Godot Android export template,
a JDK 17 and the Android SDK are found (`installation/NOTICE_ANDROID.md`).
Both Godot executables need the Godot export templates (`installer_godot.bat modeles`).

## 5. Usage

**Preparing the exercise: the instructor station** (0.13.0) — double-click `lancer_pytheas.bat` (or
`_SIMU_ESSAI\Pytheas\Pytheas.exe`): the server starts and opens the **instructor station** itself (no key: the station can be closed and reopened at will, on any PC). The instructor sets up and follows the exercise, in ground truth (all
ships); the instructor never steers a ship:
- **area**; library **ships** added, placed **with a click on the chart**, initial heading and speed, **assigned to a
  cabin** (Cabin 1 to 4) or left without a cabin; removed; a ship added with no free cabin takes a waiting cabin
  ("Cabin k"), flagged in the configurator; a click on a ship selects it, dragging it moves it;
- **environment** (wind, current, visibility) and **start date and time** (UTC, set before starting);
- **Start**, **Pause**, acceleration ×1 to ×20, **Stop** (back to the starting situation); wind, current and
  visibility can also be changed live during the exercise;
- **load** a scenario (scenarios saved in `enregistrements\scenarios`), **save** the preparation as a
  scenario;
- **release** a frozen ship (see Contacts): it restarts at Stop, rudder and thrusters at zero; list of cabins and their
  connected windows.

One instructor station at a time: a second one waits for the first to close, then comes in. Closing it does not stop the server: the exercise goes on, and **Enter** in the
Pytheas console reopens it. To stop everything: the **Arrêter le serveur** (stop server) button of the instructor station, or Ctrl+C in the
console.

```powershell
lancer_pytheas.bat --scenario my_exercise         starting preparation: this saved scenario, not yet started
lancer_pytheas.bat --liste                        saved scenarios
lancer_pytheas.bat --cabine                       single-PC test: also opens an all-in-one cabin
```

**Steering a ship: the cabins** (0.16.0: two applications) — **Phileas Vue** (`Phileas-Vue.exe`) shows the 3D view
(3D view role, and view + conning on a single screen), full screen as set for its place, needing neither keyboard nor mouse, and can be
started several times on several PCs; **Phileas Instruments** (`Phileas-Instruments.exe`) shows the conning, the tabs,
the instruments and the provisional ECDIS, without 3D. The server sends a window only what its station sees or
measures: views receive the world; instruments receive only the measurements (NMEA 0183, IEC 61162-450) of their
ship's instruments in service and the state of the controls, never the ground truth. Each window announces its PC
(`--poste`) and its rank on that PC (`--numero`); the instructor station lists them by cabin and by PC. Command
is taken control by control, with the TAKE COMMAND and SYNCHRO buttons of the conning: several windows share a ship,
and a control a window does not hold is greyed out there (lights, signals and instruments remain usable everywhere). The all-in-one stays a test tool, flagged as such. Each trainee starts these applications
(`_SIMU_ESSAI\Phileas` folder, on this PC or another).
Without options, a welcome screen asks for the server address (127.0.0.1 on the same PC) and port, then the **ship**
(among those the instructor assigned to cabins) and the **window role**: **all-in-one** (chart, conning, controls,
3D bridge with F3; tab bar at the top of the panel, tabs opened over the chart), **conduite** (Conduite tab alone; it
steers), **conning** (full conning: all the tabs; it steers), **3D view** (bridge only, driven by the View tab; rendering level from the Settings button of the top bar),
**ECDIS** (provisional: 2D chart of own ship only, manoeuvring panel and anemometer repeater, until the real ECDIS in
J18), **feux**, **signaux**, **vue**, instruments and bridge devices (one tab each), or several of these tabs in one window
(“Plusieurs onglets”, `--role fe700,feux`); radar: upcoming. Only the all-in-one, conduite, conning and view + conning windows steer; lights can
also be switched from a lights window, signals sounded from a signals window, the 3D view driven from a view window.
From the command line:

```powershell
Phileas-Vue.exe -- --serveur 192.168.1.10 --navire eflexer --role vue3d --poste PONT-1 --numero 2
Phileas-Vue.exe -- --serveur 192.168.1.10 --navire eflexer --role vue_conning
Phileas-Instruments.exe -- --serveur 192.168.1.10 --navire eflexer --role conning
Phileas-Instruments.exe -- --serveur 192.168.1.10 --navire eflexer --role gp170,ds80,rd33
godot --path ..\Phileas -- --navire eflexer --role conning   (development)
```

**Cabin screens and configurator** (0.17.0) — on each screen of the cabin, start Phileas Vue (view screen) or Phileas
Instruments (steering, instruments), then “Écran de cabine” on the home screen (or `--configuration --ecran N`): the
window opens on its monitor and shows a **large number**; full screen or windowed as ticked for its place (F11 toggles). At the instructor station, **Cabines** tab: the
instructor places each screen on the top view of the cabin (officer's eye, distance, orientation, size), names it and
gives its roles (3D view, view + conning, or any tabs), ticks the instruments in service, then **switches** the cabin
to simulation: each window takes its place by itself; view screens form a seamless **panoramic view** (azimuth and
field derived from their place, linked gaze and binoculars). Clicking a screen on the plan makes its number blink on the
real monitor. The configuration is kept by the server (`enregistrements/cabines`), can be saved per cabin and ship type
and exported: next session, each recognised screen (computer name, Windows screen number, resolution; never the IP
address) takes its place again. A missing screen blocks nothing (warning per cabin, in red without a steering screen).

**Traffic** (0.18.0) — at the instructor station, **Trafic et routes** page of the right-hand panel: choose the model, the livery (random by default: two NPC of the same model never look alike), heading and speed, then **Placer sur la carte** and click: the NPC joins the preparation, or the running exercise (set on a straight course at its speed within a few seconds). **Tracer**: each click places a waypoint (drag to move, Del to remove); route settings (first leg speed, departure time, end: stop, loop, vanish, anchor in J14) and waypoint settings (new speed, wait, automatic turn, by radius or rudder angle); **Appliquer** sends the route, **Sans route** leaves the NPC on its heading and speed. The server moves each NPC kinematically (legs and arcs, speed over ground, smooth acceleration, illustrative roll and pitch in the sea state; a collision freezes it like any other ship) and switches its navigation lights on at night and in restricted visibility.

**Real equipment** (0.20.0) — in the configurator (selectable tabs) or on the welcome screen, each unit is a tab:
`navipilot`, `rd50`, `fe700`, `ds80`, `gp170`, `fa170`, `rd33` (0.21.0: wind display modelled on the RD-33),
`zoellner`, `nl95` (groupable roles, e.g.
`--role fa170,gp170`); with `mosaique`, the window's units sit side by side on the screen, without a tab bar
(example configuration `exemple_pupitre_appareils`: 3D view, steering console, navigation console, steering
tablet). Each unit is operated with its own keys (dimming key for night operation); what changes the world (AIS
voyage data, autopilot, lights, signals) goes to the server, logged and replayed; display settings stay in the cabin.

**World areas** (0.25.0) — areas are no longer built in Pytheas: the world (depths, S-57 cells, cabin chart, 3D
scenery, tide and tidal streams) is produced separately by a distinct project, Monde (not published), and a validated
area is dropped as it is into `monde\<area>\` (`zone.toml` and `paquet\`), seen by the instructor station without
restarting the server (notice, in French: `installation/NOTICE_ZONES_NAVIRES.md`). Only the synthetic test area,
`monde\essai`, is in the repository (its `zone.toml`; a package is never versioned). The server publishes the package to the stations: a station on the same PC reads it
in place, a station on another PC (or a tablet) receives it on connection and caches it. The tide follows the exercise
date (`[simulation] debut`, or `--debut`) when the package provides its constants; otherwise, or when the scenario
sets `[environnement] maree_m`, it stays fixed. Scenario settings: `[environnement] rafales` (gust factor, 1.23 by
default; 1: no gusts) and `[[environnement.zones]]` areas (name, `points` as [lat, lon], `vent_noeuds`/`vent_direction_deg`,
`courant_noeuds`/`courant_direction_deg`, `visibilite_milles`, `rafales`, `bordure_m`), which the instructor station
also draws on its chart. **S-57 nautical chart at the instructor station**: in the chart background, under ships and
routes; top right: S-57 or simple chart, day, dusk or night palette, safety depth.

**Downloaded 3D models** (0.18.0) — nothing is downloaded without ETDEL's consent; a received model goes into `modeles_tiers\navires_recus\<model>\` (outside the repository) with its `source.toml` (title, author, link, licence, date; example in `bibliotheque/modeles_tiers_exemple/`) and its import recipe is written in the `[modele_3d]` section of the `navire.toml`; then `python -m pytheas.outils.importer_modele --fiches [ships]` cleans it, scales it to navire.toml, orients it, sets it at its waterline, reduces it (levels of detail), locates its lights and sets its bridge apart, replaced by Phileas's own on the conned ship; the result goes into the ship's folder (`navires\<ship>\modele_importe.glb` and `manifeste.json`, outside the repository). Received wheelhouse consoles (`modeles_tiers\passerelles\<name>\`) are prepared with `python -m pytheas.outils.importer_modele --consoles`. Phileas Vue uses the model when installed (« Réglages » menu, « Modèles 3D téléchargés »; `--modeles-tiers oui|non`), otherwise its generated models.

**Installing a cabin on several PCs**: (1) copy the `_SIMU_ESSAI\Phileas` folder to each PC of the cabin; (2) Windows
firewall: allow Phileas, and Pytheas on the server PC, on **private networks**; (3) the server address is shown at the
instructor station; (4) automatic start is **offered, not installed**: adapt `ecran_cabine.bat` (one line per screen
of the PC) and put a shortcut to it in `shell:startup`; (5) if the server is not there yet, each window waits and
reconnects by itself. Android tablets and phones: Phileas Instruments only, see `installation/NOTICE_ANDROID.md`.

**Provisional ECDIS by OpenCPN** (0.16.0): the server sends each cabin's NMEA to its address (`[nmea]` section of
`config_locale.toml`, port 10110 + n − 1 for cabin n); OpenCPN 5.14.2 (installed separately, https://opencpn.org)
listens to it over UDP and shows the S-57 cells delivered in the area package
(`monde\<area>\paquet\ecdis\ENC_ROOT\`); notice (in French): `installation/NOTICE_OPENCPN.md`.

In development, on a fresh clone, import Godot's resources once (FFT ocean shaders included):
`godot --headless --path ..\Phileas --import`; `construire.bat` does it by itself.

**Conning and tabs** (0.14.0, revised in 0.15.1) — the conning is drawn to the size of its window (touch targets), in
a dark theme, like the mimic panel of real equipment: illuminated buttons (lit when on, dark when off, no status
words), one-word titles, no help text; an alarm makes its tab title flash and a buzzer sound until acknowledged.
**Conduite**: dials for heading (heading only), rate of turn, revolutions and pitch of each shaft line, load gauges,
speeds, then the levers, the helm (rudders coupled or split: SYNCHRO) and the bow thrusters, selected one by one on a
plan of the bow (common order). **Sondeur**: depth forward and aft, under the keel or under the surface, one alarm
threshold, power. **Feux**: the ship seen from above with each light and its sector, the signal mast, one illuminated
button per light, programmes in one press, day shapes. **Pilote**: MANUAL and HEADING modes, set heading (±1, ±10,
ENTER), steering settings. **Signaux**: whistle
(press and hold), short and prolonged blasts, COLREG signals and automatic fog signals; every cabin hears the other
ships' whistles, attenuated and delayed with distance. **Vue**: viewpoint (wheelhouse, bridge wings, forward and aft
mooring stations at the ship's side, port and starboard), gaze (45° sectors, elevation), binoculars, for the ship's 3D views, even on another PC.

Several windows can follow the same ship (3D view on one screen, conning on another): those that steer give orders,
the last one received wins. Each cabin sees the other ships (chart and 3D view). Orders are accepted only once the
exercise is started; pause, acceleration and environment are no longer set from a cabin.

The simulator ships with no scenario: the instructor creates and saves their own (`enregistrements\scenarios`).

| Key | Effect |
|---|---|
| ← → (Shift: by 5°), 0 | Rudder by 1° to port or starboard, rudder amidships |
| ↑ ↓ | KVLCC2: engine telegraph, next position (Full astern to Full ahead); ferries: levers of all shaft lines, 1 % per press, repeated when held |
| R F ; U J | Port lever alone; starboard alone (ferries) |
| G H ; B | Bow thrusters, common control: 10 % to port or starboard; to zero |
| N | Number of bow thrusters in service (215 m ferry: 1, 2 or 3, cycling) |
| M | Manoeuvring panel: transverse speeds at bow and stern, ECDIS predictor settings |
| V | Predictor outlines: show, hide |
| Tab | Top-down console: levers, rudder, thrusters and the 215 m ferry mode selector, mouse-operable too (hidden by default) |
| F2 | Key settings |
| Ctrl + + − 0 | Text size: larger, smaller, default |
| Wheel over a control | Rudder 1° (Shift: 5°), thruster 10 %, telegraph one notch, lever 1 %; up = ahead, to starboard |
| Wheel; + − | Zoom around the cursor (around the ship if it is followed); zoom around the chart centre |
| Right or middle button | Drag: pan the chart |
| C, Home | Follow the ship; show the whole area |
| F11, F1 | Full screen; help |

The test area is fictitious (46° N, 6° W): a channel buoyed in region A on 090, islands, a coast, a rocky
shoal with its cardinal marks. Dredged channel and shoals since 0.10.0. The station shows `À TERRE` (on land), `HORS ZONE` (out of area) and
`ÉCHOUAGE` (aground). Port de la Rade with quays, fenders, dolphins and turning basin since 0.13.0.

**Contacts** (0.13.0) — a contact that would really damage the ship **freezes** it, as an exercise is stopped on a
real simulator: grounding (a hull point below the bottom, squat and heel included, at any speed), collision between
two ships (both frozen), fender loaded beyond its rated energy, bare quay, pier head or dolphin without fender hit. The
frozen ship keeps its position and heading, its orders are refused, its cabin shows the cause; the rest of the world
carries on. The instructor **releases** it (it restarts from its position, at rest). Fenders are physical (elastic,
damped reaction, friction): a normal berthing compresses them without damage. A buoy hit is only logged. No damage
model.

**Bow thrusters** (0.13.0) — a single control for all thrusters **in service** (−100 to +100 %, by 1 %), and a selector
of the number in service (215 m ferry: 1, 2 or 3; 100 m ferry: 1); those out of service do not push. The conning shows the
common order, the number in service and the total thrust.

**Configurable keys** — F2 opens the key table: pick an action (mouse, or ↑ ↓ ← → and Enter), press the new
key; a conflict is reported; Ctrl + Backspace twice restores the defaults. Letters are taken by their place on the
keyboard (AZERTY as QWERTY). The table is kept in Phileas's data (`touches.cfg`), like the state of the top-down
console (`pupitre.cfg`).

**Engines and levers** — on every ship, the shaft speed follows the order with the engine dynamics; shaft speeds
and pitches are signed (astern side in orange on the conning display), actual next to ordered.
- **KVLCC2**: reversible slow-speed two-stroke, direct drive, notched telegraph from Full astern to Full ahead. To
  reverse, the engine stops, the propeller windmills, braking air slows it below 30 % of rated speed, then starting
  air restarts it the other way. The conning display shows the **starting air pressure** in bar (receivers at
  30 bar, alarm at 15 bar, start refused below 10 bar; 12 starts from full receivers, engine at rest) and the
  compressors, which recharge them; `AIR BAS` (low air) and `LANCEMENT REFUSÉ` (start refused) alarms on the
  conning display and in the chart banner.
- **Ferries**: one **continuous lever** per shaft line, from −100 % (full astern) to +100 % (full ahead) in 1 %
  steps (keys, wheel, slider or ±1 buttons). Hiroshima ferry: the lever orders the shaft speed, reversed by Okuda's
  law. 215 m ferry: in **combinator mode**, the combinator derives shaft speed and pitch from the lever; in
  **manoeuvring mode**, the shaft speed stays constant and the lever sets the pitch (reversed pitch astern); mode
  selector on the console (Tab); feathering in 90 s; load limited by the available torque.

**Roll** (0.9.0) — the played ships (KVLCC2, Hiroshima ferry, 215 m ferry) roll: inward heel when the rudder is put
over, then outward heel in a steady turn, heel under a beam wind, damped return at the ship's natural roll period. The
conning display shows the **heel** next to the rate of turn (“gîte 3,2° Td”). Model of Okuda et al. (2019); stability
data of the KVLCC2 (SIMMAN 2008) and of the Hiroshima ferry published, 215 m ferry estimated.

**Shallow water** (0.10.0) — in shallow water the ship keeps her course better and turns less readily: hull derivatives, wake, thrust deduction and resistance are corrected for the water depth under the hull (formulas of Kijima, Ankudinov, Amin & Hasegawa and Lackenby), below four draughts; deeper, nothing changes. Squat follows Barrass's formula. The conning display shows the **depth**, the **under-keel clearance** (echo sounder shallow alarm at 6 m by default, another default with Phileas's `--seuil-hsq` option) and the **squat**; a negative clearance raises the `ÉCHOUAGE` alert. The chart tints the shoals and draws depth contours, the dredged channel and soundings. The test area now has an entirely fictitious bathymetry: 18 m bar across the entrance, Chenal de la Rade dredged to 30 m, 32 m roadstead, banks and shoals for each ship.

**3D bridge** (0.11.0) — F3 switches from the chart to the bridge of the played ship: fixed viewpoints in the
wheelhouse and on both bridge wings (F5, F6, F7), 360° look-around with the mouse or the keyboard, mouse wheel for
binoculars. The wheelhouse is glazed (mullions, console), the wings are open; the bow is readable through the windows
(forecastle, foremast, deck). Sea, sky and sun follow the exercise time (day, twilight, night), fog follows the
visibility set in the environment panel; buoy, pierhead, leading and lighthouse lights flash with their character and
are seen only within their range. A mini-chart (the 2D chart, F4) and the top-view console (Tab) open as overlays; the
conning display stays on the right. The test area has a fictitious port (basin, quays, fenders, leading lights).
Launcher option `--rendu compatibilite` for modest graphics cards.

**Realistic ships and improved 3D view** (0.15.0) — ships are generated by the code to the scale of their description
(no third-party model in 0.15.0; received models came later): real hull forms, superstructures, funnel, masts, boats, deck fittings and windows; E-Flexer
class ferry, KVLCC2 tanker and 100 m ferry, in liveries without ship or company names or logos (0.15.1), set in the
`[apparence]` section of their navire.toml. Their navigation lights follow the published state,
seen within their sector and range; the manoeuvring light comes on with the whistle. Three rendering levels, chosen on
the welcome screen or with `--rendu`: `compatibilite` (default, any PC), `standard` and `eleve` (shadows, reflections;
Phileas then restarts once with the Forward+ renderer). New sea (waves, reflections, shallows), wake foam, sky with
clouds, moon in its phase and stars; detailed terrain, breakwaters, quays, buildings and landmarks; full-size IALA
buoys; binoculars icon; movable and resizable mini-map; furnished wheelhouse, red-lit at night.

**ECDIS predictor** — the server simulates the real world live and computes no fast-time prediction. The station
draws an ECDIS predictor: ship outlines extrapolated at constant ground speed, drift and rate of turn, over 3 min
every 30 s by default; duration, interval and **curved vector** (off by default) are set in the manoeuvring panel
(M), and V shows or hides the outlines. As on a real ECDIS, it only sees a helm or engine order once the ship
answers it. The chart keeps the straight 6-min ground vector; the manoeuvring panel also gives the transverse
speeds at bow and stern.

**Wind and current** — uniform over the area outside the areas drawn by the instructor, set on the fly at the instructor station (environment panel) or from the start
by the `[environnement]` section of the scenario: wind by the direction it comes from, current by the
direction it sets to, true directions. A change made at the station is applied progressively, over 60 s of
simulated time (a ship enters a current, it does not appear at once); the indicator at the top right of the
chart recalls the values in force.

**Session logs and replay** — each exercise started by the launcher or with `--scenario` writes a folder
`enregistrements\sessions\YYYY-MM-DD_hhmmss_<scenario>\` (kept until the instructor deletes them): `session.json` (versions,
fingerprints, settings), a copy of the scenario, `journal_ordres.jsonl` (orders and environment settings with
their step number), `trace_etats.csv` (one line per second), `anomalies.jsonl` (non-finite computation,
exceptions, real-time delays, refused messages, alerts), `serveur.log`, `lanceur.log` and `poste.log`. The
session replays bit for bit, and any deviation is located:

```powershell
python -m pytheas.outils.rejouer derniere
```

**Server alone** — for a station on another PC, or for testing:

```powershell
python -m pytheas.serveur --preparation my_exercise --instructeur        what the launcher does
python -m pytheas.serveur --scenario my_exercise                         exercise started at once, no instructor
python -m pytheas.serveur --scenario my_exercise --port-tcp 0 --port-udp 0 --acceleration 5 --pause
```

The server prints `PRET tcp=<port> udp=<port>` when it accepts stations (ports 47300 and 47301 by default,
0: any free port) and stops with Ctrl+C. Exit codes: 0 normal, 1 physics loop error, 2 invalid options,
scenario or port. `--preparation [scenario]`: exercise in preparation, prepared and started from the instructor
station; `--instructeur`: the server opens the instructor station and stops when it closes. Without
`--scenario`, `--preparation` or `--instructeur`, it keeps the milestone J0 mode (test world and step timing report).
`--sans-journaux` writes no session folder.
It only listens on this PC (127.0.0.1); for stations on the network, use `--ecoute 0.0.0.0`, and Windows
will then ask for permission to open these ports in its firewall. The station is started separately:

```powershell
python -m pytheas.serveur --preparation --instructeur --ecoute 0.0.0.0
godot --path ..\Phileas -- --serveur 192.168.1.20 --navire eflexer
```

Each PC sets the server address and default ports in `config_locale.toml` (a copy of
`config_locale.exemple.toml`, never versioned).

**Test bench** — KVLCC2 turning and zig-zag trials (L7 model and full scale), compared with the published
values and the IMO criteria, with a report and its charts in `enregistrements\rapports\`:

```powershell
python -m pytheas.banc_essais --navire kvlcc2 kvlcc2_l7 --rapport --tracer
```

Full report: every ship of the library, manoeuvring trials and milestone J4 trials (stopping, astern,
engines and starting air, controllable-pitch modes, turning on the spot, low speed), in a single Markdown report
(summary, compliance tables, trajectories and time series, references). Progress is displayed; `--navire` and
`--essais` narrow the campaign (e.g. `--navire kvlcc2 --essais arret machine`):

```powershell
python -m pytheas.banc_essais --complet --rapport --tracer --sortie enregistrements\rapports\banc
```

**Ship data sheets** (0.12.0) — one four-page A4 PDF manoeuvring sheet (in French) per ship of the library that can be
conned (0.26.0: all of them, the 12 received ships included; not the test-bench models), in the spirit of
the IMO manoeuvring documents (pilot card, wheelhouse poster, manoeuvring booklet, Res. A.601(15)): a summary page
(dimensions, silhouettes and blind zone ahead, speeds, turning circles, stopping), then speeds per telegraph or lever
setting, engine response and reversing times, starting air, rudders and thrusters, turning circles at service and
manoeuvring speed, crash stop and coasting stop, 10°/10° and 20°/20° zig-zags, shallow water (h/T = 2, 1.5, 1.2) and
squat. The profile and top views come from the ship's 3D model (once, `godot --path ..\Phileas res://navires3d/vitrine.tscn -- --vues`; otherwise a simple outline). Every value is recomputed by the simulator at each generation; estimates are flagged ESTIME, and the whole
sheet of an estimated ship is. Simulator values, fictitious area: **not for navigation**. Files `fiche_<ship>.pdf` (from a few
tens of seconds to a few minutes per ship):

```powershell
python -m pytheas.banc_essais --fiches --sortie enregistrements/fiches             # all the ships
python -m pytheas.banc_essais --fiches --navire ferry_215 --sortie enregistrements/fiches
Pytheas.exe banc_essais --fiches                                                     # from the executable
```

## 6. Architecture

```
        SIMULATION SERVER (Python, headless)
  scenario · environment · ships (force modules → 6-DOF RK4)
  traffic · sensors · recorder · radar (separate process, upcoming)
                         │  TCP (session, orders) · UDP (states, NMEA)
     ┌───────────────┬───┴───────────┬──────────────────┐
  Phileas Vue     Phileas         Instructor         OpenCPN
  (3D view,       Instruments     station            (provisional ECDIS,
  all-in-one      (conning,                          NMEA)
  test window)    equipment)
     └──────── Godot clients (..\Phileas project) ──┘

  Gnomon: USB joystick read by Phileas (upcoming)
```

| Folder | Content |
|---|---|
| `pytheas/commun/` | Types (`EtatNavire`, `Commandes`, `Efforts`, `EnvironnementLocal`, module contract), geodesy (`geo.py`), network protocol (`protocole.py`, specification `PROTOCOLE_RESEAU.md`, example frames `exemples_protocole/`), library, area, local configuration, paths |
| `pytheas/serveur/` | RK4 integrator, world, real-time loop, networking (`reseau.py`) and state publication, session logs (`journaux.py`); `physique/`: registry and force modules (including `machine.py`, four-quadrant propeller `quatre_quadrants.py`, `vent.py`); `environnement/`: wind and current, instructor areas, tide, gusts; `capteurs/`: instrument measurements; `trafic/`: kinematic traffic ships; `scenario/`: exercise loaded from a scenario |
| `pytheas/serveur/navire.py` | Ship assembly (masses, added masses, modules) from `navire.toml` |
| `pytheas/lanceur/` | Launcher: server, then station; `python -m pytheas` dispatches to launcher, server or bench |
| `pytheas/banc_essais/` | Scripted manoeuvres (turning, zig-zag; milestone J4 stopping, astern, low-speed and starting-air trials, `arriere.py`), IMO quantities, report, full report (`rapport_complet.py`, `essais_j4.py`), ship data sheets in PDF (`fiches.py`, `fiches_pdf.py`) |
| `pytheas/outils/` | Test area generator (`zone_essai.py`), reading and rendering of S-57 cells for the instructor station, OpenCPN configuration, 3D model import and ship estimation, session replay (`rejouer.py`) |
| `..\Phileas` (neighbouring repository) | Godot 4.7 project: `socle/` (`repere.gd`, the only frame conversion; `unites.gd`; ECDIS predictor `predicteur_ecdis.gd`), `reseau/` (protocol client, strict JSON reader `json_strict.gd`), `poste/` (cabin: 2D chart, conning, equipment, instruments, 3D view, controls, manoeuvring and environment panels), `instructeur/` (instructor station), `navires3d/` (3D ship models) |
| `monde/`, `navires/` | One folder per validated area (`zone.toml`, `paquet/` never versioned; only `monde/essai` is in the repository) and per ship (`navire.toml`); the built `_SIMU_ESSAI\Pytheas` folder ships without them (`installation/NOTICE_ZONES_NAVIRES.md`) |
| `bibliotheque/` | Cabin examples, third-party model card example |
| `installation/` | Installation of the dependencies and of Godot, build of the executables |

**Network protocol, version 1.** A TCP session (port 47300, one JSON line per message) carries the handshake, the
world description, the orders and the environment settings, each acknowledged by its id; states go over
UDP (port 47301, one JSON datagram) to each subscribed station, states at 10 Hz. The
specification is authoritative in `pytheas/commun/PROTOCOLE_RESEAU.md`; its example frames are read bit for
bit the same way by the server and by Phileas.

Identifiers and comments are in French, as is the user interface.

**Force module contract.** Everything that evolves lives in the ship state (`eta`, `nu`, `actionneurs`,
`discrets`, `aleas`), never inside a module; a module provides pure functions (`derivees`, `efforts`,
`maj_discrete`) and publishes its intermediate quantities in a context read by the following modules.
The evaluation order is fixed by the registry: shallow water, engine, propellers, rudders, hull, bank
effect, side thrusters, wind, roll, anchoring, contacts.

**Equations of motion.** Rigid body on the velocity over ground ν, added mass and hydrodynamic forces on
the velocity relative to the water ν_r = ν − ν_c:
M_RB·ν̇ + C_RB(ν)·ν + M_A·ν̇_r + C_A\*(ν_r)·ν_r = τ, with C_A\* reduced to the MMG terms (no explicit Munk
moment). The state is 6-DOF from the start; degrees of freedom that are not yet enabled (3-DOF first) are
frozen at exactly zero.

## 7. Conventions

- **Units:** SI internally; nautical display (knots, degrees, nautical miles and decimals of a mile; metres for draught, depth and distance to the quay; no cables).
- **Positions:** WGS84 for every position displayed, entered or exchanged (degrees and decimal minutes).
- **Computation plane:** Lambert Manche, a single plane for the whole Channel (Lambert conformal conic with two
  standard parallels on WGS84, 48°50' N and 50°40' N, origin 49°45' N 1°20' W). The meridian convergence γ is
  applied: grid heading ψ_g = ψ − γ, γ > 0 when
  grid north is east of true north.
- **Frames:** origin O at mid-Lpp, on the centreline, at the waterline at rest; ship frame x forward,
  y starboard, z down; computation frame grid North–East–Down; zyx Euler angles.
- **Signs:** K > 0 heels to starboard; M > 0 bow up; N > 0 and r > 0 turn to starboard; rudder δ > 0
  to starboard.
- **Godot:** X = East, Y = up, Z = South; `rotation.y = −ψ_g`; the conversion is written only once.
- **Vertical references:** soundings and tide on chart datum; heights in NGF-IGN69.

## 8. Determinism and real time

- Fixed 20 ms step, 4th-order Runge-Kutta; simulation time = step number × 20 ms.
- Each command is applied at the start of a step and logged with its number.
- One random generator per subsystem and per ship, derived from the scenario seed; its state is part of
  the saved state. Same initial conditions and same commands give the same trajectory, bit for bit.
- Physics loop in a dedicated thread, paced on the high-resolution clock, catching up on late steps:
  simulation time does not drift. Acceleration from ×1 to ×20, pause.

## 9. Data, sources and attributions

**No third-party data is versioned.** World data (charts, depths, scenery, tide) is credited by the Monde project,
which produces the areas, and in the clients' « À propos » (about) screen; **not for navigation**.

Every ship characteristic has a source cited in its file; an unpublished value is marked `ESTIME`
(estimated) with its method.

Received 3D models (ships, bridge consoles): never versioned nor published; title, author, link and licence of each in
its `source.toml` (`modeles_tiers/`), import recipe in the `[modele_3d]` section of the `navire.toml`; credits in the
« À propos » screen.

Cabin instruments drawn in the visual language of the OpenBridge Design System — OpenBridge Web Components v1.0.1
(OpenBridge Components AS, Ocean Industries Concept Lab / AHO), Apache-2.0 licence,
https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents; redrawn in Godot, no file reused.

Stars of the 3D view (`Phileas/poste/vue3d/etoiles.json`): HYG Database v4.4, David Nash (astronexus),
https://codeberg.org/astronexus/hyg, CC BY-SA 4.0 licence (https://creativecommons.org/licenses/by-sa/4.0/); extract
down to magnitude 6 by `pytheas/outils/catalogue_etoiles.py`, under the same licence.

Sea (FFT ocean): GodotOceanWaves add-on by Ethan Truong (2Retr0), MIT licence,
https://github.com/2Retr0/GodotOceanWaves — reused and adapted in `..\Phileas\addons\godot_ocean_waves` (with the
Stockham FFT of OTFFT, Takuya Okahisa, MIT licence).

The test area (`monde/essai/`) is entirely fictitious, produced by
`python -m pytheas.outils.zone_essai`: it represents no real place and is not for navigation.

## 10. Trademarks

Kongsberg, K-Sim, Furuno (FA-170, FE-700, RD-50, DS-80, GP-170), Sperry Marine (NAVIPILOT), Zöllner, Glamox, Aqua
Signal, Wärtsilä, ISSIMS, Google, Stena and DFDS are cited as references; these names are trademarks of their
respective owners. Simulated equipment reproduces the look and interface logic of real units, redrawn, without logo
or type-approval marking. Real ships and liveries used (private repository, personal use) remain trademarks of their owners.

## 11. Licence

The licence of Pytheas has not been chosen yet. Until then, the repository contains no `LICENSE` file:
the code remains protected by copyright (ETDEL, all rights reserved).

## References

### Documents used
- Yasukawa H., Yoshimura Y. (2015). *Introduction of MMG standard method for ship maneuvering predictions.* J Mar Sci Technol 20:37–52.
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control.* Wiley.
- Karney C. F. F. (2011). *Transverse Mercator with an accuracy of a few nanometers.* Journal of Geodesy 85.
- Snyder J. P. (1987). *Map Projections — A Working Manual.* USGS Professional Paper 1395.
- Moritz H. (1980). *Geodetic Reference System 1980.* Bulletin Géodésique 54.
- Fujiwara T., Ueno M., Ikeda Y. (2005). *A new estimation method of wind forces and moments acting on ships on the basis of physical component models.* J. JASNAOE 2:243–255.
- Smogeli Ø. N. (2006). *Control of Marine Propellers: From Normal to Extreme Conditions.* PhD thesis, NTNU (four-quadrant propeller).
- Yoshimura Y., Nakao I., Ishibashi A. (2009). *Unified mathematical model for ocean and harbour manoeuvring.* MARSIM 2009.
- Okuda R., Yasukawa H. et al. (2019, 2021). 100 m twin-screw ferry: MMG coefficients and free-running tests (equivalent single rudder model; 4-DOF coupled roll, 29:477–482). Conf. Proc. JASNAOE 28:511–516, 29:477–482, 32:479–484.
- SIMMAN 2008 — *MOERI Tanker KVLCC2, Geometry and Conditions* (GM, roll radius of gyration). FORCE Technology.
- Yasukawa H., Hirata N., Tanaka S., Ito S. (2011). Manoeuvring forces of a twin-propeller twin-rudder ship with a bow thruster (in Japanese). J. Japan Inst. Navig. 125:209–219.
- Kijima K., Nakiri Y., Tsutsui Y., Matsunaga M. (1990). *Prediction method of ship manoeuvrability in deep and shallow waters.* MARSIM & ICSM 90; Ankudinov V. et al. (1990), same conference; Amin O. M., Hasegawa K. (2010), JASNAOE (shallow-water corrections).
- Taimuri G., Matusiak J., Mikkola T., Kujala P., Hirdaris S. (2020). *A 6-DoF maneuvering model for the rapid estimation of hydrodynamic actions in deep and shallow waters.* Ocean Engineering 218, 108103.
- Barrass C. B. (2004). *Ship Squat and Interaction*; Serban P. S., Panaitescu V. N. (2016), *Comparison between formulas of maximum ship squat*, Scientific Bulletin of Naval Academy XIX(1):105–111.
- Lackenby H. (1963). *The effect of shallow water on ship speed.* Shipbuilder and Marine Engine-Builder 70 (in the form of the ITTC procedures).
- Godot Engine — documentation and official releases. https://docs.godotengine.org · https://github.com/godotengine/godot/releases
- NMEA — *NMEA 0183 Interface Standard*, v4.11; IEC 61162-450 ed. 2 (2018), *Maritime navigation and
  radiocommunication equipment and systems – Digital interfaces – Part 450: Multiple talkers and multiple listeners –
  Ethernet interconnection* (format of the server's NMEA datagrams).
- ITU — Recommendation ITU-R M.1371-5 (2014), *Technical characteristics for an automatic identification system* (AIS
  messages 1 and 5).
- IHO — S-57 ed. 3.1, *IHO Transfer Standard for Digital Hydrographic Data* (vector charts of the test area);
  ISO/IEC 8211.
- OpenBridge Design System — OpenBridge Web Components v1.0.1, Apache-2.0.
  https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents
- OpenCPN 5.14.2 — free navigation software (GPL-2.0), https://opencpn.org (provisional ECDIS, installed separately).

- IMO — COLREG 1972, rules 20 to 30 (lights and shapes of traffic ships, 0.18.0); Khronos Group — *glTF 2.0 Specification* (2021); ISO/PAS 17506:2012 (COLLADA 1.5) (3D model import chain, 0.18.0).
- IHO — S-57 ed. 3.1, *IHO Transfer Standard for Digital Hydrographic Data* (structure, object catalogue); IHO — S-52, *Specifications for Chart Content and Display Aspects of ECDIS* (day, dusk and night colours, read from s57data/chartsymbols.xml of OpenCPN 5.14.2) (0.19.0).
- Mapbox — earcut (triangulation, ISC licence, algorithm rewritten in `pytheas/outils/triangulation.py`) (0.19.0).
- Furuno — manuals *FA-170* (OME-44900-G), *FE-700* (OME-23660-U2), *RD-50* (OME-44530-D6), *DS-80* (OME-72470-R), *GP-170* guide (OSE-44820-C); Sperry Marine — *NAVIPILOT 4000 Heading Control System, Installation and Operation Manual* (5001916 Rev B, 2010); ZÖLLNER Signal GmbH — *Signal Automaton 10+SGA* and *6+S* data sheets; Glamox / Aqua Signal — *NL95 Navigation Light Control* data sheet: look and interface logic summarised, nothing is copied (0.20.0).

### Useful documents
- IMO — Resolution MSC.137(76), *Standards for ship manoeuvrability*; MSC/Circ.1053.
- Kongsberg — *K-Sim Navigation*, brochure.
- ISSIMS GmbH (Rostock-Warnemünde) — manoeuvre planning by fast-time simulation: transverse speeds at bow and
  stern in a manoeuvring panel.
- Benedict K. et al. (2014). *Simulation Augmented Manoeuvring Design and Monitoring – a New Method for Advanced Ship Handling.* TransNav 8(1).
- SHOM — *Références Altimétriques Maritimes*, Licence Ouverte 2.0. https://www.data.gouv.fr/datasets/references-altimetriques-maritimes
- IGN — LiDAR HD, BD TOPO, BD ORTHO, Licence Ouverte 2.0. https://geoservices.ign.fr
- OpenStreetMap — `seamark:*` tagging, ODbL. https://www.openstreetmap.org/copyright
- DNV-ST-0033 — *Maritime simulator systems.*
- IACS — UR M61, *Starting arrangements of internal combustion engines* (number of air starts).
- IMO — Resolution MSC.232(82), *Performance standards for ECDIS*.

- Fossen T. I. (2021). *Handbook of Marine Craft Hydrodynamics and Motion Control*, 2nd ed., Wiley, ch. 10 and 12 (line-of-sight guidance); PythonVehicleSimulator (T. I. Fossen, MIT), read, no code reused.

---

*Pytheas — ETDEL 2026 — licence to be decided*
