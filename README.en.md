<!-- ETDEL © 2026 — Pytheas overview (English translation; the French README is authoritative) -->
<div align="center">

# Pytheas — ship bridge and manoeuvring simulator

**Physics first: a ship that answers like the real one, then the bridge around it.**

![Version](https://img.shields.io/badge/version-0.2.1-2ea44f)
![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![Godot](https://img.shields.io/badge/Godot-4.7-478CBF?logo=godotengine&logoColor=white)
![numpy](https://img.shields.io/badge/numpy-RK4%206DOF-013243?logo=numpy&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-4a4a4a)
![Licence](https://img.shields.io/badge/licence-to%20be%20decided-lightgrey)
![Status](https://img.shields.io/badge/status-J1%20closed-orange)

</div>

[Français](README.md) · **English**

---

> [!NOTE]
> **Milestone J1 (KVLCC2 in deep water) is closed: there is no playable station yet.** The first ship
> runs in the test bench (MMG model: hull, propeller, rudder) and is compared with published values:
> 18 quantities out of 20 within tolerance, all IMO criteria met; the two remaining deviations (turning
> to starboard at full scale) are recorded. The first playable 2D station arrives at milestone J1b.

Pytheas is a bridge and manoeuvring simulator for merchant ships, inspired in the way it works by
professional simulators (their functions, not their names or interfaces). A **headless simulation
server**, written in Python, computes everything: ship physics, environment, sensors, radar, manoeuvring
predictors, scenarios. **Display clients**, written with Godot 4, show the bridge and send the controls,
on one or several screens, on one or several PCs.

Technical principle: **Python computes, Godot displays.** Everything goes through the network, even on a
single PC.

Current version: 0.2.1 — the release history is in [CHANGELOG.md](CHANGELOG.md) (in French).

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
| **Phileas** | The conning station (Godot 4, `phileas/` folder): bridge view, ECDIS, radar, conning, controls | Phileas Fogg, Jules Verne's traveller: the one at the helm |
| **Gnomon** | The hardware console (wheel, levers, servomotors, firmware), in a separate repository | The instrument Pytheas used to measure latitude |

First planned area: Calais. Validation ship: KVLCC2. First played ship: E-Flexer class ferry.

## 2. Progress

| Milestone | Content | Status |
|---|---|---|
| **J0 Foundations** | 6-DOF state, module contract, RK4, real-time loop, geodesy, `navire.toml` format, Godot skeleton | **delivered (0.1.0)** |
| **J1 KVLCC2 in deep water** | MMG hull, propeller, rudder; turning circle and zig-zag compared with published values | **delivered (0.2.1)**: 18/20 within tolerance, 2 deviations recorded |
| J1b Minimal 2D station | Network protocol v0, all-in-one 2D station, synthetic test area, launcher | upcoming |
| J2 to J5 | Full test bench, roll, low speed and 4 quadrants, E-Flexer ferry | upcoming |
| J6 and beyond | First complete station, environment, anchoring, sensors, replay, real Calais, radar, 3D, traffic, instructor, multi-screen, Gnomon | upcoming |

Each milestone delivers a usable, tested version; the physics is validated by quantified trials before
any change to the display.

## 3. Requirements

- Windows 10 or 11, 64-bit (the Python code also runs on Linux, except Windows-specific functions).
- **Python 3.13 or later, 64-bit** (developed with Python 3.14).
- **Godot 4.7.2**, standard version (GDScript): installed by the supplied script (§ 4).
- Git.

## 4. Installation

**Python** — from the repository root:

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
pip install -e ".[serveur,outils,banc,gnomon,dev]"
```

Dependencies are declared by use in `pyproject.toml`: `serveur` (simulation), `outils` (area workshop:
rasterio, pyogrio, pyproj, shapely, requests, laspy), `banc` (report charts), `gnomon` (console serial
port), `dev` (development tools). The core only uses numpy.

**Godot** — double-click `installation\installer_godot.bat`, or:

```powershell
installation\installer_godot.bat
```

The script downloads Godot 4.7.2 from the official release page (github.com/godotengine/godot), checks
its SHA-512 checksum, installs it in `%LOCALAPPDATA%\Programs\Godot\` without administrator rights, and
creates the `godot` command, the `GODOT_PYTHEAS` user variable and a Start menu shortcut. It can be run
again safely. `installer_godot.bat modeles` also installs the Godot export templates (about 1 GB), needed
to build the executables.

**Executables** — no published release contains a compiled file. From milestone J1b, the server is
built with PyInstaller and Phileas with the Godot export for Windows; the procedure will be described here.

## 5. Usage

At milestone J0, the server runs its real-time physics loop on a test world and reports how well the
step is kept:

```powershell
python -m pytheas.serveur --duree 10
python -m pytheas.serveur --duree 5 --acceleration 20
```

The test bench runs the KVLCC2 turning and zig-zag trials (L7 model and full scale), compares them with
the published values and the IMO criteria, and writes a report with its charts to
`enregistrements/banc_essais/`:

```powershell
python -m pytheas.banc_essais --navire kvlcc2 kvlcc2_l7 --rapport --tracer
```

The station skeleton opens with:

```powershell
godot --path phileas
```

Areas, scenarios, networking and the 2D station arrive at milestone J1b. The server will then use local
TCP and UDP ports: Windows will ask for permission to open them in its firewall.

## 6. Architecture

```
        SIMULATION SERVER (Python, headless)
  scenario · environment · ships (force modules → 6-DOF RK4)
  sensors · radar and predictor (separate processes) · recorder
                         │  TCP (commands) · UDP (states, measurements, radar video)
     ┌───────────────┬───┴───────────┬────────────────┬──────────────┐
  Phileas         Phileas         Instructor      Supervision    Gnomon
  all-in-one      3D view,        station         (Python)       gateway
  (1 screen)      instruments     and replay                     (Python)
     └──────── Godot clients (phileas/ project) ────┘
```

| Folder | Content |
|---|---|
| `pytheas/commun/` | Types (`EtatNavire`, `Commandes`, `Efforts`, `EnvironnementLocal`, module contract), geodesy (`geo.py`), random generators, library |
| `pytheas/serveur/` | RK4 integrator, world, real-time loop; `physique/`: registry and force modules |
| `pytheas/serveur/navire.py` | Ship assembly (masses, added masses, modules) from `navire.toml` |
| `pytheas/banc_essais/` | Scripted manoeuvres (turning, zig-zag), IMO quantities, report |
| `pytheas/outils/`, `pytheas/passerelle_gnomon/` | Area workshop, console gateway (upcoming) |
| `phileas/` | Godot 4.7 project: `socle/repere.gd` (the only frame conversion), `poste/` |
| `bibliotheque/` | Ships (`navires/<ship>/navire.toml`), areas, scenarios, stations |
| `installation/` | Godot installation |

Identifiers and comments are in French, as is the user interface.

**Force module contract.** Everything that evolves lives in the ship state (`eta`, `nu`, `actionneurs`,
`discrets`, `aleas`), never inside a module; a module provides pure functions (`derivees`, `efforts`,
`maj_discrete`) and publishes its intermediate quantities in a context read by the following modules.
The evaluation order is fixed by the registry: shallow water, engine, propellers, rudders, hull, side
thrusters, wind, anchoring, contacts.

**Equations of motion.** Rigid body on the velocity over ground ν, added mass and hydrodynamic forces on
the velocity relative to the water ν_r = ν − ν_c:
M_RB·ν̇ + C_RB(ν)·ν + M_A·ν̇_r + C_A\*(ν_r)·ν_r = τ, with C_A\* reduced to the MMG terms (no explicit Munk
moment). The state is 6-DOF from the start; degrees of freedom that are not yet enabled (3-DOF first) are
frozen at exactly zero.

## 7. Conventions

- **Units:** SI internally; nautical display (knots, degrees, metres, cables, nautical miles).
- **Positions:** WGS84 for every position displayed, entered or exchanged (degrees and decimal minutes).
- **Computation plane:** local transverse Mercator for each area (area centre, scale factor 1, GRS80),
  6th-order Krüger series. The meridian convergence γ is applied: grid heading ψ_g = ψ − γ, γ > 0 when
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

Pytheas only uses open data: IGN (Licence Ouverte 2.0), SHOM under Licence Ouverte 2.0, OpenStreetMap
(ODbL, © OpenStreetMap contributors) and its author's own measurements. **No third-party data is
versioned**: area packages are built locally by the area workshop from the downloaded sources. No
commercial SHOM product is used. Source credits are displayed by the clients.

Every ship characteristic has a source cited in its file; an unpublished value is marked `ESTIME`
(estimated) with its method.

## 10. Trademarks

Kongsberg, K-Sim, Furuno, Sperry, Wärtsilä, Google, Stena and DFDS are cited as references; these names
are trademarks of their respective owners. Pytheas uses no logo or livery of any real company; its ships
have generic names ("E-Flexer class ferry").

## 11. Licence

The licence of Pytheas has not been chosen yet. Until then, the repository contains no `LICENSE` file:
the code remains protected by copyright (ETDEL, all rights reserved).

## References

### Documents used
- Yasukawa H., Yoshimura Y. (2015). *Introduction of MMG standard method for ship maneuvering predictions.* J Mar Sci Technol 20:37–52.
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control.* Wiley.
- Karney C. F. F. (2011). *Transverse Mercator with an accuracy of a few nanometers.* Journal of Geodesy 85.
- Moritz H. (1980). *Geodetic Reference System 1980.* Bulletin Géodésique 54.
- Godot Engine — documentation and official releases. https://docs.godotengine.org · https://github.com/godotengine/godot/releases

### Useful documents
- IMO — Resolution MSC.137(76), *Standards for ship manoeuvrability*; MSC/Circ.1053.
- Kongsberg — *K-Sim Navigation*, brochure.
- SHOM — *Références Altimétriques Maritimes*, Licence Ouverte 2.0. https://www.data.gouv.fr/datasets/references-altimetriques-maritimes
- IGN — LiDAR HD, BD TOPO, BD ORTHO, Licence Ouverte 2.0. https://geoservices.ign.fr
- OpenStreetMap — `seamark:*` tagging, ODbL. https://www.openstreetmap.org/copyright
- DNV-ST-0033 — *Maritime simulator systems.*

---

*Pytheas — ETDEL 2026 — licence to be decided*
