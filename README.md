<div align="center">

# QuietFrame
### Open-source, sub-$35 AI glasses and an all-day memory app built on one rule: stay silent or admit uncertainty rather than guess.

*A research prototype for low-vision navigation and daily recall — not a medical device.*

[![Test prototype](https://img.shields.io/github/actions/workflow/status/DresdenGman/QuietFrame/test.yml?branch=main&label=Test%20prototype&style=flat-square)](https://github.com/DresdenGman/QuietFrame/actions/workflows/test.yml)
[![Stars](https://img.shields.io/github/stars/DresdenGman/QuietFrame?style=flat-square)](https://github.com/DresdenGman/QuietFrame/stargazers)
[![Lifelog demo](https://img.shields.io/badge/Lifelog_demo-live-1D4E46?style=flat-square)](https://dresdengman.github.io/QuietFrame/)
[![App v0.1.1](https://img.shields.io/badge/App-v0.1.1-1D4E46?style=flat-square)](https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.1)
[![OSHWA Certified](https://img.shields.io/badge/OSHWA_Certified-US002879-1D4E46?style=flat-square)](https://certification.oshwa.org/list.html)
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.23977544-1D4E46?style=flat-square)](https://doi.org/10.5281/zenodo.23977544)

<p>
<a href="#3-try-it-in-five-minutes"><img src="https://img.shields.io/badge/%E2%96%B6%20Try%20the%20demo-in%205%20minutes-1D4E46?style=for-the-badge" alt="▶ Try the demo in 5 minutes" /></a>
<a href="https://dresdengman.github.io/QuietFrame/"><img src="https://img.shields.io/badge/%F0%9F%8C%90%20Lifelog-demo%20site-1D4E46?style=for-the-badge" alt="🌐 Lifelog demo site" /></a>
<a href="https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.1"><img src="https://img.shields.io/badge/%E2%AC%87%20App-v0.1.1-1D4E46?style=for-the-badge" alt="⬇ App v0.1.1" /></a>
<a href="#65-build-one-yourself"><img src="https://img.shields.io/badge/%F0%9F%94%A7%20Build%20one-under%20%2435-1D4E46?style=for-the-badge" alt="🔧 Build one" /></a>
<a href="docs/README.zh-CN.md"><img src="https://img.shields.io/badge/Chinese%20guide-%E4%B8%AD%E6%96%87-555555?style=for-the-badge" alt="Chinese guide" /></a>
</p>

<table>
<tr>
<td align="center" width="16%"><h2>700+</h2><sub>GitHub stars</sub></td>
<td align="center" width="16%"><h2>&lt; $35</h2><sub>to build<br />(US$32.29 itemised)</sub></td>
<td align="center" width="16%"><h2>20</h2><sub>units donated</sub></td>
<td align="center" width="16%"><h2>64</h2><sub>people have used them</sub></td>
<td align="center" width="16%"><h2>85</h2><sub>feedback responses</sub></td>
<td align="center" width="16%"><h2>3</h2><sub>communities taught<br />to build them</sub></td>
</tr>
</table>

<table>
<tr>
<td width="56%"><img src="assets/renders/01_hero.jpg" alt="Continuous Facets v0.4 rendered as a matte black PLA FDM print, three-quarter view" width="100%" /></td>
<td width="44%"><img src="assets/hardware-five-panel.png" alt="Five photographs of the physical earlier-prototype glasses: the grey 3D-printed frame on a wooden desk in three-quarter view, front view showing the camera, side view, top-down on a cutting mat with a ruler, and the frame seen from inside" width="100%" /></td>
</tr>
<tr>
<td align="center"><sub><b>Left:</b> Continuous Facets v0.4, the current enclosure study, rendered as it would look printed in matte black PLA (0.20 mm layers). Blender render — not a photograph; v0.4 has not been fabricated, and the black filament is a visualisation.</sub></td>
<td align="center"><sub><b>Right:</b> the earlier hardware prototype — the glasses people actually used — in five views. Photographs of the physical unit (details in <a href="#63-the-hardware">§6.3</a>).</sub></td>
</tr>
</table>

</div>

**Contents** — [At a glance](#at-a-glance) · [See it work](#see-it-work) · [Showcase](#showcase) · [1. What it is](#1-what-quietframe-is) · [2. Who it is for](#2-who-it-is-for) · [3. Try it](#3-try-it-in-five-minutes) · [4. Honest status](#4-honest-status) · [5. Evidence](#5-evidence) · [6. Navigation glasses](#6-navigation-glasses) · [7. Lifelog](#7-lifelog--the-memory-extension) · [8. Repository map](#8-repository-map) · [9. Contributing](#9-contributing-license-responsible-use)

---

## At a glance

<table>
<tr>
<td width="33%" valign="top">

**👁 Navigation glasses**<br />
<sub><i>What is in front of me right now?</i></sub>

Traffic lights, obstacles and crosswalks become short spoken guidance. Below the **0.70** confidence gate the answer is "uncertain" — never a command. The earlier prototype was donated in three communities.

[Try the demo →](#3-try-it-in-five-minutes)<br />[How it works →](#61-how-the-guidance-works)

</td>
<td width="33%" valign="top">

**🕐 Lifelog — memory**<br />
<sub><i>What happened in my day?</i></sub>

An opt-in companion: a day summary, an hour-by-hour timeline, questions answered with timestamped evidence, and an object finder — local-first, consent before audio. Demo over fictional showcase data.

[Open the demo site →](https://dresdengman.github.io/QuietFrame/)<br />[Read about Lifelog →](#7-lifelog--the-memory-extension)

</td>
<td width="33%" valign="top">

**🤝 Community and making**<br />
<sub><i>Can a community build its own?</i></sub>

Under US$35 in parts with a full build guide; outreach in four communities and making instruction in three; an 85-response survey published with its unflattering results.

[See the evidence →](#5-evidence)<br />[Build one →](#65-build-one-yourself)

</td>
</tr>
</table>

**Also here:** [Tactile Math Atlas plate tags](docs/TACTILE_MATH_ATLAS.md) — at a desk, QuietFrame can speak the tour of a 3D-printed math plate when its NFC tag is read (desk use only; tested with simulated tags so far).

<a name="see-it-work"></a>

## See it work

**One frame, one decision, one short word.** The glasses turn what the camera sees into an observation with a confidence value. At or above the **0.70** gate they say a 1–3 word prompt — in Mandarin Chinese by default. Below it, the only thing they say is "不确定。" (uncertain). A red light is an urgent prompt, never a command; the system makes no crossing decision.

<img src="assets/svg/pipeline.svg" alt="Animated diagram: a camera frame becomes an observation with a confidence value; at or above 0.70 the glasses speak a 1 to 3 word prompt such as 人行横道 (crosswalk) or 红灯 (red light, an urgent prompt that is never a command); below 0.70 they say 不确定 (uncertain)." width="100%" />

<table>
<tr>
<td width="50%"><img src="assets/screens/dashboard.jpg" alt="Screenshot of the demo dashboard after the red-light scene: the result card reads 红灯。 with a confidence bar at 0.96 above the 0.70 gate, labelled needs attention now, and the note says it is spoken as a prompt only and the system does not make crossing decisions" width="100%" /></td>
<td width="50%"><img src="assets/screens/dashboard-uncertain.jpg" alt="Screenshot of the demo dashboard after the low-confidence scene: the result card reads 不确定。 with a confidence bar at 0.40 below the 0.70 gate, and the note says the system did not turn this result into an instruction" width="100%" /></td>
</tr>
<tr>
<td align="center"><sub><b>Red light, 0.96</b> → "红灯。" — urgent, but a prompt, not a command</sub></td>
<td align="center"><sub><b>Unknown object, 0.40</b> → "不确定。" — below the gate, never an instruction</sub></td>
</tr>
</table>

*Screenshots of the included dashboard (`python main.py`), taken in December 2026 from this repository's code. The big line is what is spoken; the smaller line is the longer explanation shown on screen.*

**And the measure that matters most:** whether people keep wearing it.

<img src="assets/svg/north-star.svg" alt="64 circles, one per survey respondent who used the glasses; 9 are filled because those people still use them, 14 percent. Retention is the project's north star; the figure is self-reported in the 2026 survey." width="100%" />

<a name="showcase"></a>

## Showcase

<a name="scenes-and-promotional-stills"></a>

Every prop is generic and modelled in the render script; the light comes from simulated sources. None of these documents real use.

<table>
<tr>
<td width="33%"><img src="assets/scenes/10_entryway_morning.jpg" alt="The grey v0.4 glasses on an oak hallway console in low morning sun, beside a stoneware tray with two house keys, a plain transit card and a folded white cane" width="100%" /></td>
<td width="33%"><img src="assets/scenes/11_window_desk.jpg" alt="The grey v0.4 glasses on a desk striped by afternoon sun through slatted blinds, with a phone, a notebook and a mug" width="100%" /></td>
<td width="33%"><img src="assets/scenes/12_bedside_night.jpg" alt="The matte black v0.4 glasses on a linen-covered bedside table at night in warm lamp light, beside a closed book and a glass of water" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Hallway, morning — the white cane is there on purpose: QuietFrame must not replace it</sub></td><td align="center"><sub>Desk by the window, afternoon</sub></td><td align="center"><sub>Bedside, night</sub></td></tr>
<tr>
<td><img src="assets/promo/art_slate.jpg" alt="The v0.4 glasses in signal orange PLA on dark cleft slate, lit by a low raking light from behind" width="100%" /></td>
<td><img src="assets/promo/art_dappled.jpg" alt="The v0.4 glasses in sage PLA on travertine under dappled leaf shadows, seen from above" width="100%" /></td>
<td><img src="assets/promo/art_palette.jpg" alt="All nine colourways of the v0.4 glasses on three plaster plinth steps" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Slate, raking light</sub></td><td align="center"><sub>Travertine under leaves</sub></td><td align="center"><sub>The nine colourways</sub></td></tr>
<tr>
<td><img src="assets/scenes/08_everyday_desk.jpg" alt="The grey v0.4 glasses on an oak desk with a phone, a cloth notebook and a mug" width="100%" /></td>
<td><img src="assets/scenes/09_maker_workbench.jpg" alt="The grey v0.4 glasses on a maker workbench with a textured PEI sheet, a cardboard filament spool and a printed test cube" width="100%" /></td>
<td><img src="assets/concept/worn-concept-front.jpg" alt="Generated design-study image: a future one-piece enclosure worn, front view" width="49%" /> <img src="assets/concept/worn-concept-side.jpg" alt="Generated design-study image: a future one-piece enclosure worn, side view" width="49%" /></td>
</tr>
<tr><td align="center"><sub>Everyday desk</sub></td><td align="center"><sub>Maker workbench</sub></td><td align="center"><sub>Worn concept, front and side</sub></td></tr>
</table>

*All scenes and stills are Blender renders of the published v0.4 geometry, not photographs, and not records of device use or community activities; the props are generic, not supplied accessories or a brand partnership. The two worn concepts (bottom right) are different: generated design-study images exploring how a future one-piece enclosure could look when worn — not Blender renders, not photographs, and the person shown is not a project participant. The current hardware remains the earlier prototype and the v0.4 enclosure study.*

---

<a name="1-why-this-project-exists"></a>
<a name="3-one-principle-two-extensions"></a>

## 1. What QuietFrame is

Commercial AI glasses cost hundreds or thousands of dollars, and most AI systems share a quieter flaw: they sound equally confident whether they are right or guessing. For someone who cannot double-check a claim with their own eyes, both problems are decisive — the device is unaffordable, and its confidence is worthless. This project exists to prove two things can be done differently:

| Claim | What it means here | Check it |
|---|---|---|
| **Cheap enough to copy** | A complete pair builds for **under US$35** in the US — **US$32.29** itemised part by part — and **under US$20** built in China. If a community cannot afford to replicate it, the design helps no one beyond its first owner — so everything needed to replicate it is published. | [Cost](#64-cost) |
| **Honest by design** | For a user who cannot verify a claim visually, a confident-sounding guess is worse than silence. So the system always states how sure it is, and treats that statement as binding: not sure enough means no guidance and no invented answer. The **0.70** navigation gate is an internal **decision threshold** — a cut-off applied to the system's own confidence score — not a calibrated probability of being correct. | [How the guidance works](#61-how-the-guidance-works) |

**One principle, two extensions.** A system that extends a person must say how sure it is — in its architecture, not as an afterthought. Confidence, evidence and refusal are core mechanisms here, not disclaimers. That one principle is applied to the two things a wearable can extend:

| | 👁 **Perception — the navigation glasses** | 🕐 **Memory — Lifelog** |
|---|---|---|
| **Question it answers** | *What is in front of me right now?* | *What happened in my day?* |
| **Honesty mechanism** | **0.70 confidence gate** — below it, the output is "uncertain", never a command | **Evidence rule** — an answer cites a timestamped record; weak evidence is labelled *uncertain*; a gap is stated, never filled in |
| **Status** | Runnable guidance demo in this repository; earlier hardware prototype built, donated and used (§6, §5) | Demo website and app over **fictional showcase data**; API and storage contracts frozen (§7) |

<img src="assets/project-map.png" alt="Project map. QuietFrame: affordable AI glasses that admit uncertainty instead of guessing. One rule: always say how sure it is; not sure enough means uncertain, never a guess. It branches into the navigation glasses (perception: below 0.70 confidence, uncertain, never a command; today a runnable demo and an earlier prototype donated and used) and Lifelog (memory: answers cite a timestamped record and gaps are stated; today a demo site and app over fictional showcase data), fenced apart. Below: under $35 to build in the US (US$32.29 itemised); 20 units donated, 64 users, 85 responses; 3 communities taught, build guide, OSHWA US002879" width="860" />

*The whole project on one map. Every number on it is detailed and sourced in [§5](#5-evidence).*

```mermaid
flowchart LR
    OBS["Live observations<br/>lights · obstacles · crosswalks"] --> GATE{"Confidence<br/>≥ 0.70?"}
    GATE -->|yes| GUIDE["Spoken / shown guidance"]
    GATE -->|no| UNC["'Uncertain' —<br/>never a command"]
    CAM["Glasses frames<br/>+ watch audio (consent first)"] --> SYNC["Sync to the owner's<br/>own hardware"]
    SYNC --> STORE["Local-first day store"]
    STORE --> SUM["AI day summary"]
    STORE --> ASK["Ask your day"]
    STORE --> FIND["Object finder"]
    ASK --> CITE["Answer cites evidence<br/>or is labelled uncertain"]
```

**What the project is made of.** QuietFrame explores affordable, wearable visual assistance for blind and visually impaired people. It brings together three parts: a hardware and enclosure project, software that translates observations into guidance, and community outreach that shares how the device can be made. The aim is to make visual-assistance hardware more affordable and its construction more understandable. Sharing the making process matters alongside the device itself: participants can learn how it works and build local knowledge that can continue beyond a single visit or donation.

**What this repository contains today:** a runnable guidance demo, an optional laptop webcam / video / still-image path into that same guidance engine, optional spoken playback of the resulting text, the editable v0.4 enclosure with its render gallery and a v0.5 time-of-flight (ToF) distance-sensor variant, the build kit (bill of materials, electronics, assembly card), documentation of community work and hardware costs, the participant survey with raw data, the fenced Lifelog companion (demo website and five-platform app), and Tactile Math Atlas plate tags for desk use. An ESP32 wearable integration and a certified navigation aid are not part of this release.

The two halves are fenced apart on purpose: the navigation package stores **no frames, audio or location**, and Lifelog — which does store media, on the owner's own hardware — never changes navigation guidance. Neither package imports the other; a CI test enforces it.

## 2. Who it is for

**Everyone — designed from the hardest case outward.** A curb cut is built for wheelchair users and ends up serving every parent with a stroller and every traveller with a suitcase. The same logic runs here: hands-free, voice-first, and explicit about uncertainty are requirements for a blind user — and conveniences for everybody else. The project starts from navigation because that is where the need is sharpest and the honesty requirement is strictest — but it is not limited to navigation, and not limited to one group of people. Blind and low-vision users are its first owners and its final judges: if the system is honest enough for someone who cannot verify it visually, it is honest enough for anyone. Need decides the order below, never permission.

| Need tier | Who | What this project gives them | Where it stands today |
|:---:|---|---|---|
| 🔴 **Tier 1 — Critical** | **Blind and low-vision people** | Spoken guidance that says what it sees and refuses to guess; labels and signs read aloud; a day that can be asked back, with evidence | The design centre. 20 finished units of the earlier prototype donated; 64 people have used the glasses (§5) |
| 🟠 **Tier 2 — High** | **Older adults living independently** | "Reading medicine labels and bus stop signs for me" — the survey's 5/5 use case, in a respondent's own words; finding lost objects; recalling what was said | Served in community sessions; these memory questions are exactly what Lifelog is designed to answer (§7) |
| 🟡 **Tier 3 — Everyday** | **Caregivers and busy people** | A searchable own day: *what did the doctor say? where did I leave the wallet?* — answered from the record, not from a model's imagination | Shown end-to-end in the Lifelog demo, over fictional showcase data (§7) |
| 🟢 **Tier 4 — Open** | **Anyone who wants a memory that answers** | The same record and the same honesty rules, for a day that blurs: students, parents, anyone | Same demo; the real capture pipeline is planned (§4) |
| 🟢 **Tier 5 — Build** | **Makers, researchers, community groups** | A full build guide, a priced bill of materials, an enclosure to print and modify, and frozen Lifelog contracts to build against | Published here and on OER Commons, MERLOT, Instructables and Thingiverse (§6.5) |

<a name="65-run-the-software-demo"></a>

## 3. Try it in five minutes

The runnable core is the **observation-to-guidance** step. Demo mode needs no camera, ESP32, model weights or cloud keys — only Python 3.10 or later (the floor is `requires-python` in `pyproject.toml`).

<table>
<tr>
<td width="50%"><img src="assets/demo.gif" alt="Animation of the demo's four sample observations, each shown with its confidence against the 0.70 gate and the guidance engine's output: a red light at 0.96 — 'Red light. Please stop and wait.', urgent and actionable; a roadblock 1.1 m ahead at 0.89 — 'Roadblock close ahead. Slow down and steer around it.', urgent and actionable; a crosswalk at 0.85 — 'Crosswalk detected. Keep your heading and confirm the signal.', navigation; an unknown object at 0.40 — 'The situation ahead is uncertain. Please check carefully.', marked not a command" width="100%" /></td>
<td width="50%"><img src="assets/demo-recording.gif" alt="Screen recording of the demo dashboard: the four scene buttons are clicked in turn and the guidance engine's answer appears below each with its confidence bar; a second red-light click inside the 3-second cooldown shows 'Repeated message suppressed'" width="100%" /></td>
</tr>
<tr>
<td align="center"><sub><b>The four demo scenes</b> — input, confidence against the 0.70 gate, and the engine's exact output</sub></td>
<td align="center"><sub><b>A live run of the dashboard</b> — the same four scenes, then a repeat suppressed inside the cooldown</sub></td>
</tr>
</table>

*These two recordings were made **before December 2026** and show the earlier, longer English sentences; today the same scenes speak short Chinese prompts by default (see the [screenshots above](#see-it-work); set `QUIETFRAME_LOCALE=en` for English). Renders and recordings are paused, so they have not been re-recorded. Left: the included demo in four scenes — sample observations and the guidance engine's actual answers at the time. The last scene is the point of the project — a low-confidence detection is surfaced as uncertainty, never as a command. Right: a scripted run of the dashboard recorded in a headless browser, with the pointer drawn in; the frames are not edited afterwards. Both are rebuilt by [design/demo-gifs](design/demo-gifs/render.mjs).*

```bash
git clone https://github.com/DresdenGman/QuietFrame.git
cd QuietFrame
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
cp .env.example .env
python main.py
```

Then open the [local dashboard](http://127.0.0.1:8081/) or the [interactive API docs](http://127.0.0.1:8081/docs):

- **Pick a scene** — or press <kbd>1</kbd>–<kbd>4</kbd> — to send a sample observation through the guidance engine.
- **Watch the gate** — each result shows its confidence against the 0.70 threshold; below it, the answer is "uncertain".
- **Repeat a scene** — the same guidance inside the three-second cooldown is marked as suppressed, not spoken again.
- **See a live run** — a screen recording is kept at [assets/demo-recording.gif](assets/demo-recording.gif).

<details>
<summary><b>More commands</b> — replay, tests, evaluation, live camera, speech</summary>

```bash
python -m quietframe.replay demo/events.jsonl        # replay the included observations
python -m pip install -r requirements-dev.txt       # dev + test tooling
python -m pip install -e '.[vision]'                # optional camera path
python -m pytest
python -m quietframe.eval                            # synthetic regression test — not an evaluation
python -m quietframe.eval.recorded                   # local clip scoring; skips without a labelled private set
```

Optional live path (still a research prototype; low confidence never becomes a command, distance is never invented):

```bash
python -m quietframe.live --synthetic
python -m quietframe.live --source 0                 # webcam, or a path to a video file
python -m pip install -e '.[audio]'
python -m quietframe.live --synthetic --tts pyttsx3  # spoken output, off unless requested
```

Notes on these commands:

- `requirements-dev.txt` is the same install as `python -m pip install -e '.[dev]'` (pytest and httpx). It is not required to start the demo. Camera tests also need the `vision` extra; the pair is `python -m pip install -e '.[dev,vision]'`.
- The test suite uses synthetic frames and does not download weights. `python -m quietframe.eval` is a regression test: it locks the synthetic lamp counts and fails on any dangerous-direction error; `python -m quietframe.eval.recorded` skips unless `data/private_eval/labels.json` is present on that machine. Consent, redaction and the private-clip flags are in [RECORDED_EVAL.md](docs/RECORDED_EVAL.md).
- The dashboard can also send one camera frame or one image once the vision extra is installed.
- Speech stays off unless you install the audio extra and pass `--tts edge` or `--tts pyttsx3`, or enable the browser-speech checkbox. `edge-tts` sends the guidance sentence — not the picture — to Microsoft's online speech service; do not enable it if that sentence should stay on the machine.
- The current entry point is `main.py`, with the implementation under `quietframe/`.

</details>

[Full demo guide →](docs/DEMO.md) · [Perception eval →](docs/EVAL.md) · [Recorded-video eval →](docs/RECORDED_EVAL.md)

## 4. Honest status

🟢 **Real** = built and in use · 🟡 **Demo** = works as a demonstration, over sample data · 🔵 **Planned** = not built yet

| Area | 🟢 Real today | 🟡 Demonstration | 🔵 Planned |
|---|---|---|---|
| **[Navigation software](#6-navigation-glasses)** | Guidance engine, dashboard, REST/WebSocket API, JSONL replay and device gateway, all [runnable from this repository](#3-try-it-in-five-minutes) | [Laptop webcam / video / still-image path](#61-how-the-guidance-works) with a lamp heuristic; synthetic perception eval | ESP32 wearable integration; distance sensing; [street evaluation](#61-how-the-guidance-works) |
| **[Hardware](#63-the-hardware)** | [Earlier prototype built and donated (20 units)](#63-the-hardware); v0.4 enclosure as editable geometry with checks | [Blender renders and staged scenes of v0.4](docs/GALLERY.md) (labelled as renders wherever shown) | [v0.4 physical fabrication, fit, fastening and assembly validation](#63-the-hardware) |
| **[Community](#5-evidence)** | Making instruction in 3 communities; an 85-response participant survey published with raw data [(§5)](#5-evidence) | [Build guide mirrored on OER Commons, MERLOT, Instructables, Thingiverse](#65-build-one-yourself) | Continued sessions; accuracy, battery and audio fixes in the order [the survey](#what-participants-reported) demands |
| **[Lifelog](#7-lifelog--the-memory-extension)** | [Frozen contracts (OpenAPI, SQLite schema, architecture, data boundaries)](#contracts-and-the-fence); demo website live; [app v0.1.1 installers for Windows, macOS, Linux, Android](#get-the-app) | Everything the website and app display runs on [**fictional showcase data**](#7-lifelog--the-memory-extension), labelled in the interface | Real capture, sync and inference wired into the app; [a signed iOS build (needs an Apple Developer certificate)](#get-the-app) |

**An earlier prototype was used at least once by 64 survey respondents (9 still use it) → [See Evidence](#5-evidence)**

<a name="timeline"></a>

**Latest:** 12 December 2026 — spoken guidance now defaults to short Mandarin prompts (1–3 words); traffic lights became prompt-only, never commands, and dropped to P3; an urgent prompt now interrupts older speech; every figure quoted in the docs is checked against [`facts.yml`](facts.yml) in CI; retention (9 of 64) became the [north star](docs/ROADMAP.md#north-star-retention). Earlier in December 2026 — the documentation became English-only (with a [one-page Chinese guide](docs/README.zh-CN.md)), the guidance engine was hardened, and the Lifelog site export shrank from about 636 MB to about 46 MB ([changelog](CHANGELOG.md)). November 2026 — Lifelog app v0.1.0 and v0.1.1 released and the demo website published. The project is fiscally sponsored by [HCB](https://hcb.hackclub.com/ai-glasses-for-navigation) (Hack Club), approved in December 2026. [Full timeline and dated updates →](docs/TIMELINE.md) · [Development roadmap →](docs/ROADMAP.md)

**What exists, and what still needs work.** The repository provides a working software demonstration and inspectable design assets. It does not yet establish a fully integrated, field-validated navigation device.

| Area | What exists | What still needs work |
|---|---|---|
| **Software** | Guidance rules, dashboard, REST/WebSocket interfaces, replay, device ingestion, and an optional laptop camera / speech path | Street-video evaluation, distance sensing, and ESP32 integration |
| **Enclosure** | Editable v0.4 geometry, exports, render scenes and source-geometry checks; a v0.5 ToF-sensor variant with its own checks | Physical scale calibration, measured components, mounting, cable routing, fabrication and fit |
| **Evaluation** | Repeatable structured-observation scenarios, repository tests, a synthetic perception eval (false prompts, misses, host latency, repeat suppression on generated lamps), a first labelled real-frame traffic-light measurement ([Evaluation](docs/EVALUATION.md)), a recorded run on 15 published photographs ([recorded run](docs/RECORDED_RUN_2026-11-05.md)), and a local recorded-video command that scores a private clip only after consent and redaction are attested | Consented field collection, message comprehension, and physical-prototype testing. The recorded-video command does not by itself supply a street result |
| **Community** | Outreach across four communities and making instruction in three, reaching nearly 60 people; 20 finished units with accessory kits donated (creator-reported); a completed 85-response participant survey with published raw data | Continued engagement; accuracy, battery and audio work prioritised from the survey findings |
| **Lifelog** | Public demo website and a five-platform app (v0.1.1; first installer release v0.1.0) over fictional showcase data; frozen API and storage contracts; privacy-first defaults | Wiring the real capture, sync and inference pipeline into the app shell; a signed iOS build once an Apple Developer certificate is available |

<a name="project-timeline"></a>

<details>
<summary><b>📅 Project timeline and dated updates</b> — from late 2024 to December 2026</summary>

### Project timeline

Development began in **early 2025** (building started in late 2024); the initial phase spanned nearly a year before the first GitHub publication in December 2025. The project predates this repository: GitHub records the published work, while the earlier building process and community activities are creator-reported history.

| Period | Milestone |
|---|---|
| **Late 2024 – throughout 2025** | Building and initial development; the early prototype and project direction take shape. Early documentation described tactile-paving navigation, crosswalk assistance, object search and voice interaction |
| **Late 2025** | Community work begins — outreach and practical explanation, continuing since |
| **December 2025** | First GitHub publication ([initial commit](https://github.com/DresdenGman/QuietFrame/commit/12b121a3), December 9, 2025 UTC) |
| **July 29, 2026** | Reproducible software prototype: hardware-free FastAPI core, interactive dashboard, JSONL replay and in-memory event history; an authenticated device-observation gateway, per-device rate limiting, packaging and CI followed in the same iteration |
| **September 18, 2026** | Continuous Facets v0.4 enclosure published with editable Blender files, GLB/STL exports, geometry checks, multiple rendered views and community and cost documentation |
| **August–November 2026** | Participant feedback survey: 85 bilingual responses, published with raw data and reproducible analysis — including the problems and the continued-use figures |
| **November 2026** | Project releases v1.8, v1.9 and v1.9.1 (v1.9.1 archived on Zenodo). Lifelog companion published: demo website and five-platform app (v0.1.0, then v0.1.1) over fictional showcase data — timeline, AI day summary, evidence-cited questions and object search; contracts frozen (PR #18) |
| **December 2026** | Repository made English-only (one-page Chinese guide kept); guidance-engine hardening; Lifelog site export reduced from ~636 MB to ~46 MB; v0.5 ToF-sensor housing; as-printed renders, lifestyle scenes and promotional stills — see the [changelog](CHANGELOG.md) |
| **Late 2025 – present** | Continuing community engagement in parallel with technical iteration |

**Dated updates:**

- **2026-12** — English-only repository, guidance-engine hardening (per-device repeat suppression, stricter input validation), rebuilt demo dashboard, and a much smaller Lifelog site.
- **2026-11-20** — Lifelog app released: [lifelog-v0.1.0](https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.0) and [lifelog-v0.1.1](https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.1), seven installer packages each across Windows, macOS, Linux and Android (Android APK unsigned; no iOS installer yet). The demo website and app received a full design polish the same day (plan from a design consultation, adjudicated against this project's constraints; post-polish axe accessibility scan: zero violations).
- **2026-11-19** — Lifelog demo website published. The frozen contracts were prepared contract-first on 2026-11-19 and merged as PR #18 early on 2026-11-20, ahead of the implementations.
- **2026-11-18** — A fiscal sponsorship application was submitted to HCB (Hack Club's fiscal sponsorship programme); it was approved on 2026-12-06.

The early development dates and community history are provided by the project creator; publication and software milestones are documented in the [commit history](https://github.com/DresdenGman/QuietFrame/commits/main/).

</details>

### What comes next — the v2 priorities

Every item below is on the list because a published measurement put it there ([full list with evidence, acceptance tests and cost](docs/V2_PRIORITIES.md)). In the published evaluations every measured failure was in perception confidence, coverage, audibility or endurance; separately, a December 2026 code review found two guidance-selection defects (a repeat cooldown recorded for messages that were never spoken, and an uncertain red light outranked by a crosswalk), fixed in PR #39.

| Priority | Work | Proposed change |
|:---:|---|---|
| **P0** | Crosswalk and obstacle coverage | Strengthen detection of crosswalk markings and near obstacles at walking height, and add crosswalk/obstacle fixtures to the regression fixture |
| **P1** | Outdoor audio | A louder or better-placed transducer, speaker-path gain and enclosure changes, and/or a bone-conduction transducer that leaves the ear open |
| **P2** | Battery | Duty-cycling first (camera and detector sleep between scans), then a larger cell if the enclosure's space and weight budget allows |
| **P3** | Traffic-light confidence calibration (prompt only) | Traffic lights stay prompts, never commands; calibration work continues only under the zero dangerous-direction gate. Users mostly need indoor finding and reading, not crossing decisions ([why P3](docs/V2_PRIORITIES.md)) |

Any v2 "improved" claim must pass four gates: at least one third-party replication ([REPLICATION.md](docs/REPLICATION.md) — none exist yet), scoring on consented near-field frames the project collects itself, both eval suites re-run and published next to the old numbers (including whatever got worse), and unchanged claim hygiene (survey results stay survey results; battery figures come only from the protocol).

---

<a name="5-evidence-at-a-glance"></a>

## 5. Evidence

Two sets of numbers, kept separate on purpose: **deployment** (units, users, responses) and **outreach** (communities contacted, people reached). Neither set counts daily active users; both are creator-reported project history, not an independently audited study.

**Deployment and survey (creator-reported deployment; survey published with raw data):**

| **20 finished units** | **64 people** | **85 responses** | **3 communities** |
|:---:|:---:|:---:|:---:|
| Donated with accessory kits (earlier prototype, not v0.4) | Used the glasses at least once | Feedback responses collected | Received practical making instruction |

**Outreach — the wider contact set:**

| **4 communities** | **Nearly 60 people** |
|:---:|:---:|
| Engaged through outreach | Blind or visually impaired people reached |

The 64 survey users are not a subset of the ~60 people reached: they may include sighted builders, organisers and volunteers, and the survey did not record vision status.

<a name="community-work-and-deployment"></a>

### Community work and deployment

<table>
<tr>
<td width="52%" valign="top"><img src="assets/community/community-collage.png" alt="Four-panel collage of community sessions: outdoor Q&A booth; classroom session; leaf-craft activity; outdoor table discussion" width="100%" /><br /><sub>Four photographs from community sessions, supplied by the creator: an outdoor Q&amp;A booth, a classroom session (the creator presenting the earlier hardware prototype to residents), a leaf-craft activity, and an outdoor table discussion. Faces are softened for privacy. Also kept, not shown here to avoid repeats: the <a href="assets/community/community-classroom.png">classroom photograph</a> on its own; the unsoftened <a href="assets/community/community-leaf-workshop.jpg">leaf-craft photograph</a>; a <a href="assets/community/community-build-workshop.png">build workshop</a> photograph; a <a href="assets/community/community-pair.png">two-panel crop</a>; and a smaller, more heavily blurred <a href="assets/community/in-person-session.png">copy</a>.</sub></td>
<td width="48%" valign="top">

Beginning in late 2025, the project expanded from building the device to sharing it through community engagement. The project creator reports reaching **nearly 60 blind or visually impaired people across four communities** and providing **explanations of how to make the device in three communities**.

The emphasis is on **affordable hardware and knowledge that communities can retain**. Making instruction is intended to help local participants continue without relying on the creator for ongoing funding or material donations — the model transfers know-how instead of requiring recurring personal sponsorship.

Separately, the creator reports a deployment step in the same three communities: **20 assembled units of the earlier prototype, plus additional parts kits**, handed over to participants. That is a count of devices built and shared, not of devices in current use — the survey below asked about continued use separately (9 of 64 users still using). The 64 users and 85 responses come from the participant survey analysed below, whose respondents include people from community sessions, presentations and the online guide, so they are not limited to the three communities that received making instruction.

These figures are creator-reported project history, not an independently audited deployment study; neither set counts daily active users, and independent production volume, long-term use and improvements in mobility have not been quantified. Participant names and health records are not included. [Community and cost details →](docs/COMMUNITY_AND_COST.md)

</td>
</tr>
</table>

### What participants reported

In August–November 2026, an anonymous survey offered in Chinese and English collected **85 responses** (49 in Chinese, 36 in English) from people who had encountered the project — at assembly sessions, through trying or keeping the earlier prototype, at presentations, or via the online guide. Full results, method and limitations: [Participant feedback](docs/FEEDBACK.md), with the [raw responses](data/feedback/participant-feedback-survey-responses-2026.csv) and a script that recomputes every number.

| **85** | **64** | **3.47 / 5** | **9 of 64** |
|:---:|:---:|:---:|:---:|
| Survey responses | Had used the glasses at least once | Mean helpfulness, rated by those users | Still using them at survey time |

<table>
<tr>
<td><img src="assets/feedback/helpfulness.png" alt="Bar chart of helpfulness ratings from the 64 respondents who had used the glasses: 2 rated 1, 8 rated 2, 20 rated 3, 26 rated 4 and 8 rated 5, a mean of 3.47 out of 5" /></td>
<td><img src="assets/feedback/problems.png" alt="Bar chart of problems reported by the 64 respondents who had used the glasses: inaccurate prompts 48 percent, battery life 36 percent, connection instability 27 percent, unclear audio 28 percent, fit 22 percent, complexity 14 percent, privacy concerns 9 percent, and 17 percent reported no problems" /></td>
</tr>
<tr><td align="center">Helpfulness, as rated by users themselves</td><td align="center">Problems, reported on the same survey</td></tr>
<tr>
<td><img src="assets/feedback/improve-first.png" alt="Bar chart of the one improvement respondents most wanted fixed first, all 85 respondents: more accurate prompts 29, longer battery life 16, clearer audio 11, durability 10, simpler operation 7, comfort 6, teaching and set-up support 3, other 3" /></td>
<td><img src="assets/feedback/participation.png" alt="Bar chart of how the 85 respondents took part: joined a hands-on build session 24, saw a demonstration only 21, tried the glasses 22, received and kept a pair 9, followed the online guide 3, organised or taught a session 3, other 3" /></td>
</tr>
<tr><td align="center">If one thing is fixed first — all 85 respondents</td><td align="center">How respondents took part — all 85 responses</td></tr>
</table>

Three findings set the project's priorities:

- **Prompt accuracy is the central problem.** 48% of users said prompts were inaccurate or missed important information, and "more accurate prompts" was the single most-chosen improvement (29 of 85). A synthetic fixture eval counts false prompts and misses on generated lamps ([EVAL.md](docs/EVAL.md)); a separate local command can score a consented, redacted clip on one machine ([RECORDED_EVAL.md](docs/RECORDED_EVAL.md)). No stronger field claim is warranted — see the [roadmap](docs/ROADMAP.md).
- **Battery and audio follow.** 36% of users found the battery did not last long enough (one reported under an hour of continuous use), and 28% found the audio or instructions unclear.
- **Continued use is weak, and it is reported here rather than smoothed over.** Of the 64 users, 9 still use the glasses, 19 use them less than before and 35 have stopped (one further response contradicts itself and is flagged in the full report).

> "Reading medicine labels and bus stop signs for me."
> — Survey respondent who kept a pair, rated the glasses 5/5, still using (quoted with permission; 68 of 85 respondents agreed to anonymous quotation)

> "Walking along the corridor, it told me about the stacked boxes ahead in time — I felt them, and they were there — so I did not trip over them."
> — Respondent who kept a pair, rated 5/5, still using (translated from Chinese)

The survey covers the broader project and the earlier prototype, not the v0.4 enclosure. It was run by the project itself with a self-selected sample, and 51 of the 85 responses were not filled in on the form directly by the respondent — 34 were entered by a family member or volunteer, 14 were recorded by an organiser, and 3 were completed another way. The [full report](docs/FEEDBACK.md#limitations-of-this-data) explains what that means for reading the numbers. Individual moments behind the numbers: [Outcome cases](docs/OUTCOME_CASES.md) — seven cases from consenting respondents, each with the friction the same respondent reported. How the project got here, from late 2024 onward: [Timeline](docs/TIMELINE.md).

<a name="outcome-cases"></a>

<details>
<summary><b>📖 Seven outcome cases</b> — the individual moments behind the numbers</summary>

**Seven outcome cases** — each from a respondent who consented to anonymous quotation, published next to the friction the same person reported ([read them in full](docs/OUTCOME_CASES.md)):

| # | Moment | Helpfulness | Status at survey time | What it shows |
|:---:|---|:---:|---|---|
| 1 | The blood-pressure pills moved to a different box (reading labels) | 4/5 | Using it less | The reading aloud removed a repeated daily act of asking for help |
| 2 | Medicine labels and bus stop signs (reading text) | 5/5 | Still using | Full marks — beside one of the worst battery reports (under an hour of continuous use) |
| 3 | The cardboard boxes in the corridor (obstacle warning, verified by touch) | 5/5 | Still using | The user verified the prompt themselves: that is how trust gets built |
| 4 | Steps and a coffee mug (ahead of the cane) | 5/5 | Still using | Advance notice "before my cane touched them"; the friction (heat, a family member's unease about the camera) is a product problem |
| 5 | The badly propped-up bicycle (outdoor warning) | 3/5 | Using it less | The only outdoor near-miss case; its friction points at outdoor audio |
| 6 | Milk and juice in the fridge (telling similar objects apart) | 4/5 | Still using | Telling apart two cartons that feel almost identical — something touch cannot do |
| 7 | Listen to it first, then check for myself (independence) | 5/5 | Still using | From "ask my family" to "listen first, then check myself" — "one more way", not a replacement |

</details>

<a name="measured-evaluations"></a>

### Measured evaluations — published whether or not they flatter the system

| Evaluation | What was measured | Headline result |
|---|---|---|
| **[Camera path on labelled real frames](docs/EVALUATION.md)** | 215 labelled driving frames, 321 annotated traffic lights (Bosch Small Traffic Lights benchmark); the production heuristic, untuned | **Not a pass.** On 61 single-state red/green frames the path committed to a state on 4 (coverage 6.6%), 3 of them correct; it abstained on 57. Its one wrong call was the dangerous direction: **a red light read as green**. Green was also emitted on 2 of 104 frames with no labelled light. Crop classification abstained on all 24 lit crops |
| **[Recorded run on 15 published photographs](docs/RECORDED_RUN_2026-11-05.md)** | Red, green and amber signals, crosswalks, hallway obstacles and empty scenes (CC-licensed and public-domain images; frames deleted after the run) | **0 guidance false positives**, 2 misses, 1 true positive, 12 true negatives; 1 of 11 labelled targets matched. Correct reads mostly sat under the 0.70 gate (0.27–0.44), so the engine said "uncertain". Host latency: mean 13.1 ms, max 50.9 ms per frame — not a field figure |
| **[Synthetic regression fixture](docs/EVAL.md)** | Generated lamp and object-absence frames | A regression test (not an evaluation) run in CI: false prompts, misses, per-frame time and repeat suppression, with perception errors separated from guidance-rule outcomes. Says nothing about street performance |
| **[Battery endurance](docs/BATTERY_TEST.md)** | Protocol: continuous guidance use, check-ins every 15 minutes, three runs | **Protocol defined; no measurement recorded yet.** The creator reports about 3 h 15 min per charge in everyday mixed use — anecdotal, not a protocol result |

Neither real-image evaluation is a street test. Together they show where the work is: in these two runs the guidance rules made no errors and every failure was on the perception side; the guidance-selection defects found in code review are listed in the [changelog](CHANGELOG.md).

---

<a name="6-extension-one--navigation-glasses"></a>

## 6. Navigation glasses

### 6.1 How the guidance works

The intended wearable pipeline starts with a camera, turns visual input into observations, applies guidance rules and communicates the result through audio. Observations can come from the demo scenarios, a JSONL replay file, the authenticated device gateway, or an optional laptop webcam, video file or still image — that laptop path is not a field-tested recognizer and not a certified aid. All of them pass through the same engine:

```mermaid
flowchart TD
    A[Demo scenarios or recorded JSONL observations] --> C[Validate structured observation]
    B[Authenticated device observation gateway] --> C
    W[Laptop webcam, video file, or still image] --> P[Local vision adapter]
    P --> C
    C --> D[Guidance engine]
    D --> E[Confidence checks and repeated-message suppression]
    E --> F[Text on the dashboard, REST, WebSocket, or CLI]
    E --> S[Optional local or browser speech]
    E --> G[Temporary in-memory event history]
    H[ESP32 and wearable audio] -.-> B
```

Observations carry a category and a confidence value, plus fields such as traffic-light state, obstacle distance or object label. Deterministic rules then apply:

| Input | Guidance |
|---|---|
| **Traffic light** | Prompt only, **never actionable** (since December 2026). Red → an **urgent prompt** ("红灯。" / "Red light.") that interrupts other speech but is not a command. Green → informational, non-actionable — the engine cannot decide whether crossing is possible. An unknown state → an uncertainty message |
| **Obstacle** | At 1.5 metres or less, a nearby-obstacle warning; otherwise a general caution. The laptop camera adapter attaches no distance, so a bounding box can never become the nearby-obstacle warning |
| **Crosswalk** | A message about orientation and checking the signal |
| **Low confidence** | Anything below the **0.70** threshold produces an uncertainty message marked non-actionable |
| **Repetition** | The same guidance category is suppressed within a three-second cooldown, tracked separately for each device; informational green-light messages are suppressed the same way |
| **Invalid values** | Negative, non-finite or non-numeric distances and confidences produce a non-actionable status message, including from replay files |

These rules respond to supplied observations; they do not prove a camera read the scene correctly. **Spoken guidance defaults to Mandarin Chinese** (`zh-CN`) and is kept to 1–3 words ("人行横道。", "柱子，很近。"); set `QUIETFRAME_LOCALE=en` for English. Each guidance event also carries a longer `detail` sentence for the dashboard. The demo interface and the documentation are in English (a [one-page Chinese guide](docs/README.zh-CN.md) is the exception). **Data handling:** the demo keeps the latest 100 guidance events in process memory (timestamp, category, confidence, severity, actionability, message text) and clears them on restart; it retains no raw frames, audio, location or device IDs. [Architecture](docs/ARCHITECTURE.md) · [Device gateway](docs/HARDWARE_GATEWAY.md) · [Data boundaries](docs/DATA_BOUNDARIES.md)

<details>
<summary><b>🧩 Components</b> — what each part of the software does today</summary>

| Component | What it does today |
|---|---|
| **FastAPI service** | Validates observations and exposes the demo dashboard, REST endpoints and WebSocket interface |
| **Guidance engine** | Converts traffic-light, obstacle and crosswalk observations into text guidance, with confidence and repetition handling |
| **Replay tool** | Runs recorded JSONL observations through the same guidance rules for reproducible inspection |
| **Device gateway** | Accepts observations with a matching token in hardware mode; defaults to 120 requests per minute per device |
| **Camera and perception** | A laptop webcam, video file or still image can feed an OpenCV lamp heuristic; an optional Apache-2.0 YOLOX file adds a short COCO object allowlist. Neither path measures distance or establishes street accuracy |
| **Audio and interaction** | Optional `edge-tts` or `pyttsx3` reads the guidance sentence; the dashboard can use the browser's speech API. This is not a conversational assistant or a wearable speaker |
| **Power and enclosure** | The design provides an enclosure study. Measured electronic-part dimensions, power requirements, fastening and physical assembly still require verification |

Setting hardware mode enables the observation endpoint; it does not automatically connect an ESP32, run a vision model or produce speech. Device IDs are used separately, for in-memory rate limiting only. Future camera, recording or cloud integrations have separate data-handling requirements.

</details>

<a name="safety-note"></a>

<details>
<summary><b>🛡 The low-confidence behaviour code</b> — five rules for when the glasses are unsure</summary>

**The low-confidence behaviour code** ([Safety Note v0.1](docs/SAFETY_NOTE.md)) — *when the glasses are unsure, they must admit "I don't know", never invent instructions:*

| Rule | In practice |
|---|---|
| **1. Low confidence = report uncertainty only** | Below 0.70, only an uncertainty notice, marked non-actionable; no "turn left / turn right / go forward" |
| **2. Unknown light = no hint that it is OK to go** | Traffic lights are prompts, never commands. Red → "红灯。" ("Red light."), an urgent but non-actionable prompt; green → "绿灯，未确认。" ("Green, unconfirmed."), reported only, with no crossing permission; unknown → "灯色不明。" ("Light unclear."), non-actionable. The eval gate requires **zero dangerous-direction errors** (a confident green on a frame that is not green) |
| **3. Uncertain distance = caution only** | Sufficient confidence and ≤ 1.5 m → a near-obstacle warning; sufficient confidence with distance > 1.5 m or unknown → "前方有障碍。" ("Obstacle ahead.") with no avoidance manoeuvre; confidence below 0.70 → only the Rule 1 uncertainty notice; invalid distances → a non-actionable notice |
| **4. Do not bombard the user** | The same message category is not repeated within 3 seconds (after PR #39, only guidance actually output starts the cooldown) |
| **5. Always an aid, never the decision-maker** | No crossing decisions; traffic rules always take priority over device prompts |

The navigation guidance never promises safety or independent travel, and the navigation package never records or saves video, audio or location (Lifelog capture, §7, is a separate opt-in package and is not yet wired in); the guidance rules are never changed without first passing a reproducible JSONL replay test.

</details>

**The gate in motion.** Five observations against the 0.70 line — what clears it becomes a short prompt, what does not becomes "uncertain":

<img src="assets/svg/confidence-gate.svg" alt="Animated bar chart of five observations. Red light 0.96, crosswalk 0.85 and a pole at 1.1 metres 0.78 clear the 0.70 gate and become short Chinese prompts. A green light at 0.66 and an unknown object at 0.40 do not, and the only output is 不确定 (uncertain)." width="100%" />

**One voice, newest urgent thing first.** With one earpiece, a late warning is worse than none. An urgent prompt clears the queue and cuts off the sentence being spoken; ordinary prompts keep only the newest one waiting ([`quietframe/speech.py`](quietframe/speech.py)):

<img src="assets/svg/speech-preemption.svg" alt="Animated timeline: the glasses are saying 前方有障碍 (obstacle ahead) with 人行横道 (crosswalk) waiting. An urgent 红灯 (red light) prompt arrives, interrupts the current sentence, drops the waiting one, and is spoken at once." width="100%" />

### 6.2 What the glasses are for — and what is implemented

| Workflow | Intended assistance | Current repository scope |
|---|---|---|
| **Tactile-paving navigation** | Recognise a path, describe alignment, identify nearby obstacles | The current demo handles obstacle observations; it does not implement a complete tactile-path pipeline |
| **Crosswalk and traffic-light awareness** | Identify a crosswalk; communicate light observations with uncertainty | The engine handles structured crosswalk and red/green/unknown inputs. Live recognition accuracy and safe crossing are not established |
| **Object search** | Find a named object; give location cues | Not integrated into the current demo (Lifelog's object finder, §7, covers the memory side) |
| **Tactile math plates (desk use)** | Hear the tour of a 3D-printed [Tactile Math Atlas](https://github.com/DresdenGman/Tactile-Math-Atlas) plate when its NFC tag is read | `quietframe-tactile`, `/api/tactile/*` and a `/tactile` page speak only the bundled, hash-checked tours of 32 plates; tags are read by a USB reader on the computer (the glasses have no NFC radio). Tag text and UIDs are never spoken, stored or returned, and the guidance rules are unchanged. Not yet tried with a real tag, reader or student — [details](docs/TACTILE_MATH_ATLAS.md) |
| **Voice interaction** | Ask and receive spoken help without a visual display | Optional local or browser speech reads a guidance sentence aloud. It does not hold a conversation, and low-confidence vision never becomes a spoken command |

<a name="62-the-physical-glasses"></a>

### 6.3 The hardware

*The earlier hardware prototype — the one that was donated and used — photographed in five views, shown at the [top of this page](#quietframe). These are photographs of the physical unit. A six-view version, which adds the frame beside a laptop, calipers and a spool of cable, is kept at [assets/hardware-six-panel.png](assets/hardware-six-panel.png).*

The current enclosure direction, **Continuous Facets v0.4**, is a lensless wraparound design study: a straighter brow, clipped corners and integrated temple surfaces, published as editable Blender geometry with GLB/STL exports and geometry checks. It has **not** been fabricated or deployed; the checks cover topology, intersections and containment, not calibrated units, component fit, thermal behaviour or assembly tolerances.

Its continuous surfaces come from the housing itself: six original exterior skin patches were replaced rather than enclosed by a second outer body, while the complete original assembly remains available in a separate reference collection. The lower body and upper cover are editable parts. The package includes a Blender assembly, a preserved source reference, GLB preview, shell STL exports, construction scripts and reproducible render scenes. The initial concept board set the visual direction; the published product views are rendered from the editable Blender geometry. The v0.4 STL exports are not production-validated printing files.

**v0.5-tof** adds a forward-facing time-of-flight distance window and a drop-in cradle at the centre of the bridge for a generic GY-530 (VL53L0X) module (13.3 × 10.5 mm board, 30–2000 mm range, 25° field of view, about US$1.44), with a corner alternative for the Pololu #3692 (VL53L4CD) carrier. The v0.4 files are read-only; the lower shell and cover are regenerated as modified copies. The board dimensions come from seller listings, not a manufacturer drawing — measure the board you receive before printing. [v0.5-tof design →](design/v0.5-tof/README.md)

<table>
<tr>
<td width="25%"><img src="assets/renders/02_front.jpg" alt="Render: v0.4 as it would look printed in grey PLA, front view" width="100%" /></td>
<td width="25%"><img src="assets/renders/03_side.jpg" alt="Render: v0.4 as it would look printed in grey PLA, side view" width="100%" /></td>
<td width="25%"><img src="assets/renders/04_top.jpg" alt="Render: v0.4 as it would look printed in grey PLA, top view" width="100%" /></td>
<td width="25%"><img src="assets/renders/05_rear.jpg" alt="Render: v0.4 as it would look printed in grey PLA, rear view" width="100%" /></td>
</tr>
<tr><td align="center"><sub>02 · Front</sub></td><td align="center"><sub>03 · Side</sub></td><td align="center"><sub>04 · Top</sub></td><td align="center"><sub>05 · Rear</sub></td></tr>
<tr>
<td><img src="assets/renders/06_detail.jpg" alt="Render: camera aperture and simulated layer lines on the front corner of v0.4" width="100%" /></td>
<td><img src="assets/renders/07_open_housing.jpg" alt="Render: the two v0.4 housing parts as they would look printed, side by side: the open lower shell and the cover (not fabricated)" width="100%" /></td>
<td><img src="assets/renders/macros/macro_layers.jpg" alt="Render: macro of simulated 0.20 mm layer lines on a grey PLA wall" width="100%" /></td>
<td><img src="assets/renders/macros/macro_top_skin.jpg" alt="Render: macro of the ironed top skin and perimeters" width="100%" /></td>
</tr>
<tr><td align="center"><sub>06 · Detail</sub></td><td align="center"><sub>07 · Open housing</sub></td><td align="center"><sub>Macro · layer lines</sub></td><td align="center"><sub>Macro · top skin</sub></td></tr>
<tr>
<td><img src="assets/renders/macros/macro_clear_petg.jpg" alt="Render: macro of translucent blue PETG layers" width="100%" /></td>
<td><img src="assets/renders/v0.5/v05_center_front.jpg" alt="Render: v0.5 with the ToF window at the centre of the bridge, front view" width="100%" /></td>
<td><img src="assets/renders/v0.5/v05_center_window.jpg" alt="Render: v0.5 close-up of the ToF window with a generic sensor board behind it" width="100%" /></td>
<td><img src="assets/renders/v0.5/v05_corner_gy530_front.jpg" alt="Render: v0.5 corner variant with a GY-530 board, front view" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Macro · clear PETG</sub></td><td align="center"><sub>v0.5 · centre window</sub></td><td align="center"><sub>v0.5 · window close-up</sub></td><td align="center"><sub>v0.5 · corner, GY-530</sub></td></tr>
</table>

*The v0.4 views and close-ups, and the v0.5-tof housings (a fourth v0.5 view, the corner variant with the Pololu board, is at [v05_corner_pololu_front.jpg](assets/renders/v0.5/v05_corner_pololu_front.jpg)). All Blender renders — not photographs. The sensor boards drawn in v0.5 are a generic layout on the board outline, not the real GY-530 or Pololu layout.*

*The two v0.4 housing parts as they would come off the printer: the open lower shell (nose supports in place), showing the cavity the electronics would occupy, and the cover. Blender render — not a photograph.*

<table>
<tr>
<td width="33%"><img src="assets/renders/colours/colour_grey.jpg" alt="Render: v0.4 in grey PLA" width="100%" /></td>
<td width="33%"><img src="assets/renders/colours/colour_black.jpg" alt="Render: v0.4 in matte black PLA" width="100%" /></td>
<td width="33%"><img src="assets/renders/colours/colour_white.jpg" alt="Render: v0.4 in white PLA" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Grey PLA</sub></td><td align="center"><sub>Matte black PLA</sub></td><td align="center"><sub>White PLA</sub></td></tr>
<tr>
<td><img src="assets/renders/colours/colour_orange.jpg" alt="Render: v0.4 in signal orange PLA" width="100%" /></td>
<td><img src="assets/renders/colours/colour_sage.jpg" alt="Render: v0.4 in sage green PLA" width="100%" /></td>
<td><img src="assets/renders/colours/colour_navy_petg.jpg" alt="Render: v0.4 in navy PETG" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Signal orange PLA</sub></td><td align="center"><sub>Sage green PLA</sub></td><td align="center"><sub>Navy PETG</sub></td></tr>
<tr>
<td><img src="assets/renders/colours/colour_silk_silver.jpg" alt="Render: v0.4 in silk silver PLA" width="100%" /></td>
<td><img src="assets/renders/colours/colour_clear_petg.jpg" alt="Render: v0.4 in translucent blue PETG" width="100%" /></td>
<td><img src="assets/renders/colours/colour_two_tone.jpg" alt="Render: v0.4 with a charcoal shell and an orange cover" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Silk silver PLA</sub></td><td align="center"><sub>Translucent blue PETG</sub></td><td align="center"><sub>Charcoal + orange two-tone</sub></td></tr>
</table>

*The same geometry rendered in nine filaments. Visualisations only: none of these colourways has been printed on the v0.4 geometry. All nine on one sheet: [contact_sheet.jpg](assets/renders/colours/contact_sheet.jpg).*

*Staged scenes, promotional stills and the two worn concept studies are shown in the [Showcase](#showcase) near the top of this page.*

**More images:** the front, side, top and rear views, layer-line macros, the v0.5 ToF housings, the staged desk and workbench scenes, three lifestyle scenes (hallway, window desk, bedside), three promotional stills, and two worn concept studies (generated design-study images, not photographs of participants) are in the [gallery](docs/GALLERY.md), each with its provenance. [Open the model and inspect the checks →](design/v0.4/README.md)

<a name="63-cost-what-a-build-actually-runs"></a>

### 6.4 Cost

Reducing hardware cost is central to the project, alongside sharing the knowledge needed to make it.

| Build context | Hardware-only cost | Basis |
|---|---|---|
| **Earlier prototype built in China** | **Under US$20 per unit** | The creator's reported cost for the earlier build |
| **Estimated US build** | **Under US$35 per unit** | The creator's estimate; not yet verified against a supplier quotation |
| **US reference build, itemised (US-built hardware BOM)** | **US$32.29 in parts** | The speaker reference build priced part by part on 2026-11-05; conditions — and the configurations that exceed $35 — are stated in [BOM_PRICING.md](docs/BOM_PRICING.md) |
| **New v0.4 enclosure** | **Not separately costed** | Digital design awaiting fabrication and assembly validation |

Amounts exclude a phone or computer, cloud services, tools, labour and other non-hardware expenses; shipping, taxes and enclosure fabrication are not in the $32.29 parts total. The earlier prototype's cost is not a verified cost for manufacturing v0.4. [Cost details →](docs/COMMUNITY_AND_COST.md#hardware-cost)

<details>
<summary><b>The US$32.29 reference build, part by part</b> — single-unit list prices, in stock on 2026-11-05, shipping and tax excluded</summary>

| BOM row | Part | Supplier | Price |
|---|---|---|---:|
| A1 + A2 (camera + main board) | Seeed Studio XIAO ESP32S3 Sense (SKU 113991115) — ESP32-S3, OV2640 camera, mic, Wi-Fi/BLE, onboard LiPo charging, 21 × 17.8 mm | Seeed Studio (direct) | $13.99 |
| A3 (battery) | Adafruit LiPo 3.7 V 400 mAh (PID 3898) | Adafruit | $6.95 |
| A4 (audio amp) | Adafruit MAX98357A I2S amplifier breakout (PID 3006) | DigiKey | $5.95 |
| A4 (speaker) | SparkFun Thin Speaker 8 Ω 0.5 W (COM-15350) | SparkFun | $1.50 |
| A5 (cables) | Adafruit JST-PH leads (PID 1131 + PID 3814) | Adafruit | $2.70 |
| B1 + B2 (shell set) | v0.4 STLs home-printed in PETG — measured mesh volume 36.49 cm³; booked 30 g including supports and failed-print allowance, at $15.49/kg filament | Filament (Amazon US) | $0.50 |
| B3 + B4 (nose pads + screws) | Allocated per unit from a $6.99 eyeglass repair assortment | Amazon US | $0.70 |
| | **Total (speaker build, parts only)** | | **$32.29** |

- **US "under $35" holds for this reference build — a $2.71 margin — with conditions.** It needs the board at Seeed's direct price (the same board at a US retailer, $19.95, takes the total to $38.25) and the speaker option (a bone-conduction transducer, $8.95, takes it to $39.74). A print-service shell instead of home printing would add roughly $10–25.
- **China "under $20" is plausible, on weaker evidence.** A China-sourced variant with a generic ESP32-S3 CAM board totals about $16.05, but that board (about 50 × 40 mm) matches the function, not the glasses' fit; with the same XIAO board the China total is about $21.51.
- This is a buyable-today reference build, not a retroactive record of the parts in the 20 earlier units — those part numbers were never recorded. The optional v0.5-tof distance sensor (GY-530, about US$1.44) is not in this total. [Full pricing and caveats →](docs/BOM_PRICING.md)

</details>

<a name="64-build-one-yourself"></a>

### 6.5 Build one yourself

- **Enclosure:** [v0.4 model, downloads and geometry checks](design/v0.4/README.md) — Blender assembly, GLB preview, STL exports, construction scripts.
- **Parts:** [priced bill of materials](docs/BOM_PRICING.md) for the US reference build.
- **Software:** run the demo ([§3](#3-try-it-in-five-minutes)); the guidance engine needs no hardware.
- **Electronics:** [modules, power and wiring](docs/ELECTRONICS.md) — no custom PCB; off-the-shelf modules (XIAO ESP32S3 Sense with its OV2640 camera and microphone, a 3.7 V 400 mAh LiPo charged by the board, a MAX98357A I2S amplifier and a thin 8 Ω speaker, JST-PH leads; optional GY-530 ToF sensor on 3V3 only, never 5 V for v0.5). Full [bilingual bill of materials](docs/BOM_BILINGUAL.md).
- **Assembly:** the [assembly card](docs/ASSEMBLY_CARD.md) is written for first-time makers — about 60–90 minutes, not counting 3D printing; connect the battery last.
- **Problems:** [troubleshooting](docs/TROUBLESHOOTING.md) · [model downloads](docs/MODEL_DOWNLOAD.md).
- **Replicate it — and publish what happened:** the most important claim here is that the glasses can be built from the public documentation alone. No independent replication exists yet; the [replication protocol](docs/REPLICATION.md) has a log template, and a replication that fails is still evidence.
- **The bilingual build guide, mirrored:** [OER Commons](https://oercommons.org/courses/low-cost-ai-navigation-glasses-bilingual-build-guide-for-assistive-makers) · [MERLOT](https://www.merlot.org/merlot/viewMaterial.htm?id=824240304) · [Instructables](https://www.instructables.com/Low-Cost-AI-Navigation-Glasses-Build-an-Open-Sourc/) · [Thingiverse model](https://www.thingiverse.com/thing:7414404)

---

<a name="7-extension-two--lifelog"></a>

## 7. Lifelog — the memory extension

Lifelog is an opt-in companion in the fenced subproject [`lifelog/`](lifelog/). The glasses answer *"what is in front of me right now?"*; Lifelog explores *"what happened in my day?"* — on hardware the owner controls, with the same honesty rule: evidence or *uncertain*, never invention.

**Privacy by default:** local-first is on, audio stays off until the owner acknowledges a consent notice, faces are detected only to be blurred, and raw audio is deleted after a successful transcription. The full defaults are listed under [Privacy defaults](#privacy-defaults) below.

> [!CAUTION]
> **Fictional showcase data.** The website and the app present a synthetic sample day, labelled as such in the interface. Lifelog is a research prototype: not a navigation aid, not a medical device, not a certified assistive product.

**[▶ Open the Lifelog demo site](https://dresdengman.github.io/QuietFrame/)**

<img src="assets/svg/lifelog-loop.svg" alt="Animated loop of five steps: capture a frame every five minutes with audio only after consent; keep it on the owner's hardware with local-first on; understand it as a day summary; ask questions answered with cited evidence or not in records; forget with automatic deletion after 14 days." width="100%" />

<table>
<tr>
<td width="50%"><img src="assets/screens/web-home.jpg" alt="Screenshot of the Lifelog demo website home page: a SAMPLE DATA label leads the status bar, then a large photograph from the sample day and the year 2026 with a short summary of days remembered, paused and deleted" width="100%" /></td>
<td width="50%"><img src="assets/screens/web-ask.jpg" alt="Screenshot of the Lifelog website Ask page: the heading Ask the record, a note that answers are phrased only from the day's frames and transcript and that the page says so when the record does not support an answer, and a list of suggested questions" width="100%" /></td>
</tr>
<tr>
<td align="center"><sub><b>Website · Year</b> — the "Sample data" label leads every page</sub></td>
<td align="center"><sub><b>Website · Ask the record</b> — answers only from the day's frames and transcript</sub></td>
</tr>
<tr>
<td><img src="assets/screens/app-today.jpg" alt="Screenshot of the Lifelog desktop app Today page: a dashed banner says all records are fictional showcase data and no real capture is running; a recording card with a pause button; counts of 162 frames, 14 segments and 5 places; devices list with the watch's audio off until turned on in Privacy" width="100%" /></td>
<td><img src="assets/screens/app-ask-closest.jpg" alt="Screenshot of the Lifelog app Ask page: the question Where did I put the screwdriver today returns not in records, says the question has no answer in the sample day and it will not answer a different question in its place, and offers the closest prepared question, Where did I put the screws" width="100%" /></td>
</tr>
<tr>
<td align="center"><sub><b>App · Today</b> — audio stays off until turned on in Privacy</sub></td>
<td align="center"><sub><b>App · Ask</b> — no answer to a question it was not asked; the closest one is offered instead</sub></td>
</tr>
<tr>
<td><img src="assets/screens/app-timeline.jpg" alt="Screenshot of the Lifelog app Timeline page: the sample day laid out segment by segment with times and frames" width="100%" /></td>
<td><img src="assets/screens/app-privacy.jpg" alt="Screenshot of the Lifelog app Privacy page: local-first, ambient audio, auto-delete and delete-day controls with their explanations" width="100%" /></td>
</tr>
<tr>
<td align="center"><sub><b>App · Timeline</b> — the day, segment by segment</sub></td>
<td align="center"><sub><b>App · Privacy</b> — local-first on, audio off, deletion explained</sub></td>
</tr>
</table>

*Screenshots of the website and the desktop app built from this repository in December 2026. Everything they show is sample data.*

**The sample day, frame by frame.** These are the photographs the demo uses for its sample day — sample data, lightly blurred as on the site:

<table>
<tr>
<td width="25%"><img src="lifelog/web/public/showcase/photos/hero/hero-01-home-desk-packing-720.jpg" alt="Sample-day photograph: wrapping an old desk lamp in a cloth at a home desk to take it out" width="100%" /></td>
<td width="25%"><img src="lifelog/web/public/showcase/photos/hero/hero-03-street-walk-to-tram-720.jpg" alt="Sample-day photograph: walking along a street towards the tram" width="100%" /></td>
<td width="25%"><img src="lifelog/web/public/showcase/photos/hero/hero-05-cafe-lamp-diagnosis-720.jpg" alt="Sample-day photograph: at a repair café, a hand points into the opened base of an old desk lamp beside a multimeter" width="100%" /></td>
<td width="25%"><img src="lifelog/web/public/showcase/photos/hero/hero-08-cafe-parts-bin-720.jpg" alt="Sample-day photograph: a parts bin at the repair café" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Packing at the desk</sub></td><td align="center"><sub>Walk to the tram</sub></td><td align="center"><sub>Repair café · the lamp</sub></td><td align="center"><sub>The parts bin</sub></td></tr>
<tr>
<td><img src="lifelog/web/public/showcase/photos/hero/hero-11-library-holds-desk-720.jpg" alt="Sample-day photograph: the holds desk at a community library" width="100%" /></td>
<td><img src="lifelog/web/public/showcase/photos/hero/hero-12-tram-line4-evening-720.jpg" alt="Sample-day photograph: tram line 4 in the evening" width="100%" /></td>
<td><img src="lifelog/web/public/showcase/photos/hero/hero-13-home-kitchen-dinner-720.jpg" alt="Sample-day photograph: dinner in a home kitchen" width="100%" /></td>
<td><img src="lifelog/web/public/showcase/photos/hero/hero-14-home-desk-evening-720.jpg" alt="Sample-day photograph: the home desk in the evening" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Library holds desk</sub></td><td align="center"><sub>Tram line 4, evening</sub></td><td align="center"><sub>Dinner at home</sub></td><td align="center"><sub>Back at the desk</sub></td></tr>
</table>

On 2026-11-20 the website and app received a full design polish: the plan came from a design consultation and was adjudicated against this project's own constraints before implementation — among them no readable text below 13 px and a dark-mode heatmap scale that never reaches near-white, to avoid glare for low-vision readers. A post-polish axe accessibility scan reported zero violations. The app carries the same design tokens.

### The eight functions

<img src="assets/svg/ask-honesty.svg" alt="Animated cards: an exact question is answered with a cited record; a different question gets no answer and the closest prepared question is offered; a question with no support says not in records." width="100%" />

| # | Function | What it does |
|:---:|---|---|
| 1 | **All-day capture** | The glasses take timed frames; the watch records audio in chunks — only after an explicit consent acknowledgement. Both sync automatically to the owner's own machine |
| 2 | **Cloud / NAS backup** | Backup to a home NAS, or to a cloud target only when local-first is switched off |
| 3 | **AI day summary** | A four-part summary of the day: where you went, what you did, who you met, what was said |
| 4 | **Timeline review** | The day replayed hour by hour, with a film strip of scene frames |
| 5 | **Ask your day** | Questions answered from the stored record; every answer cites evidence with a timestamp that jumps to the moment — and shows its audit trail (how many records were considered, how many cleared the evidence bar). No evidence, no invented answer |
| 6 | **Object finder** | Everyday items tracked to their last confirmed sighting: time, place, and the frame itself. A later, weaker sighting never overwrites the last confirmed position |
| 7 | **Uncertainty, marked** | Anything below the confidence bar is labelled *uncertain* (an amber, dashed-outline treatment in the interface) — the same principle as the navigation gate, applied to memory |
| 8 | **Privacy controls** | One-tap pause (with a countdown in the header), automatic deletion after a set retention period, and a local-first switch that keeps media and processing on the owner's hardware |

### Get the app

One Tauri 2 codebase in [`lifelog/app/`](lifelog/app/). The front end is complete and fully interactive; capture, sync and inference are simulated over the same fictional showcase data until the real pipeline is wired into the shell (§4).

**[⬇ Download Lifelog v0.1.1](https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.1)** · first installer release: [lifelog-v0.1.0](https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.0) (both 2026-11-20). Each release contains seven installer packages across Windows, macOS, Linux and Android; v0.1.1 carries the design polish described above.

| Platform | In the release | Notes |
|---|---|---|
| **Windows** | `.exe` (NSIS) and `.msi` installers | |
| **macOS** | Universal `.dmg` | Intel and Apple Silicon in one build |
| **Linux** | `.AppImage`, `.deb`, `.rpm` | |
| **Android** | `.apk` | Unsigned — sign it yourself before installing |
| **iOS** | — | No installable package yet: an `.ipa` requires an Apple Developer signing certificate and provisioning profile; CI currently runs an unsigned compile check |

### Privacy defaults

The default configuration is the most private one (full statement in [`lifelog/README.md`](lifelog/README.md)):

- **Local-first is on** — no cloud model calls, no cloud backup.
- **Audio is off** until the owner acknowledges a consent notice; **location is off**.
- **Face blur is on** — faces are detected only so they can be blurred; there is no face recognition.
- **Raw audio is deleted** after a successful transcription.
- **Retention defaults to 14 days**; backup is off until the owner turns it on.

### Contracts and the fence

Lifelog's interfaces are frozen as published contracts — prepared contract-first and merged ahead of the implementations (PR #18) — so the website, app and server can be built and tested independently. Owner media stays in the owner's own data directory and never enters this repository.

- [Architecture](lifelog/docs/ARCHITECTURE.md) · [Frozen contracts](lifelog/docs/CONTRACTS.md) · [Lifelog data boundaries](lifelog/docs/LIFELOG_DATA_BOUNDARIES.md)
- Machine-readable: [OpenAPI](lifelog/contracts/openapi.yaml) · [SQLite schema](lifelog/contracts/schema.sql) · [Design tokens](lifelog/contracts/design-tokens.json) · [Sample-day manifest example](lifelog/contracts/sample_day.manifest.example.json)

---

## 8. Repository map

| Area | Start here |
|---|---|
| **Project scope** | [Overview](docs/PROJECT_OVERVIEW.md) · [Roadmap](docs/ROADMAP.md) · [Timeline](docs/TIMELINE.md) · [Changelog](CHANGELOG.md) |
| **Navigation software** | [Architecture](docs/ARCHITECTURE.md) · [Demo guide](docs/DEMO.md) · [Tactile math plate tags](docs/TACTILE_MATH_ATLAS.md) · [Perception eval](docs/EVAL.md) · [Recorded-video eval](docs/RECORDED_EVAL.md) · [Device gateway](docs/HARDWARE_GATEWAY.md) · [Data boundaries](docs/DATA_BOUNDARIES.md) |
| **Enclosure design** | [v0.4 model and downloads](design/v0.4/README.md) · [Geometry provenance](design/v0.4/PROVENANCE.md) · [Release notes](docs/RELEASE_v0.4.md) |
| **Images** | [Render gallery](docs/GALLERY.md) · [Editable presentation scenes](design/v0.4/presentation/README.md) · [Render pipeline and checks](design/print-renders/README.md) · [Social preview](docs/SOCIAL_PREVIEW.md) |
| **Build kit** | [Bilingual BOM](docs/BOM_BILINGUAL.md) · [Electronics](docs/ELECTRONICS.md) · [Assembly card](docs/ASSEMBLY_CARD.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Replication protocol](docs/REPLICATION.md) · [v0.5-tof sensor housing](design/v0.5-tof/README.md) |
| **Evaluation and safety** | [Camera evaluation](docs/EVALUATION.md) · [Recorded run](docs/RECORDED_RUN_2026-11-05.md) · [Battery test protocol](docs/BATTERY_TEST.md) · [Safety note](docs/SAFETY_NOTE.md) · [v2 priorities](docs/V2_PRIORITIES.md) |
| **Community and cost** | [Reach, instruction and hardware costs](docs/COMMUNITY_AND_COST.md) · [Priced BOM](docs/BOM_PRICING.md) |
| **Participant feedback** | [Results, method and limitations](docs/FEEDBACK.md) · [Raw responses and analysis](data/feedback/) · [Outcome cases](docs/OUTCOME_CASES.md) |
| **Lifelog companion** | [Overview](lifelog/README.md) · [Demo site](https://dresdengman.github.io/QuietFrame/) · [App and downloads](lifelog/app/README.md) · [Architecture](lifelog/docs/ARCHITECTURE.md) · [Contracts](lifelog/docs/CONTRACTS.md) · [Data boundaries](lifelog/docs/LIFELOG_DATA_BOUNDARIES.md) |
| **Build guide elsewhere** | [OER Commons](https://oercommons.org/courses/low-cost-ai-navigation-glasses-bilingual-build-guide-for-assistive-makers) · [MERLOT](https://www.merlot.org/merlot/viewMaterial.htm?id=824240304) · [Instructables](https://www.instructables.com/Low-Cost-AI-Navigation-Glasses-Build-an-Open-Sourc/) · [Thingiverse model](https://www.thingiverse.com/thing:7414404) |
| **One-pagers** | [Users & community](docs/one-pagers/users.md) · [Admissions](docs/one-pagers/admissions.md) · [Partners](docs/one-pagers/partners.md) |
| **Chinese** | [One-page Chinese guide](docs/README.zh-CN.md) — the only non-English document in the repository |

<details>
<summary><b>🖼 Share cards</b> — the current preview, the Lifelog card and the earlier card</summary>

**Share cards** — the current repository preview, the Lifelog card, and the earlier light-design card kept for the record:

<table>
<tr>
<td width="33%"><img src="assets/social-preview.png" alt="Current QuietFrame social share card" width="100%" /></td>
<td width="33%"><img src="assets/social-preview-lifelog.png" alt="Lifelog social share card" width="100%" /></td>
<td width="33%"><img src="assets/social-preview-legacy.png" alt="The project's earlier light-design social share card, kept for the record" width="100%" /></td>
</tr>
<tr><td align="center"><sub>Current share image</sub></td><td align="center"><sub>Lifelog card</sub></td><td align="center"><sub>Earlier card (for the record)</sub></td></tr>
</table>

</details>

**Cite this project:** the archived release is on Zenodo — concept DOI [10.5281/zenodo.23977544](https://doi.org/10.5281/zenodo.23977544) (all versions); citation metadata is in [CITATION.cff](CITATION.cff).

<details>
<summary><b>🏷 Version labels</b> — package, design, Python, app and project releases in one place</summary>

**Version labels — easy to mix up, so here they are in one place.** They are not one product release, and none of them is a certified assistive device.

| Label | Meaning |
|---|---|
| **Package 0.1.0** | `quietframe` in [`pyproject.toml`](pyproject.toml), also shown in the API metadata — the runnable guidance demo |
| **Design v0.4** | The Continuous Facets enclosure study ([`design/LATEST.json`](design/LATEST.json) records `0.4.0` for the geometry and its renders, not for the Python package) |
| **Python 3.10+** | `requires-python` in `pyproject.toml`; CI tests 3.10, 3.11, 3.12 and 3.13 |
| **Lifelog app 0.1.1** | The companion app in [`lifelog/app/`](lifelog/app/), versioned independently; installers published as [lifelog-v0.1.0](https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.0) and [lifelog-v0.1.1](https://github.com/DresdenGman/QuietFrame/releases/tag/lifelog-v0.1.1) |
| **Project release v1.9.1** | Project-level releases of the whole repository: v1.8 (November 2026) first bundled the software demo, laptop camera path, v0.4 design, build kit and feedback report; v1.9 added the first measured camera evaluation, the priced reference build, and replication and battery-test protocols; v1.9.1 added the recorded demo and Zenodo archiving. [v1.9.1 notes](docs/RELEASE_v1.9.1.md) · [v1.9 notes](docs/RELEASE_v1.9.md) · [v1.8 notes](docs/RELEASE_v1.8.md) |

</details>

## 9. Contributing, license, responsible use

**Contributing.** Issues and pull requests are welcome — start with the [contributor guide](docs/CONTRIBUTING.md) and the [issue tracker](https://github.com/DresdenGman/QuietFrame/issues). The most useful contributions follow the survey's own priorities: prompt accuracy, battery life, and audio clarity.

**License and attribution.** Apache License 2.0 — see [LICENSE](LICENSE) and [NOTICE](NOTICE) (releases before 2026-12-11 were MIT and remain available under those terms). The QuietFrame name and logo are not covered by the code license — see [TRADEMARK.md](TRADEMARK.md). Third-party code and notices are recorded in [NOTICE](NOTICE), including the [AI-FanGe / OpenAIglasses_for_Navigation](https://github.com/AI-FanGe/OpenAIglasses_for_Navigation) project (MIT). Existing license notices are retained.

**Responsible use.** This is an assistive-technology **research prototype** and not a medical device, and it is not clinically validated. The current release makes no measured mobility-performance or field-safety claim. It must not replace a white cane, a guide dog, professional mobility support, personal judgment or traffic rules. Outreach figures describe community engagement. Lifelog's demo content is fictional showcase data, and its real capture pipeline is not yet wired in — do not rely on it to record anything.

**Acknowledgements.** Thank you to the residents and organisers of the participating communities, to the 85 survey respondents — including everyone who reported problems plainly — and to the builders who followed the guide and sent back what they learned. The making instruction model is deliberate: knowledge that stays in the community matters alongside the device itself.

**Sponsors.** QuietFrame is fiscally sponsored by [HCB](https://hcb.hackclub.com/ai-glasses-for-navigation) (Hack Club). [PCBWay](https://www.pcbway.com) is sponsoring PCB fabrication and 3D printing for the next hardware revision, starting with the v0.5 ToF sensor housing and the custom carrier board.
