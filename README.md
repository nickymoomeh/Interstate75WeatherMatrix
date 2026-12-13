# Interstate75WeatherMatrix

A standalone, configurable-width animated LED weather display for the **Pimoroni Interstate 75 W**.

This project grew out of a sensor-backed home weather matrix that used a Raspberry Pi, InfluxDB and local 433 MHz/BMP280 weather sensors. This edition needs none of that infrastructure: the Interstate 75 W connects directly to Wi-Fi and retrieves its weather data from **Open-Meteo**.

The aim is a project that someone can copy to an Interstate 75 W, enter Wi-Fi credentials and a location, and run.

## What it displays

The matrix shows:

- current temperature
- relative humidity
- today's forecast minimum and maximum temperature
- barometric pressure tendency
- frost/cold indication
- rain and snow animation
- wind-driven precipitation and leaves
- accumulated rain/snow effects
- sunrise/sunset-aware daytime and night-time scenes
- animated birds, ducks and ducklings
- a festive Santa-and-reindeer procession during December and January 1–6
- fish when the rain accumulation becomes deep enough
- stars and shooting stars after sunset
- assorted UFOs, including festive red, white and green craft
- a larger UFO that abducts the centre temperature every half hour after sunset
- festive divider lights during December and early January

The decorative animation runs locally at a target of eight frames per second. Weather is fetched much less frequently, so animation does not depend on Internet latency.

## Hardware

- Pimoroni Interstate 75 W
- one or more horizontally chained 64×64 HUB75 RGB LED matrices
- suitable 5 V power supply for the matrix

The code targets Pimoroni's MicroPython build for the Interstate 75 W.

## Files

- `main.py` — display loop, rendering, animation and runtime state
- `sprites.py` — static pixel artwork, colour palettes and animation-frame data
- `ambient_motion.py` — compact UI drift, fish movement and packed font helpers
- `network_recovery.py` — Wi-Fi recovery and periodic NTP scheduling
- `weather_source.py` — Open-Meteo request and translation into the fields used by the display
- `config.py` — normal user-editable settings such as location, timezone, temperature unit, clock format, refresh rate and brightness behaviour
- `secrets.example.py` — safe Wi-Fi credentials template
- `secrets.py` — your real Wi-Fi credentials; intentionally ignored by Git

Static sprite data is separated from the drawing logic so artwork can be changed without digging through network/weather code. The tuples are imported once at boot; the split does not add work to every animation frame.

## Installation

### 1. Install Pimoroni MicroPython

Install a current Pimoroni MicroPython build that supports the Interstate 75 W and the `interstate75` module.

### 2. Copy the project files

Copy these files to the root of the Interstate 75 W filesystem:

- `main.py`
- `sprites.py`
- `weather_source.py`
- `network_recovery.py`
- `ambient_motion.py`
- `config.py`

### 3. Create `secrets.py`

Copy `secrets.example.py` to `secrets.py` and enter your Wi-Fi details:

```python
WIFI_SSID = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
```

**Do not commit your real `secrets.py`.** It is listed in `.gitignore` so Wi-Fi credentials are not accidentally published.

### 4. Set the location

Edit `config.py`:

```python
LATITUDE = 51.5074
LONGITUDE = -0.1278
TIMEZONE = "Europe/London"
```

The supplied coordinates are an example for central London, not the project author's location. Replace all three values with the location where the display will be used.

`TIMEZONE` should be an IANA timezone name such as:

```text
Europe/London
Europe/Paris
America/New_York
Australia/Sydney
```

Open-Meteo returns the correct UTC offset for the requested timezone and the display uses that to convert NTP's UTC clock to local time. For Europe/London, local GMT/BST transition rules also keep DST correct while offline. Other timezones use the most recently received API offset.

### 5. Choose temperature and clock units if required

The defaults are Celsius and a 24-hour clock:

```python
TEMPERATURE_UNIT = "C"
CLOCK_FORMAT = 24
```

For Fahrenheit and a 12-hour clock:

```python
TEMPERATURE_UNIT = "F"
CLOCK_FORMAT = 12
```

Open-Meteo returns temperature values directly in the selected unit. Fahrenheit therefore does not require repeated conversion in the animation loop. The display's cold-warning threshold and colour bands retain the same physical meanings in either unit.

Twelve-hour mode omits AM/PM to preserve space on the 64×64 display. For example, `18:47` becomes `6:47`; midnight is `12:00`. Twelve-hour mode also omits the leading zero, so `09:00` becomes `9:00`.

The bottom `MIN`/`MAX` readings normally keep one decimal place. In Fahrenheit mode, values of 100°F or above are shown as whole degrees so three-digit temperatures remain legible in the narrow bottom-row areas.

### 6. Reboot

The animation loop starts even if Wi-Fi or NTP is unavailable. Wi-Fi retries automatically; NTP retries every five minutes after failures and approximately daily after success. Until the first successful NTP sync, the clock reads `--:--` while weather can still update.

Set `SCREEN_COUNT = 1` in `config.py` for 64×64, or `SCREEN_COUNT = 2` for 128×64. Counts 1–4 select the matching Pimoroni display mode; unsupported firmware fails with a clear message. The driver configures the HUB75 output width as well as the framebuffer. Both panels must have compatible scan/driver requirements. Connect first-panel OUT to second-panel IN and power both appropriately. See [Pimoroni's Interstate75 implementation](https://github.com/pimoroni/pimoroni-pico/blob/main/micropython/modules_py/interstate75.py).

Sprites and font sizes stay unchanged. Clock and humidity occupy opposite edges; the temperature and lower readings remain a centred cluster. Wider screens show more scenery. Each existing divider/platform grows from 60 to 108 pixels at two panels, centred with continuous rendering across the physical join. Wildlife can cross the physical join. Stars, precipitation, leaves and bubbles maintain density; the main bird and fish waits stay unchanged, while wider displays gain sparse additional actors and modestly more UFO opportunities. Shooting-star schedules stay unchanged.

The upper bar turns red for lost Wi-Fi; the lower bar turns red for request failure, stale/no weather, or previous-day extrema. Normal seconds motion continues in both states. A failed request retains cached readings and retries after one minute; normal Open-Meteo refresh remains ten minutes. After thirty minutes without an update, cached readings are explicitly marked stale. Previous-day extrema become `--` after local midnight and refresh automatically after recovery.

### Hardware checks

1. Confirm the original layout with `SCREEN_COUNT = 1`.
2. With `SCREEN_COUNT = 2`, confirm panel order, colours, scan alignment and brightness, and watch actors cross x=64.
3. Check both platform bars, decimal min/max, rain/snow, ground coverage, night stars and warning edges.
4. Disable Wi-Fi for at least ten minutes, then restore it: expect red upper bar, retained temperature, and recovery without reset.
5. Block Internet/API access with Wi-Fi still connected: expect red lower bar and one-minute retries. Try booting with NTP unavailable, then restoring it.
6. Cross midnight while offline: yesterday extrema must disappear and return with the new day's data after recovery. Check GMT/BST transitions.

Network requests remain synchronous and may briefly pause frames. HTTP socket timeout is eight seconds and NTP timeout is two seconds; firmware DNS resolution may have its own timeout. Desktop tests cannot verify actual scan timing, Pico memory headroom, colour mapping or radio/DNS behaviour. Enable performance logging temporarily when testing two panels.

Run off-device regression checks with `python tests/test_runtime.py`, and syntax-check with `python -m compileall -q .`. The browser emulator remains its existing single-panel demonstration.

## Configuration

`config.py` contains the settings most users might reasonably want to change:

```python
LATITUDE = 51.5074
LONGITUDE = -0.1278
TIMEZONE = "Europe/London"
TEMPERATURE_UNIT = "C"
CLOCK_FORMAT = 24
WEATHER_REFRESH_SECONDS = 600
TARGET_FRAME_MS = 125
NIGHT_DIM_FACTOR = 0.35
PERFORMANCE_LOGGING = False
SCREEN_COUNT = 1
```

The default weather refresh is **10 minutes**. Open-Meteo's weather values do not need to be queried at animation-frame speed.

### Festive mode button

The rear **button A** toggles between normal and festive presentation for the current boot. After a restart, the display returns to automatic mode: festive presentation runs from 1 December through 6 January. The temporary override is intentionally kept in RAM so pressing the button does not cause repeated writes to the Pico's flash storage.

During festive mode, the divider lights become coloured bulbs, some UFOs use Christmas palettes, and Santa with two trotting reindeer can cross the upper line during either daytime or nighttime.

`TARGET_FRAME_MS = 125` gives a target of eight frames per second. The loop treats this as a complete frame budget: rendering time is subtracted before sleeping rather than adding a fixed delay after every rendered frame.

## Weather data

The standalone edition uses Open-Meteo for:

- current temperature
- relative humidity
- mean-sea-level pressure
- three-hour pressure tendency
- rain, showers and snowfall
- precipitation probability
- wind speed, direction and gusts
- today's forecast minimum and maximum temperature
- sunrise and sunset
- WMO weather code / thunderstorm indication
- local UTC offset for the configured timezone

### Daily minimum and maximum

The `MIN` and `MAX` readings are **forecast/model values for the whole local day**.

That differs from the original home version, where the minimum and maximum were calculated from physical thermometer readings actually observed since midnight. No local cache is required for the standalone edition because Open-Meteo supplies the daily values directly.

## Lightning limitation

The original sensor-backed matrix has a physical Fine Offset lightning detector and can react to local strikes almost immediately.

Open-Meteo does not provide equivalent immediate individual strike detections, so the standalone edition cannot reproduce the five-minute/hour lightning edge warnings from real local hardware. Those display paths remain in the code for compatibility, but their strike counts are normally zero.

Instead, WMO thunderstorm weather codes (95, 96 and 99) activate the storm-warning triangle. This is model/weather-condition information, not a real-time local lightning detector.

## Rain and snow accumulation

The home version can persist a shared precipitation reservoir on its Raspberry Pi server. The standalone version has no server, so it maintains its visual rain/snow depth in RAM on the Interstate 75 W and lets it build and drain gradually.

A reboot therefore resets the decorative accumulated water/snow. This does not affect the actual weather readings.

## Network failures

A temporary Open-Meteo or Internet failure does **not** wipe a successfully running display. `main.py` retains the last successful weather response and tries again at the next refresh interval.

Before the first successful fetch, the display shows its fault/placeholder readings rather than inventing weather values.

## Open-Meteo attribution and API use

Weather data is provided by **Open-Meteo.com**. Open-Meteo states that its API weather data is supplied under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** licence, so projects using the data must provide appropriate attribution.

The normal Open-Meteo free/open-access API is intended for **non-commercial use** and is subject to Open-Meteo's published usage limits and terms. If you intend to use this project commercially, check Open-Meteo's current terms and API plans rather than assuming the free endpoint is suitable.

This project's source code is MIT licensed; that is separate from the licence/terms governing weather data obtained from Open-Meteo and its underlying data providers.

## Code comments and contributions

The comments focus on the parts that are not obvious from the code itself: frame timing, MicroPython allocation considerations, weather-provider translation, coordinate-based sprites, animation state and differences from the sensor-backed original.

If you alter artwork, `sprites.py` is the first place to look. If you want to use another weather provider, `weather_source.py` is the intended boundary; ideally it should continue returning the same field names so `main.py` does not need to know where the data came from.

Bug reports, questions and improvements are welcome through **GitHub Issues**. Please do not include Wi-Fi passwords, precise private locations or other credentials in issues, logs or screenshots.

## Status

The standalone build has been tested on a physical Interstate 75 W and 64×64 HUB75 panel and successfully fetched and displayed live Open-Meteo data. It is usable, but remains an evolving hobby project and additional hardware/configuration combinations may reveal edge cases.

## Licence

MIT License.



## Quiet-weather ambient improvements

`AMBIENT_ACTIVITY = True` enables the optional activity; set it to False to keep one actor per family and disable fish surprises, aircraft and surface visitors. Width chooses fixed small state pools automatically: one panel allows one bird/day creature, one UFO and one fish; wider displays allow up to three birds/day creatures, two UFOs and two fish. Artwork and palettes stay shared. Extra bird slots only spawn birds, so ducks and festive processions are not duplicated.

The primary bird/day-creature gap remains 20–40 seconds after a visit. Extra bird slots wait 90–210 seconds and 180–420 seconds respectively, with distinct seeds. The primary fish gap remains 20–40 seconds; its second slot waits 110–240 seconds. Two-panel primary UFO waits are 24–48 seconds by day and 16–32 seconds at night, plus a sparse secondary slot (110–220 seconds by day, 70–140 seconds at night). These are independent gaps after visits, not guarantees of a fixed simultaneous population. More than one actor may overlap, but maximum populations should be rare. Existing crossing speeds/durations are retained apart from subtle fish movement changes.

Most fish swim normally. Roughly a quarter of journeys may briefly slow, pause, accelerate or turn; turns mirror the sprite about its centre. A bounded lifetime prevents a repeatedly indecisive fish remaining indefinitely. Fish remain fully below the live waterline; they can pass another fish without sharing state. No collision/pathfinding system is added.

One small shark fin or periscope may traverse the live water surface once water is at least eight pixels deep. Visits are scheduled 12–25 minutes apart while water remains eligible; approximately one in ten is a periscope. Both are dim background sprites rendered before the readings. Dry/shallow conditions cancel the event. No full shark or submarine sprite is allocated.

The former clouds have been replaced by one slow background aircraft at a time: a 29×12 helicopter with five shared colour schemes. Helicopters can visit in all weather, in front of the solar event UI, behind the main readings and foreground characters, and clipped above the live water/snow surface. Daytime gaps after a visit are 3–6 minutes on wider displays and 5–9 minutes on one panel; nighttime gaps are 18–30 minutes. Gaps restart at dawn/dusk. They cruise at about four pixels per second regardless of panel count, gently bob, occasionally pause, move vertically or reverse, then leave the complete display. Roaming is bounded and eventually forces departure. Existing nighttime shooting stars are unchanged.

`WIND_LEAF_THRESHOLD_KMH = 5` allows occasional leaves in a light breeze. Effective wind remains max(speed, 0.65 × gust). For example, 5.4 km/h with 9.4 km/h gusts yields 6.1 km/h: this was below the old 8 km/h threshold. Winds between 5 and 8 now use a long idle gap; rain/snow still take precedence over leaves.

### Static UI drift

`UI_DRIFT_MINUTES = 15` moves by one pixel every fifteen minutes, starting at the normal centred position. Set 0 to disable. The clock and humidity form a header group moving within ±1 pixel because their edge margins are small. The temperature/unit, daily min/max labels/readings and pressure/storm icon form a central group moving within ±1 pixel at 64×64 and ±2 at 128×64 (capped at ±3 for larger configurations). Each group reverses smoothly; no centre reset or per-frame scrolling occurs. Platforms, warning borders, precipitation, wildlife, aircraft and the abduction craft/beam stay in world coordinates. The abduction still operates over the small temperature region; its fixed beam easily covers the drift range.

The former two-pixel seconds-bar gap was caused by explicit black rectangles drawn over x = WIDTH/2 − 1. Removing those cut-outs fixes the underlying cause; the original bar geometry and seconds-position calculation now render continuously.

### Efficiency and validation

Font rows are packed into horizontal runs once at boot (under 450 bytes of run payload per edition). Identical glyph pixels need about 36% fewer rectangle calls across the font inventory, and per-frame glyph-bit scanning is removed. This is a drawing-call saving, not a measured RP2350 frame-rate improvement. Actor pools are allocated once; no sprites/framebuffers are duplicated, and new movement uses small scalar state with fixed-point fish positions. Existing pen caches, frame pacing and network recovery remain.

Desktop regression tests exercise 64/128/192/256 widths, concurrent actor state isolation, join crossing, fish pause/turn/exit, both surface events, aircraft scheduling/landing, light-breeze leaves, drift extremes and timer wrap, continuous bars, and maximum-cast rain/water/stars scenes. Packed glyphs are pixel-equivalent to the old renderer. Actual RP2350 heap use, HUB75 transfer timing and sustained FPS still require hardware measurement: temporarily enable PERFORMANCE_LOGGING and watch free heap during a busy scene. Test single-panel layout, both drift extremes, weather-independent aircraft/leaves, simultaneous journeys, fish turns and rare surface visitors. The existing browser/desktop emulators remain single-panel demonstrations of the earlier behaviour.


## Half-hour daytime rainbow

During daylight (using the existing sunrise/sunset logic), a seven-colour background rainbow appears once at :00 and :30 for six seconds, with a gentle 0.75-second fade at each end. It spans from the bottom-left through the top-middle to the bottom-right of the complete configured display, with one-pixel colour bands. Readings, water, creatures and warning borders retain foreground priority. A ten-second trigger window tolerates a slow weather request without replaying the same slot; nighttime abductions are unchanged. The elliptical profile is calculated once at boot and uses one byte per display column; horizontal runs reduce drawing calls.

MIN/MAX labels match the clock's resting grey and night dimming. Each label pulses only when its corresponding daily value changes; clock-minute and main-temperature pulses do not affect the labels. The numerical min/max colours and decimals are unchanged. For this pulse/festive-date update, only main.py needs copying to the Pico; no server change is needed.


## Brighter background and solar event time

The brighter rainbow stays behind precipitation, accumulated water, readings and characters. Helicopters render over the solar UI but below the main readings and characters. All seven rainbow colours are three times their previous RGB values; timing, hue order and fades are unchanged. The clock and humidity gain a black keyline while an aircraft or rainbow is active so the brighter artwork stays behind readable text.

With SCREEN_COUNT >= 2, SHOW_SOLAR_COUNTDOWN = True adds a compact group in the spare space to the right of the temperature. SET with local HH:MM gives the next sunset time; RISE with local HH:MM gives the next sunrise time (24-hour format). The sun descends toward a horizon and the crescent shrinks in steps during the final three hours. The icon still depicts approach to the event, not the Moon's astronomical phase; the text gives its actual local time. The group follows the existing central UI drift, remains inside the physical display at both limits and is drawn before animals. Single-panel layout is unchanged. Set SHOW_SOLAR_COUNTDOWN to False to hide it.

The weather source now returns two dated sunrise/sunset entries each, including tomorrow. The display selects the next actual event using its UTC clock and the existing UK BST/GMT rules, so the selected local event time follows the correct GMT/BST offset on UK transition nights. Other public timezones use the API offset like the existing clock. Missing or expired events hide the group rather than inventing tomorrow's time. Usable cached future event times remain visible during a temporary connection failure, with dimmer event-time text and the existing error bars. Parsed events are cached; the H:MM string changes at most once per minute.

The request includes two daily forecast dates, with hourly data restricted to the current hour plus the three prior hours needed by the public pressure trend. This was checked against a live Open-Meteo response: four hourly rows and two daily dates. Private pressure still comes from its local sensor/Influx source. Request frequency is unchanged.

Copy updated main.py and ambient_motion.py to the Pico. Public installations also need the updated config.py and weather_source.py; preserve your own location, units and other settings when updating config.py. The home installation needs the updated weather_server.py deployed on Pi3 for tomorrow's events. No secrets.py changes are needed. Verify daytime visibility, SET/RISE switching, countdown drift clearance, deep-water layering and actual RP2350 FPS on hardware. Regression tests include date/midnight/DST transitions, stale or malformed events, future-event expiry, all panel widths, drawing order and source response parsing.


## Occasional helicopter landings

About one quarter of daytime helicopter visits may attempt a landing, rather than every helicopter. The skids settle directly above y=16 or y=42, entirely inside the existing seconds platform. A bar must be above the live water/snow surface with a safety margin, and have no active bird using it. Birds retain priority: a newly occupied bar or rising water makes the helicopter lift off. A normal stop lasts 3–5 seconds, followed by a gradual takeoff and departure. This is a lightweight perch check, not collision/pathfinding simulation. Rain and snow do not prevent airborne visits or landing on a dry upper platform.

The shared helicopter sprite uses 128 bytes of packed run data and at most 34 rectangles per active frame, grouped by colour. Movement uses one fixed-point state object, capped frame deltas, bounded roaming and wrap-safe timers. No extra framebuffer, per-visitor sprite copy or bitmap scanning is introduced. RP2350 heap/FPS still need hardware confirmation.

For this aircraft update, copy only main.py and ambient_motion.py to the Pico and reset it. Existing config.py, weather_source.py, network_recovery.py, secrets.py and the Pi3 server need no changes. Verify both aircraft directions across x=64, readability behind weather/text, occasional pauses/turns, dry-bar landing and takeoff, bird priority and rising-water clearance. SCREEN_COUNT defaults remain 2 at home and 1 in the public edition; AMBIENT_ACTIVITY=False disables the aircraft.


## Helicopters and actual solar event times

No clouds or zeppelins are rendered. Every slot in the same sparse aircraft schedule now produces a helicopter; gaps and optional landings remain, with shorter, more purposeful flight paths. The solar display shows the actual local HH:MM of the next sunset/sunrise, rather than elapsed time remaining. The existing SHOW_SOLAR_COUNTDOWN setting name is retained for configuration compatibility, but now controls this event-time UI. Event-date UK DST rules remain, including GMT/BST transition nights. The shrinking/setting icon retains its prior behaviour.

The icon paints only its actual pixels; the old 13×9 black clearing rectangle has been removed. At full rain level (32 rows), it no longer cuts a rectangular black patch into the water. Tight black outlines around text remain for readability. Helicopters draw over the solar UI, before main readings and other characters; their pixels are clipped above the current water/snow surface even during a rise. Motion still updates once per frame.

For this update, copy main.py and ambient_motion.py to the Pico. No weather_source.py, configuration or secrets changes are needed. The public edition continues to obtain its UTC clock through NTP, with existing retry and daily resync behaviour. Pi3 clock integration is private-only.

Helicopter flights now use a clear four-pixels-per-second cruise, one brief optional manoeuvre, and only a small altitude change. Roaming is limited to 10–18 seconds on wider displays (6–12 on one panel), rather than 40–70 seconds. A hover is 1.5–3 seconds; random reversals are limited to one. Ordinary two-panel visits typically last roughly 40–50 seconds before leaving, with additional time for occasional landings. Landing targets stay near the aircraft instead of sending it across the platform; descent/lift are two pixels per second and parking lasts 3–5 seconds. The rotor retains a steady silhouette with a small moving glint, avoiding the prior large blinking span changes. Visit gaps are unchanged, so shorter flights also leave more scenery-only time.
