---
name: public-simulateur
description: Pytheas audience is professional mariners — the user (merchant navy officer) and his fellow officers; target level is professional like Kongsberg K-Sim, not a game
metadata:
  type: user
---

The user (ETDEL) is a professional merchant navy officer; Pytheas is for him and will be shown to his friends, also merchant navy officers (29/10/2026). Motto: **« on joue le vrai »** (29/10/2026). It must be **professional, like K-Sim**: realistic ship shapes and liveries, real bridge viewpoints and sightlines, instruments as on a real bridge, the cabin reading the world only through its instruments.

**How to apply:** judge every visual and every instrument with a professional mariner's eye; no game-like shortcuts, gimmicks or truth overlays in cabins; when unsure, follow how a real bridge or K-Sim does it.
No explanatory text on instrument screens (29/10/2026: « on est des marins, on s'en doute ») — show values, modes and controls only, as on real equipment.
Buttons behave like real ones: no « allumé/éteint » text — a button glows (in the light's colour) when on and stays dark when off.
Screens are synoptics like on a real ship: no rule numbers (« règle 23 »), no reminders, no scale or click hints, minimal labels.
No status-light row in the conning; pause shown in the top status bar. Alarms: the tab concerned blinks and a buzzer sounds until acknowledged. Bow thrusters: choose WHICH thrusters are in service (they act differently by position), single common order for those in service.
Each instrument shows only what the real one shows: a compass shows heading only (never COG); COG belongs to the GPS.
Echo sounder spec (29/10/2026): depth forward and aft, below keel or below surface (selectable; manual draught entry when below surface), one alarm threshold, on/off — nothing else.
Instruments ON/OFF (29/10/2026): every display has an on/off switch; displays only RECEIVE NMEA — the sensors (i.e. the server) emit it. AIS: the cabin emits nothing itself — everything is computed by the server; the cabin only sets the transponder in service or not and the navigational status; in service, the server broadcasts the ship's AIS data to the other stations, otherwise not.
Autopilot (29/10/2026): it handles heading only — no COG marker on its compass (the ECDIS computes COG with drift). To fix in J9a, with the pilot tuning (overshoot ~8°, slow integral windup seen in the user's session).
Units (29/10/2026): no cables (encablures) anywhere — distances in nautical miles with decimals; metres only where usual on board (draught, depth, distance to quay).
