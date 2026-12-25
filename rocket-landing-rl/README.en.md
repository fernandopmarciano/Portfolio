# Rocket Landing RL

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

> A 20-thousand-parameter neural network learned from scratch, in under an hour on an ordinary PC with no GPU, to land a rocket on a barge, hunt targets in mid-air and complete whole missions.

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![Algorithm](https://img.shields.io/badge/PPO-multitask-ee4c2c)](#technical-sheet)
[![Statistics](https://img.shields.io/badge/95%25%20CI-on%20every%20measurement-brightgreen)](#results)
[![Tests](https://img.shields.io/badge/tests-655-brightgreen)](#how-i-back-the-numbers)
[![Version](https://img.shields.io/badge/version-0.13.0-informational)](#)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#license)

| 99.72% [99.69, 99.75] | 99.49% ± 0.27 [98.82, 100.00] | 50 to 56 minutes | about 1,600 times |
|:---:|:---:|:---:|:---:|
| of flights completed, averaged over 12 challenges (95% CI) | averaged over 3 trainings from scratch: the result is repeatable (± SD, 95% CI) | of training, no GPU | faster than the original simulator, core for core |

A classical controller, hand-made for these challenges, reaches 99.93% [99.92, 99.95]: [what the AI does better, and what it does not](#wouldnt-a-classical-controller-do-the-same).

---

## Technical sheet

| Item | What I used |
|---|---|
| **Problem** | Control a rocket in the screen plane: land, hunt targets and complete missions |
| **Physics** | Rigid body with drag, wind and gusts, an engine that only throttles between 0.4 and 1.0 of its thrust, and mass that drops as fuel burns. The equations have 6 degrees of freedom; the flight uses 3, two of position and one of rotation |
| **Type of training** | Deep reinforcement learning, model-free, on-policy and multitask: 23 scenarios at once |
| **Algorithm** | PPO (Proximal Policy Optimization) with GAE, in PyTorch and Stable-Baselines3 |
| **Network** | Actor-critic, two MLPs with tanh activation. Actor 20 → 128 → 128 → 10, with 20,490 parameters. Critic 20 → 128 → 128 → 1, with 19,329, used only in training |
| **Input** | 20 variables: distance and velocity to the goal, attitude, rotation, thrust-to-weight ratio, current goal and the next one |
| **Output** | 5 throttle levels × 5 tilt levels, 10 decisions per second |
| **Optimization** | Adam, learning rate 5·10⁻⁴ with linear decay, minibatches of 4,096, 4 epochs per rollout, gradient norm clipped at 0.5 |
| **Hyperparameters** | clip 0.2 · λ 0.95 · γ 0.998 · target KL 0.03 · entropy from 0.01 to 0.0005 |
| **Reward** | Potential-based shaping (Ng et al., 1999), a bonus per completed goal and a penalty proportional to how hard the crash is |
| **Generalization** | Automatic curriculum, with more flights on what the AI is currently learning, plus domain randomization of wind, fuel, barge and starting state |
| **Simulator** | Built in-house, RK4 integrator at 50 Hz, compiled with Numba: 1,024 rockets in parallel, about 5 million steps per second |
| **Scale** | 40 million decisions per training, or 46 days of simulated flight in 50 to 56 minutes |
| **Hardware** | One Ryzen 5 5600G, no GPU |
| **Evaluation** | 3 independent trainings, 10,000 flights per challenge, separate seeds for training, selection and testing. Opponent: a classical controller with gains tuned by CMA-ES |

---

## Results

![Flights completed on each of the 12 challenges: best July model vs. the current AI, with 95% CI](assets/resultados_en.png)

**What counts as a completed flight.** Landing: the legs or the engine touch the barge at less than 5 m/s vertically and 8 m/s in total, tilted less than 10° and rotating slower than 15°/s, at least 5 m from the edge. Target: some part of the rocket comes within 8 m of its center. Mission: every target, in order, plus the landing. Any other ending is a failure, including running out of time.

July is the previous version: six models, one for each flying style. The current AI is **a single network** for everything.

| Comparison, in completed flights | July | Current AI |
|---|---|---|
| All 12 challenges, with July's best model on each one | 36.42% [35.82, 37.04] | **99.72% [99.69, 99.75]** |
| Only the 5 challenges July trained for, with July's best model on each one | 61.27% [60.31, 62.22] | **99.88% [99.85, 99.91]** |
| The same 5, under July's training conditions: frozen fuel in 4 of them | 66.18% [64.86, 67.48] | **99.98% [99.97, 99.99]** |
| All 12 challenges, with one model for everything | 28.35% [27.79, 28.93] | **99.72% [99.69, 99.75]** |

July's best model is picked on the test itself, which favors July. On the other hand, seven of the 12 challenges did not exist in its training, and on most of the others it trained without burning fuel: the third row is the fairest comparison.

**It works on what it never trained for.** Three challenges have combinations that do not exist in the current AI's training:

| Challenge outside training | Game AI [95% CI] | Three trainings: mean ± SD [95% CI] |
|---|---|---|
| Storm: arriving from afar in strong wind and gusts (in training, strong wind only on descents) | 100.00% [99.96, 100.00] | 100.00% ± 0.00 [99.99, 100.00] |
| Marathon: 10 targets and the landing on a single tank (at most 3 targets in training) | 99.96% [99.90, 99.98] | 98.67% ± 1.86 [94.05, 100.00] |
| Mission impossible: 5 targets with a storm and a drifting barge (in training, missions have no wind) | 99.81% [99.70, 99.88] | 99.25% ± 0.68 [97.57, 100.00] |

**The method is repeatable.** Three trainings from scratch, with different seeds, reach 99.49% ± 0.27 [98.82, 100.00] averaged over the 12 challenges (mean ± standard deviation [95% CI]). The game AI is the best of them on a selection exam kept apart from the test.

![Learning curve of three independent trainings](assets/treino_en.png)

### Wouldn't a classical controller do the same?

**It would and, with perfect readings, it does slightly better.** That is the first question an examiner would ask. To answer it, I wrote an opponent with no network and no learning. It works out how fast it can go and still stop, turns the velocity error into engine thrust and rotates the rocket with a PD controller. Like the AI, it reads the same 20 variables, picks from the same 25 actions and decides 10 times per second. There are three versions of the same law, each with its own 38 gains. Average of the 12 challenges:

| Pilot | Completed flights | Flight time | Duels the AI wins | With bad sensors | With 200 ms of delay |
|---|---|---|---|---|---|
| **Current AI** | **99.72%<br>[99.69, 99.75]** | 24.4 s | – | 99.17%<br>[98.99, 99.31] | 91.82%<br>[91.31, 92.29] |
| Precise controller | 99.93%<br>[99.92, 99.95] | 27.4 s | 81.98%<br>[81.76, 82.19] | 89.00%<br>[88.43, 89.55] | 53.06%<br>[52.16, 53.95] |
| Fast controller | 99.78%<br>[99.75, 99.80] | 23.6 s | 27.65%<br>[27.40, 27.91] | 50.43%<br>[49.54, 51.33] | 63.20%<br>[62.33, 64.06] |
| Calm controller | 99.79%<br>[99.76, 99.82] | 30.6 s | 95.51%<br>[95.39, 95.63] | 93.03%<br>[92.56, 93.48] | 89.95%<br>[89.40, 90.48] |

Duel: the same starts; whoever completes the flight wins and, if both do, whoever finishes first. Bad sensors: an error of 2 m, 1 m/s, 2° and 2°/s on every reading. The AI in this table is the one in the game, the most tolerant of the three trainings.

- **What the AI does not do better.** It does not complete more flights: it trails all three versions. It trails the precise one by 0.21 points [0.18, 0.25]: a tie on 7 challenges, where the difference is smaller than the error, and a loss on 5 (Low and far, Upside down, Almost out of fuel, Mission impossible and Chaos). Against the fast one, it also loses 68.71% [68.44, 68.97] of the duels.
- **What it does better.** It is fast and tolerant at the same time. The precise and fast versions drop much further than the AI with bad sensors or delay. The calm one holds up, but takes 30.6 s per flight, against 24.4 s for the AI.
- **How it got there.** Nobody wrote down how to fly. The controller needed a law hand-made for this rocket and another one for hunting targets, both corrected by watching flights. The AI started from scratch, with a reward and 23 scenarios.

<details>
<summary><b>The 12 challenges, one by one</b></summary>

| Challenge | Best of July | Classical control | Current AI | AI minus control, in points |
| --- | --- | --- | --- | --- |
| Classic landing | 59.8% [57.6, 61.9] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| Fast approach | 76.5% [74.6, 78.3] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| Low and far | 83.0% [81.2, 84.5] | 100.00% [99.96, 100.00] | 99.40% [99.23, 99.53] | -0.60 [-0.77, -0.46] |
| Storm \* † | 76.0% [74.1, 77.9] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| Upside down † | 13.3% [11.9, 14.9] | 99.67% [99.54, 99.76] | 99.20% [99.01, 99.36] | -0.47 [-0.68, -0.26] |
| Drifting barge † | 20.1% [18.4, 22.0] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| Almost out of fuel † | 0.0% [0.0, 0.2] | 99.98% [99.93, 99.99] | 99.84% [99.74, 99.90] | -0.14 [-0.24, -0.06] |
| Target hunt | 86.5% [85.0, 88.0] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| 3-target mission | 0.6% [0.3, 1.0] | 100.00% [99.96, 100.00] | 100.00% [99.96, 100.00] | 0.00 [-0.04, +0.04] |
| 10-target marathon \* † | 0.0% [0.0, 0.2] | 100.00% [99.96, 100.00] | 99.96% [99.90, 99.98] | -0.04 [-0.10, 0.00] |
| Mission impossible \* † | 0.0% [0.0, 0.2] | 100.00% [99.96, 100.00] | 99.81% [99.70, 99.88] | -0.19 [-0.30, -0.11] |
| Chaos † | 21.2% [19.5, 23.1] | 99.55% [99.40, 99.66] | 98.45% [98.19, 98.67] | -1.10 [-1.38, -0.83] |
| **Average of the 12** | 36.42% [35.82, 37.04] | 99.93% [99.92, 99.95] | 99.72% [99.69, 99.75] | -0.21 [-0.25, -0.18] |
| **Average of the 5 July trained for** | 61.27% [60.31, 62.22] | 100.00% [99.99, 100.00] | 99.88% [99.85, 99.91] | -0.12 [-0.15, -0.09] |

\* A combination that does not exist in the current AI's training. † A challenge that did not exist in July's training. Classical controller: the precise version. Where the last column is negative, it beats the AI.

</details>

### How much the AI can take

![Completed flights with sensor errors and with delayed decisions: the AI and three versions of the classical controller, with 95% CI](assets/limites_en.png)

The same 12 challenges, with an error on every reading or with a delay between reading and acting. Nobody was trained or tuned for this. The AI is the mean of three trainings (mean ± SD [95% CI]):

| | Error on every reading | Delay |
|---|---|---|
| **Barely notices** | 1 m, 0.5 m/s, 1°: 99.64% ± 0.26 [99.00, 100.00] | 100 ms: 99.43% ± 0.38 [98.47, 100.00] |
| **Starts to fail** | 2 m, 1 m/s, 2°: 98.12% ± 1.42 [94.60, 100.00] | 200 ms: 85.41% ± 6.61 [68.99, 100.00] |
| **Fails a lot** | 4 m, 2 m/s, 4°: 68.11% ± 8.38 [47.30, 88.92] | 300 ms: 51.83% ± 9.96 [27.11, 76.56] |

---

## How I got here

The first version used a genetic algorithm and got stuck: on the simplest mission, with a single target, it completed 26.5% [23.9, 29.3] of the flights, and more training did not help. Instead of pushing on, I measured why it failed.

| What the measurements showed | What I changed |
|---|---|
| Far from the target, the network always received the same numbers | New observation with 20 variables and no ceiling |
| The AI decided 50 times per second but could only "see" 4 s ahead | 10 decisions per second and a horizon of about 50 s |
| In the highest phases, the wind pushed along an axis the AI could neither see nor control | Flight in the screen plane, and a search that measures how many starts have a solution |
| The original simulator was too slow to experiment with | The same game compiled and batched, about 1,600 times faster |
| With a longer horizon, the AI started to hover next to the target until time ran out | Stronger incentive over the last few meters |
| Each task had its own model | One network for everything |

### How I back the numbers

- **Separate seeds** for training, for choosing the model and for testing. The test takes no part in any choice.
- **10,000 flights per challenge**, with Wilson intervals. Across trainings, mean, standard deviation and Student's t interval.
- **The fast simulator is identical to the game**, step by step, and an automated test rejects any difference.
- **655 automated tests**, including one that rejects any published percentage without an error or without source data.

---

## The game

You can play the 12 challenges, watch the AI or duel against it in split screen. The videos run at 2x and show the first test flights of each challenge, no cherry-picking. The engine burns fuel in every challenge. On-screen text is in Portuguese.

![The same start with the best July model and with the current AI](assets/julho_x_agora.gif)

> **Before and after:** the first three test flights of the classic landing. Same start and same wind; on the left, July's best model on this challenge; on the right, the current AI. July lands one, in 37.1 s, and loses two. The current AI lands all three, in 10.5 to 13.9 s.

![Mission impossible: five targets in the middle of a storm and a landing on a drifting barge](assets/impossivel.gif)

> **Mission impossible:** take off, hit five targets in order in the middle of a storm and land on a drifting barge. The AI never trained on this combination, and it completes 99.81% [99.70, 99.88] of the flights.

![Storm, upside down, low and far, almost out of fuel](assets/desafios.gif)

> **Four challenges:** storm, upside down, low and far, and almost out of fuel. In the last one, the hard part is not the lack of fuel: with a tenth of the tank or less, the rocket is so light that the engine, at its minimum, pushes 3 to 4 times the weight. Hovering is impossible. The AI descends in pulses: it lights the engine 13.0 ± 1.3 times per flight and spends 9.41% ± 1.20 [9.39, 9.43] of what it had.

![The same start with the AI at four moments of training](assets/evolucao.gif)

> **The AI learning:** the same start with the network after 1, 2 and 3 minutes of training and once finished. In this flight, the first three hover until time runs out; the finished one lands in 8.3 s.

![The AI's first failure on Chaos](assets/falha.gif)

> **When it fails:** the first failure on Chaos is test flight 16. The rocket starts almost upside down, falling at 42 m/s and moving away from the barge at 29 m/s, and it leaves the flight area before it can turn back.

---

## Limits

- **The flight is in the screen plane.** The equations have 6 degrees of freedom, the game uses 3.
- **The 12 challenges no longer tell the AI apart from a good classical controller.** Harder ones are needed.
- **The AI trained with perfect readings**, with no noise and no delay, and the controller was tuned the same way. I measured both outside those conditions, but neither was prepared for them.
- **"Never trained" means a new combination of conditions** in the same simulator. It is not different physics.
- **The hardest challenge is Chaos**, at 98.45% [98.19, 98.67]. That is 155 failures in 10,000 flights: 80 in the water, 50 outside the flight area, 13 tilted at touchdown, 6 on the edge of the barge and 6 from hitting too hard.
- **Not every training turns out the same.** On the marathon, the three seeds range from 96.54% [96.16, 96.88] to 99.96% [99.90, 99.98].

---

## Architecture

```mermaid
flowchart LR
    A["23 scenarios<br/>automatic curriculum"] --> B["Batched simulator<br/>1,024 rockets"]
    B -- "20 variables" --> C["Network<br/>20-128-128-10"]
    C -- "throttle and tilt<br/>10 times per second" --> B
    B -- "reward" --> D["PPO + Adam"]
    D -- "updates" --> C
    C --> E["Selection<br/>its own seeds"]
    E --> F["Test<br/>10,000 flights per challenge"]
    F --> G["Game"]
```

---

## Technologies

Python, PyTorch, Stable-Baselines3, Numba, NumPy, Gymnasium, pygame, Matplotlib, pytest.

---

## Author

**Fernando Marciano** — [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/)

---

## License

**All Rights Reserved** — source code in a private repository.

> Interested in the code or in a demo? Get in touch via [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/).
