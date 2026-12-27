# Rocket Landing RL

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

> A 20-thousand-parameter neural network learned from scratch, in under an hour on an ordinary PC with no GPU, to land a rocket on a barge, hunt targets in mid-air and complete whole missions.

**[▶ Play against the AI in the browser](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)**

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![Algorithm](https://img.shields.io/badge/PPO-multitask-ee4c2c)](#technical-sheet)
[![Statistics](https://img.shields.io/badge/95%25%20CI-on%20every%20measurement-brightgreen)](#results)
[![Tests](https://img.shields.io/badge/tests-739-brightgreen)](#how-i-back-the-numbers)
[![Version](https://img.shields.io/badge/version-0.18.0-informational)](#)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#license)

| 99.72% [99.69, 99.75] | 99.49% ± 0.27 [98.82, 100.00] | 51.6 ± 3.4 minutes [43.1, 60.1] | 1.31 ± 0.10 thousand [1.24, 1.38] times |
|:---:|:---:|:---:|:---:|
| of flights completed, averaged over 12 challenges (95% CI) | averaged over 3 trainings from scratch: the result is repeatable (± SD, 95% CI) | of training, no GPU (3 trainings, mean ± SD, 95% CI) | faster than the original simulator, core for core (10 repetitions) |

A classical controller, hand-made for these challenges, reaches 99.93% [99.92, 99.95]: [what the AI does better, and what it does not](#wouldnt-a-classical-controller-do-the-same).

Beyond those 12 there are three challenges built for the AI to lose: rough sea, moving target and failing engine. The first network completed 34.55% [34.01, 35.09] of those flights. Now [a second network flies only these three](#why-two-networks) and completes 91.42% [91.09, 91.73]. A controller tuned for them still does better: 98.19% [98.03, 98.33].

**Error and source:** every measurement on this page carries its error. The bracketed codes lead to the paper's [references](artigo/README.en.md#references) and [data](artigo/README.en.md#dados).

**Play it and check it:** the [open simulator](simulador/README.en.md) has Solo Play and Vs I.A. on 12 challenges, and the [paper](artigo/README.en.md) has the method, results, limitations, references and data.

---

## Technical sheet

The settings are explained in the [paper's method](artigo/README.en.md#3-method).

| Item | What I used |
|---|---|
| **Problem** | Control a rocket in the screen plane: land, hunt targets and complete missions |
| **Physics** | Inspired by Falcon 9 [[31]](artigo/README.en.md#ref-31). Rigid body with drag, wind and gusts, an engine that only throttles between 0.4 and 1.0 of its thrust, and mass that drops as fuel burns. The equations have 6 degrees of freedom; the flight uses 3, two of position and one of rotation |
| **Type of training** | Deep reinforcement learning, model-free, on-policy and multitask: 23 scenarios at once (26 for the second network) |
| **Algorithm** | PPO (Proximal Policy Optimization) [[17]](artigo/README.en.md#ref-17) with GAE [[18]](artigo/README.en.md#ref-18), in PyTorch [[21]](artigo/README.en.md#ref-21) and Stable-Baselines3 [[20]](artigo/README.en.md#ref-20) |
| **Network** | Actor-critic, two MLPs with tanh activation. Actor 20 → 128 → 128 → 10, with 20,490 parameters. Critic 20 → 128 → 128 → 1, with 19,329, used only in training. The game has two networks of this shape: one flies the 12 challenges, the other [only the three hard ones](#why-two-networks) |
| **Input** | 20 variables: distance and velocity to the goal, attitude, rotation, thrust-to-weight ratio, current goal and the next one. One of them is a clock that only runs early in training: in the game, 19 carry information |
| **Output** | 5 throttle levels × 5 tilt levels, 10 decisions per second |
| **Optimization** | Adam [[19]](artigo/README.en.md#ref-19), learning rate 5·10⁻⁴ with linear decay, minibatches of 4,096, 4 epochs per rollout, gradient norm clipped at 0.5 |
| **Hyperparameters** | clip 0.2 · λ 0.95 · γ 0.998 (0.9995 for the second network) · target KL 0.03 · entropy from 0.01 to 0.0005 |
| **Reward** | Potential-based shaping [[16]](artigo/README.en.md#ref-16), a bonus per completed goal and a penalty proportional to how hard the crash is |
| **Generalization** | Automatic curriculum [[8]](artigo/README.en.md#ref-8), with more flights on what the AI is currently learning, plus domain randomization [[6]](artigo/README.en.md#ref-6) of wind, fuel, barge and starting state |
| **Simulator** | Built in-house, RK4 integrator [[32]](artigo/README.en.md#ref-32) at 50 Hz, compiled with Numba [[14]](artigo/README.en.md#ref-14): 1,024 rockets in parallel, 5.49 ± 1.54 million [4.39, 6.59] steps per second on 6 threads [[D23]](artigo/README.en.md#dados) |
| **Scale** | 40 million decisions per training, or 46 days of simulated flight in 51.6 ± 3.4 minutes [43.1, 60.1] [[D4]](artigo/README.en.md#dados) |
| **Hardware** | One Ryzen 5 5600G, no GPU |
| **Evaluation** | 3 independent trainings, 10,000 flights per challenge, separate seeds for training, selection and testing. Opponent: a classical controller with gains tuned by CMA-ES [[23]](artigo/README.en.md#ref-23) |

---

## Results

![Flights completed on each of the 12 challenges: best July model vs. the current AI, with 95% CI](assets/resultados_en.png)

**What counts as a completed flight.** Landing: the legs or the engine touch the barge at less than 5 m/s vertically and 8 m/s in total, tilted less than 10° and rotating slower than 15°/s, at least 5 m from the edge. Target: some part of the rocket comes within 8 m of its center. Mission: every target, in order, plus the landing. Any other ending is a failure, including running out of time.

July is the previous version: six models, one for each flying style. On these 12 challenges, the current AI is **a single network**.

| Comparison, in completed flights | July | Current AI |
|---|---|---|
| All 12 challenges, with July's best model on each one | 36.42% [35.82, 37.04] | **99.72% [99.69, 99.75]** |
| Only the 5 challenges July trained for, with July's best model on each one | 61.27% [60.31, 62.22] | **99.88% [99.85, 99.91]** |
| The same 5, under July's training conditions: frozen fuel in 4 of them | 66.18% [64.86, 67.48] | **99.98% [99.97, 99.99]** |
| All 12 challenges, with one model for everything | 28.35% [27.79, 28.93] | **99.72% [99.69, 99.75]** |

July's best model is picked on the test itself, which favors July. On the other hand, seven of the 12 challenges did not exist in its training, and on most of the others it trained without burning fuel: the third row is the fairest comparison. Data: [[D1]](artigo/README.en.md#dados), [[D7]](artigo/README.en.md#dados), [[D8]](artigo/README.en.md#dados).

**It works on what it never trained for.** Three challenges have combinations that do not exist in the current AI's training:

| Challenge outside training | Game AI [95% CI] | Three trainings: mean ± SD [95% CI] |
|---|---|---|
| Storm: arriving from afar in strong wind and gusts (in training, strong wind only on descents) | 100.00% [99.96, 100.00] | 100.00% ± 0.00 [99.99, 100.00] |
| Marathon: 10 targets and the landing on a single tank (at most 3 targets in training) | 99.96% [99.90, 99.98] | 98.67% ± 1.86 [94.05, 100.00] |
| Mission impossible: 5 targets with a storm and a drifting barge (in training, missions have no wind) | 99.81% [99.70, 99.88] | 99.25% ± 0.68 [97.57, 100.00] |

**The method is repeatable.** Three trainings from scratch, with different seeds, reach 99.49% ± 0.27 [98.82, 100.00] averaged over the 12 challenges (mean ± standard deviation [95% CI]). The game AI is the best of them on a selection exam kept apart from the test. Data: [[D2]](artigo/README.en.md#dados), [[D3]](artigo/README.en.md#dados).

![Learning curve of three independent trainings](assets/treino_en.png)

### Wouldn't a classical controller do the same?

**It would, and the game's controller does slightly better.** That is the first question an examiner would ask. To answer it, I wrote an opponent with no network and no learning. It works out how fast it can go and still stop, turns the velocity error into engine thrust and rotates the rocket with a PD controller. Like the AI, it reads the same 20 variables, picks from the same 25 actions and decides 10 times per second. There are three versions of the same law, each with its own 38 gains. Average of the 12 challenges:

| Pilot | Completed flights | Flight time | Duels the AI wins |
|---|---|---|---|
| **Current AI** | **99.72%<br>[99.69, 99.75]** | 24.41 s<br>[24.38, 24.43] | – |
| Precise controller | 99.93%<br>[99.92, 99.95] | 27.35 s<br>[27.32, 27.38] | 81.98%<br>[81.76, 82.19] |
| Fast controller | 99.78%<br>[99.75, 99.80] | 23.56 s<br>[23.54, 23.58] | 27.65%<br>[27.40, 27.91] |
| Calm controller | 99.79%<br>[99.76, 99.82] | 30.56 s<br>[30.54, 30.59] | 95.51%<br>[95.39, 95.63] |

Duel: the same starts; whoever completes the flight wins and, if both do, whoever finishes first. The AI in this table is the one in the game. Duration is the mean of completed flights. In brackets, the 95% CI. Data: [[D1]](artigo/README.en.md#dados), [[D5]](artigo/README.en.md#dados), [[D6]](artigo/README.en.md#dados).

- **What the AI does not do better.** It does not complete more flights: it trails all three versions. It trails the precise one by 0.21 points [0.18, 0.25]: a tie on 7 challenges, where the difference is smaller than the error, and a loss on 5 (Low and far, Upside down, Almost out of fuel, Mission impossible and Chaos). Against the fast one, it also loses 68.71% [68.44, 68.97] of the duels.
- **What it does better.** It arrives earlier than the precise and calm versions, 24.41 s [24.38, 24.43] per flight against 27.35 s [27.32, 27.38] and 30.56 s [30.54, 30.59], and beats both in most duels.
- **How it got there.** Nobody wrote down how to fly. The controller needed a law hand-made for this rocket and another one for hunting targets, both corrected by watching flights. The AI started from scratch, with a reward and 23 scenarios.

**What if it is trained again?** I repeated each method three times from scratch. The network completes 99.49% ± 0.27 [98.82, 100.00] of the flights, and the precise controller, 99.89% ± 0.04 [99.79, 100.00]. The difference is −0.40 [−1.09, +0.28] points and includes zero: with three models of each, there is no telling which method completes more. The variation from model to model is in section 4.6 of the [paper](artigo/README.en.md). Data: [[D2]](artigo/README.en.md#dados), [[D20]](artigo/README.en.md#dados).

<details>
<summary><b>The 12 challenges, one by one</b></summary>

| Challenge | Best of July | Classical control | Current AI | AI minus control, in points |
| --- | --- | --- | --- | --- |
| Classic landing | 59.8% [57.6, 61.9] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| Fast approach | 76.5% [74.6, 78.3] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| Low and far | 83.0% [81.2, 84.5] | 100.00% [99.96, 100.00] | 99.40% [99.23, 99.53] | -0.60 [-0.77, -0.46] |
| Storm \* † | 76.0% [74.1, 77.9] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| Upside down † | 13.3% [11.9, 14.9] | 99.67% [99.54, 99.76] | 99.20% [99.01, 99.36] | -0.47 [-0.68, -0.26] |
| Drifting barge † | 20.1% [18.4, 22.0] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| Almost out of fuel † | 0.0% [0.0, 0.2] | 99.98% [99.93, 99.99] | 99.84% [99.74, 99.90] | -0.14 [-0.24, -0.06] |
| Target hunt | 86.5% [85.0, 88.0] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| 3-target mission | 0.6% [0.3, 1.0] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| 10-target marathon \* † | 0.0% [0.0, 0.2] | 100.00% [99.96, 100.00] | 99.96% [99.90, 99.98] | -0.04 [-0.10, 0.00] |
| Mission impossible \* † | 0.0% [0.0, 0.2] | 100.00% [99.96, 100.00] | 99.81% [99.70, 99.88] | -0.19 [-0.30, -0.11] |
| Chaos † | 21.2% [19.5, 23.1] | 99.55% [99.40, 99.66] | 98.45% [98.19, 98.67] | -1.10 [-1.38, -0.83] |
| **Average of the 12** | 36.42% [35.82, 37.04] | 99.93% [99.92, 99.95] | 99.72% [99.69, 99.75] | -0.21 [-0.25, -0.18] |
| **Average of the 5 July trained for** | 61.27% [60.31, 62.22] | 100.00% [99.99, 100.00] | 99.88% [99.85, 99.91] | -0.12 [-0.15, -0.09] |

\* A combination that does not exist in the current AI's training. † A challenge that did not exist in July's training. Classical controller: the precise version. Where the last column is negative, it beats the AI.

</details>

### Three challenges built for the AI to lose

The 12 challenges became easy. I created three more, with the same starts as Fast approach, Target hunt and Classic landing, and one twist in each:

- **Rough sea.** The deck rises and falls by up to 4 m each way, in waves of 4 to 5 s.
- **Moving target.** It flies in circles of 60 to 80 m in radius, at 27 to 50 m/s.
- **Failing engine.** Every 3 to 5 s the engine cuts out for 0.3 to 0.5 s, without warning.

![The three hard challenges: on the left, the controller tuned for them; on the right, the game AI](assets/novos.gif)

> The first test flight of each challenge, at 2x, no cherry-picking. On the left, the controller tuned for them; on the right, the AI. In all three, both complete the flight and the AI finishes first.

Over 10,000 flights per challenge, the tuned controller completes the most. Data: [[D10]](artigo/README.en.md#dados), [[D11]](artigo/README.en.md#dados), [[D13]](artigo/README.en.md#dados).

| Pilot | Rough sea | Moving target | Failing engine |
| --- | --- | --- | --- |
| **AI of the game here: the second network** | 99.39% [99.22, 99.52] | 90.80% [90.22, 91.35] | 84.06% [83.33, 84.76] |
| The network of the 12 challenges | 49.67% [48.69, 50.65] | 43.05% [42.08, 44.02] | 10.93% [10.33, 11.56] |
| **Controller tuned for these challenges** | 100.00% [99.96, 100.00] | 95.18% [94.74, 95.58] | 99.38% [99.21, 99.52] |
| Calm controller | 94.95% [94.50, 95.36] | 49.09% [48.11, 50.07] | 90.19% [89.59, 90.76] |
| Precise controller | 86.09% [85.40, 86.75] | 90.41% [89.82, 90.97] | 5.55% [5.12, 6.02] |
| Fast controller | 17.58% [16.85, 18.34] | 90.41% [89.82, 90.97] | 2.25% [1.98, 2.56] |
| Starts nobody completed | 0.00% [0.00, 0.04] | 0.00% [0.00, 0.04] | 0.42% [0.31, 0.57] |

- **All three can be won.** The tuned controller is the same law, with its gains redone for these challenges, and it reads the same 20 variables as the AI.
- **In duels, the AI wins more often.** Against the tuned controller, it wins 72.11% [71.60, 72.61] of the duels over the three challenges: with the rough sea and the failing engine, it finishes first.
- **These challenges stay out of the average of the 12.** I chose their difficulty on training flights, on purpose, to tell the pilots apart.

### Why two networks

I tried three times to have a single network for everything, and none passed the rules I wrote before each test. A network that learns caution on the hard challenges is cautious everywhere, and on the 12 challenges that only costs time. The network does not know which challenge it is in, but the game does. So each network flies only where it is good.

The second network is the best of 138 saved along six trainings, chosen on flights kept apart from the test. The number belongs to this network, not to the method: with the best of each training, the mean of three trainings is 90.21% ± 0.52 [88.93, 91.50], against 97.93% ± 0.18 [97.48, 98.39] for three tunings of the controller [[D22]](artigo/README.en.md#dados). And it is not good at everything: on the 12 challenges it would complete 93.82% [93.68, 93.96] of the flights, against 99.72% [99.69, 99.75] for the first one.

---

## How I got here

The first version used a genetic algorithm and got stuck: on the simplest mission, with a single target, it completed 26.5% [23.9, 29.3] of the flights, and more training did not help. Instead of pushing on, I measured why it failed.

| What the measurements showed | What I changed |
|---|---|
| Far from the target, the network always received the same numbers | New observation with 20 variables and no ceiling |
| The AI decided 50 times per second but could only "see" 4 s ahead | 10 decisions per second and a horizon of about 50 s |
| In the highest phases, the wind pushed along an axis the AI could neither see nor control | Flight in the screen plane, and a search that measures how many starts have a solution |
| The original simulator was too slow to experiment with | The same game compiled and batched, 1.31 ± 0.10 thousand [1.24, 1.38] times faster [[D23]](artigo/README.en.md#dados) |
| With a longer horizon, the AI started to hover next to the target until time ran out | Stronger incentive over the last few meters |
| Each task had its own model | One network for the 12 challenges |

### How I back the numbers

- **Separate seeds** for training, for choosing the model and for testing. The test chooses no network. But it did judge, by rules written beforehand, whether each new method entered the game, so it was consulted more than once.
- **10,000 flights per challenge**, with Wilson intervals [[24]](artigo/README.en.md#ref-24). Across trainings and across controller tunings, mean, standard deviation and Student's t interval [[27]](artigo/README.en.md#ref-27).
- **The fast simulator is identical to the game**, step by step, and an automated test rejects any difference.
- **739 automated tests**, including one that rejects any published percentage without an error or without source data. To check this page, run `python artigo/conferir.py`.

---

## The game

### Play against the AI

**[▶ Play now in the browser](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)**, nothing to install, on a computer or a phone. The game's text is in Portuguese.

![Choosing a challenge and a duel in the open simulator](assets/simulador.gif)

> The [open simulator](simulador/README.en.md) has three options: Solo Play, Vs I.A. and Exit. You pick the difficulty and the challenge, and the AI flies beside you, slightly transparent. In this video, at real speed, a test autopilot presses P1's keys. I chose a duel it wins.

### The full game

You can play 15 challenges, the 12 plus the three hard ones, watch the AI or duel against it in split screen. The videos run at 2x and show the first test flights of each challenge, no cherry-picking. The engine burns fuel in every challenge. On-screen text is in Portuguese.

![The same start with the best July model and with the current AI](assets/julho_x_agora.gif)

> **Before and after:** the first three test flights of the classic landing. Same start and same wind; on the left, July's best model on this challenge; on the right, the current AI. July lands one, in 37.1 s, and loses two. The current AI lands all three, in 10.5 to 13.9 s. These are example flights, not averages.

![Mission impossible: five targets in the middle of a storm and a landing on a drifting barge](assets/impossivel.gif)

> **Mission impossible:** take off, hit five targets in order in the middle of a storm and land on a drifting barge. The AI never trained on this combination, and it completes 99.81% [99.70, 99.88] of the flights.

![Storm, upside down, low and far, almost out of fuel](assets/desafios.gif)

> **Four challenges:** storm, upside down, low and far, and almost out of fuel. In the last one, the hard part is not the lack of fuel: with a tenth of the tank or less, the rocket is so light that the engine, at its minimum, pushes 3 to 4 times the weight. Hovering is impossible. The AI descends in pulses: it lights the engine 13.0 ± 1.3 times per flight and spends 9.41% ± 1.20 [9.39, 9.43] of what it had.

![The same start with the AI at four moments of training](assets/evolucao.gif)

> **The AI learning:** the same start with the network after 1, 2 and 3 minutes of training and once finished. In this flight, the first three hover until time runs out; the finished one lands in 8.3 s. This is an example flight, not an average.

![The AI's first failure on Chaos](assets/falha.gif)

> **When it fails:** the first failure on Chaos is test flight 16. The rocket starts almost upside down, falling at 42 m/s and moving away from the barge at 29 m/s, and it leaves the flight area before it can turn back.

---

## Limits

- **The flight is in the screen plane.** The equations have 6 degrees of freedom, the game uses 3.
- **The 12 challenges no longer tell the AI apart from a good classical controller.** The three hard ones do, and there the tuned controller still wins. Their difficulty was chosen for the first network to lose.
- **The game AI is two networks, and neither knows which challenge it is in.** The game picks one by the name of the challenge. On a real rocket, someone would have to know in advance that the engine is going to fail.
- **"Never trained" means a new combination of conditions** in the same simulator. It is not different physics.
- **The hardest challenge is Chaos**, at 98.45% [98.19, 98.67]. That is 155 failures in 10,000 flights: 80 in the water, 50 outside the flight area, 13 tilted at touchdown, 6 on the edge of the barge and 6 from hitting too hard. As percentages: 0.80% [0.64, 0.99], 0.50% [0.38, 0.66], 0.13% [0.08, 0.22], 0.06% [0.03, 0.13] and 0.06% [0.03, 0.13] [[D1]](artigo/README.en.md#dados).
- **Not every training turns out the same.** On the marathon, the three seeds range from 96.54% [96.16, 96.88] to 99.96% [99.90, 99.98].

---

## Architecture

```mermaid
flowchart LR
    A["23 or 26 scenarios<br/>automatic curriculum"] --> B["Batched simulator<br/>1,024 rockets"]
    B -- "20 variables" --> C["Network<br/>20-128-128-10"]
    C -- "throttle and tilt<br/>10 times per second" --> B
    B -- "reward" --> D["PPO + Adam"]
    D -- "updates" --> C
    C --> E["Selection<br/>its own seeds"]
    E --> F["Test<br/>10,000 flights per challenge"]
    F --> G["Game<br/>one network for the 12 challenges<br/>another for the three hard ones"]
```

---

## Technologies

Python, PyTorch [[21]](artigo/README.en.md#ref-21), Stable-Baselines3 [[20]](artigo/README.en.md#ref-20), Numba [[14]](artigo/README.en.md#ref-14), NumPy [[22]](artigo/README.en.md#ref-22), Gymnasium [[15]](artigo/README.en.md#ref-15), pygame, Matplotlib, pytest.

---

## Author

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

## License

**All Rights Reserved** — the project's source code is in a private repository. The exception is the [simulador](simulador/) folder, which is open source under the [MIT license](simulador/LICENSE).

> Interested in the code or in a demo? Get in touch via [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
