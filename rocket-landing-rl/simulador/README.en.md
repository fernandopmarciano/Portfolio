# Rocket Landing: open simulator

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

Fly a rocket and land it on the barge, alone or against the AI of the [Rocket Landing RL](../README.en.md) project. Open source, MIT license. The game's screens are in Portuguese.

![Choosing a challenge and a duel: the rocket marked P1 is the player's, and the transparent one, marked IA, is the network's](../assets/simulador.gif)

> A Failing-engine duel at real speed. In this video, a test autopilot presses P1's keys. I chose a duel it wins.

## How to play

**[▶ Play in the browser](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)**, nothing to install. On a phone, hold it sideways. The game's text is in Portuguese.

To play the Python version on your computer:

You need Python 3.10 or newer.

```bash
git clone https://github.com/fernandopmarciano/Portfolio.git
cd Portfolio/rocket-landing-rl/simulador
pip install -r requirements.txt
python jogar.py
```

The menu has three options:

- **Solo Play:** practice flying and landing, with no opponent and no time limit.
- **Vs I.A.:** you and the AI in the same flight, with the same start, wind and failures, but with a stronger engine and a more tolerant landing for you. The AI is the slightly transparent rocket. **P1** is you and **IA** is the AI.
- **Exit:** leaves the simulator.

Both modes let you pick the difficulty and the challenge. The view stays still and shows the whole map. If a rocket leaves the frame, an arrow at the edge tells how far away it is.

| Key | What it does |
|---|---|
| **W** or ↑ | Hold to accelerate, at 3 times the rocket's weight. Let go and the engine cuts and gravity takes over |
| **A / D** or ← / → | Tilts the rocket. Let go and it keeps the tilt it has |
| **T** | Turns auto-leveling on or off, a help for beginners |
| **V** | Changes the game speed: 1x, 1.5x or 2x |
| **R** | Repeats the same flight |
| **N** or **ENTER** | New flight, after the end |
| **ESC** | Goes back one screen |

**Who wins the duel:** whoever completes the challenge. If both do, whoever arrives first; under 0.1 s apart is a tie.

**The duel helps you in two ways.** On landing, the AI follows the original project's stricter limits: 5 m/s vertically, 8 m/s in total, 10° and 15°/s. And the engine: yours is stronger than the AI's. On a full tank, the AI's pushes 1.5 times the weight, and yours, 3 times. The AI was trained with the original engine and flies with it. For a person, that engine took too long to get out of a fall: 6.7 s to stop a full rocket falling at 35 m/s, against 1.8 s now. These are computed from the game's physics, with no random draw, so they have no error margin.

**How to brake:** there is no brake. Point the rocket against its motion and accelerate.

**How to land:** touch the barge with the legs at less than 12 m/s vertically and 15 m/s in total, with less than 15° of tilt and 30°/s of rotation, at least 5 m from the edge. The guide in the corner turns green for what is already within the limit. Game speed only changes the pace on screen: the physics, the AI and the clock's seconds stay the same.

## The challenges

| Difficulty | Challenge | What happens | AI success [95% CI] | AI mean time [95% CI] |
|---|---|---|---|---|
| Easy | Classic landing | Fall from the sky and land upright on the barge. | 100.00% [99.81, 100.00] | 13.17 s [13.10, 13.23] |
| Easy | Target hunt | Hit the target and land on the barge. | 100.00% [99.81, 100.00] | 21.61 s [21.47, 21.76] |
| Easy | Fast approach | Come from afar, brake and land. | 100.00% [99.81, 100.00] | 13.52 s [13.46, 13.58] |
| Medium | Low and far | Low and far: stay off the water. | 99.30% [98.83, 99.58] | 10.52 s [10.40, 10.64] |
| Medium | Drifting barge | The barge moves: land on it. | 100.00% [99.81, 100.00] | 13.53 s [13.47, 13.59] |
| Medium | Storm | Land in strong wind and gusts. | 100.00% [99.81, 100.00] | 13.61 s [13.55, 13.67] |
| Hard | Upside down | Flip the rocket before the sea. | 98.75% [98.16, 99.15] | 17.55 s [17.46, 17.65] |
| Hard | Almost out of fuel | Too light to hover: brake in pulses. | 96.50% [95.60, 97.22] | 9.89 s [9.85, 9.93] |
| Extreme | 5 targets + landing | Take off, hit 5 targets in a storm and land. | 99.95% [99.72, 99.99] | 53.81 s [53.48, 54.14] |
| Extreme | Rough sea | The deck rises and falls: time the touch. | 99.60% [99.21, 99.80] | 22.85 s [22.63, 23.08] |
| Extreme | Moving target | It flies in circles: hit it, then land. | 88.55% [87.08, 89.87] | 40.94 s [40.22, 41.65] |
| Extreme | Failing engine | The engine cuts out for a moment, unannounced. | 80.00% [78.19, 81.69] | 16.74 s [16.62, 16.86] |

**The start changes on every flight.** In the air, the rocket appears at a random place on the map. When you take off from the barge, it is the barge that changes place, staying away from the corners. In the duel, you and the AI leave together from the same point.

Each row comes from 2,000 AI flights in this simulator, with these starts, and the time is the mean of the completed flights. Both have 95% confidence intervals, on the game's screen too. The networks were not retrained. In the original project the rocket starts within narrower ranges, and the target challenges end at the target, with no landing, so the numbers in the [paper](../artigo/README.en.md) are different. The difficulty levels were set by hand with a player in mind. They were not measured with players.

## The AI

These are the project's two networks, with no new training. Each has 20,490 parameters and runs on NumPy alone, 10 decisions per second. The game uses [ia_dificeis.json](foguete/ia_dificeis.json) on Rough sea, Moving target and Failing engine, and [ia.json](foguete/ia.json) on the others. On Moving target the two take turns: the first chases the target and, after the hit, the other lands. The [paper](../artigo/README.en.md) tells how they were trained and measured.

## The code

| File | What it holds |
|---|---|
| [fisica.py](foguete/fisica.py) | Rocket and wind |
| [desafios.py](foguete/desafios.py) | The starts and the difficulty levels |
| [voo.py](foguete/voo.py) | The rules: landing, target, mission and crash |
| [pilotos.py](foguete/pilotos.py) | The AI and the player |
| [visual.py](foguete/visual.py) | Colors, lettering, boxes and each difficulty's scenery |
| [desenho.py](foguete/desenho.py) | The flight on screen: rockets, barge, wind and panel. All drawn by code |
| [jogo.py](foguete/jogo.py) | Menu, selection and match |

The physics is the original project's, rewritten for the screen plane only. The tests repeat 258 of its flights, with its own starts, and each ends the same way and at the same step:

```bash
pip install pytest
python -m pytest testes
```

To measure the AI yourself, `python testes/medir_ia.py motor 1000` flies a thousand times and shows the result with its error estimate. The first name is the challenge's in `desafios.py`. With `--original`, the starts and the end of the flight are the original project's, as in the article.

## In the browser

The [web](web/) folder has the same game, [live here](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/), in JavaScript, with no libraries. It works on a computer and on a phone held sideways, with touch buttons. The game's text is in Portuguese. To open it on your computer:

```bash
python -m http.server 8000 --directory web
```

Then go to `http://localhost:8000`. The AI runs inside the page, which stores no data, uses no cookies and talks to no other site.

The challenges, the numbers on screen and the networks come from the Python game: if you change one of them, run `python testes/exportar_web.py`. With [Node.js](https://nodejs.org) installed, the tests repeat 138 Python flights in JavaScript, by the AI and by a test player. Each one ends the same way, at the same step.

## License

[MIT](LICENSE), for this folder only. The rest of the portfolio has [its own license](../../LICENSE).
