# Rocket Landing: open simulator

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

Fly a rocket and land it on the barge, alone or against the AI of the [Rocket Landing RL](../README.en.md) project. Open source, MIT license. The game's screens are in Portuguese.

![Choosing a challenge and a duel: the rocket marked P1 is the player's, and the transparent one, marked IA, is the network's](../assets/simulador.gif)

> A Failing-engine duel at real speed. In this video, a test autopilot presses P1's keys. I chose a duel it wins.

## How to play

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

**The duel helps you in two ways.** On landing, the AI follows the original project's stricter limits: 5 m/s vertically, 8 m/s in total, 10° and 15°/s. And the engine: yours is stronger than the AI's. On a full tank, the AI's pushes 1.5 times the weight, and yours, 3 times. The AI was trained with the original engine and flies with it. For a person, that engine took too long to get out of a fall: 6.7 s to stop a full rocket falling at 35 m/s, against 1.8 s now.

**How to brake:** there is no brake. Point the rocket against its motion and accelerate.

**How to land:** touch the barge with the legs at less than 12 m/s vertically and 15 m/s in total, with less than 15° of tilt and 30°/s of rotation, at least 5 m from the edge. The guide in the corner turns green for what is already within the limit. Game speed only changes the pace on screen: the physics, the AI and the clock's seconds stay the same.

## The challenges

| Difficulty | Challenge | What happens | AI success [95% CI] | AI time |
|---|---|---|---|---|
| Easy | Classic landing | Fall from the sky and land upright on the barge. | 100.00% [99.81, 100.00] | 13.2 s |
| Easy | Target hunt | Touch the target with the rocket. | 100.00% [99.81, 100.00] | 7.9 s |
| Easy | Fast approach | Come from afar, brake and land. | 100.00% [99.81, 100.00] | 13.5 s |
| Medium | Low and far | Low and far: stay off the water. | 99.30% [98.83, 99.58] | 10.5 s |
| Medium | Drifting barge | The barge moves: land on it. | 100.00% [99.81, 100.00] | 13.5 s |
| Medium | Storm | Land in strong wind and gusts. | 100.00% [99.81, 100.00] | 13.6 s |
| Medium | 3-target mission | Take off, hit 3 targets in order and land. | 99.95% [99.72, 99.99] | 38.9 s |
| Hard | Upside down | Flip the rocket before the sea. | 98.75% [98.16, 99.15] | 17.6 s |
| Hard | Almost out of fuel | Too light to hover: brake in pulses. | 96.50% [95.60, 97.22] | 9.9 s |
| Hard | Chaos | Any place, speed, attitude and wind. | 98.10% [97.40, 98.61] | 17.3 s |
| Hard | 10-target marathon | Ten targets and the landing on one tank. | 99.85% [99.56, 99.95] | 92.9 s |
| Extreme | Mission impossible | 5 targets, a storm and a drifting barge. | 99.95% [99.72, 99.99] | 53.8 s |
| Extreme | Rough sea | The deck rises and falls: time the touch. | 99.60% [99.21, 99.80] | 22.9 s |
| Extreme | Moving target | It flies in circles: chase it or wait. | 87.20% [85.66, 88.59] | 26.4 s |
| Extreme | Failing engine | The engine cuts out for a moment, unannounced. | 80.00% [78.19, 81.69] | 16.7 s |

**The start changes on every flight.** In the air, the rocket appears at a random place on the map. In the missions, it is the barge that changes place, staying away from the corners. In the duel, you and the AI leave together from the same point.

Each row comes from 2,000 AI flights in this simulator, with these starts, and the time is the mean of the completed flights. The networks were not retrained. In the original project the rocket starts within narrower ranges, so the numbers in the [paper](../artigo/README.en.md) are different. The difficulty levels were set by hand with a player in mind. They were not measured with players.

## The AI

These are the project's two networks, with no new training. Each has 20,490 parameters and runs on NumPy alone, 10 decisions per second. In each challenge the game uses the one that does better there: [ia.json](foguete/ia.json) on the 12 main challenges and [ia_dificeis.json](foguete/ia_dificeis.json) on Rough sea, Moving target and Failing engine. The [paper](../artigo/README.en.md) tells how they were trained and measured.

## The code

| File | What it holds |
|---|---|
| [fisica.py](foguete/fisica.py) | Rocket and wind |
| [desafios.py](foguete/desafios.py) | The starts and the difficulty levels |
| [voo.py](foguete/voo.py) | The rules: landing, target, mission and crash |
| [pilotos.py](foguete/pilotos.py) | The AI and the player |
| [desenho.py](foguete/desenho.py) | Everything on screen, drawn by code |
| [jogo.py](foguete/jogo.py) | Menu, selection and match |

The physics is the original project's, rewritten for the screen plane only. The tests repeat 258 of its flights, with its own starts, and each ends the same way and at the same step:

```bash
pip install pytest
python -m pytest testes
```

To measure the AI yourself, `python testes/medir_ia.py motor 1000` flies a thousand times and shows the result with its error estimate. The first name is the challenge's in `desafios.py`.

## License

[MIT](LICENSE), for this folder only. The rest of the portfolio has [its own license](../../LICENSE).
