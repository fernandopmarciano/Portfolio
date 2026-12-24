# Rocket Landing RL

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

> A 20-thousand-parameter neural network learned from scratch, in under an hour on an ordinary PC with no GPU, to land a rocket on a barge, hunt targets in mid-air and complete whole missions.

[![Python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org/)
[![Algorithm](https://img.shields.io/badge/PPO-multitask-ee4c2c)](#technical-sheet)
[![Statistics](https://img.shields.io/badge/95%25%20CI-on%20every%20measurement-brightgreen)](#results)
[![Tests](https://img.shields.io/badge/tests-610-brightgreen)](#how-i-back-the-numbers)
[![Version](https://img.shields.io/badge/version-0.12.0-informational)](#)
[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-red)](#license)

| 99.68% [99.65, 99.71] | 99.42% ± 0.29 [98.69, 100.00] | 50 to 56 minutes | about 1,600 times |
|:---:|:---:|:---:|:---:|
| of flights completed, averaged over 12 challenges (95% CI) | averaged over 3 trainings from scratch: the result is repeatable (± SD, 95% CI) | of training, no GPU | faster than the original simulator, core for core |

---

## Technical sheet

| Item | What I used |
|---|---|
| **Problem** | Control a rocket with 6-degree-of-freedom physics: land, hunt targets and complete missions |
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

---

## Results

![Flights completed on each of the 12 challenges: best July model vs. the current AI, with 95% CI](assets/resultados_en.png)

The comparison is hard on the new version: on each challenge, **a single network** faces the best of the six models from the previous version. On average, the best old model completed 37.69% [36.83, 38.56] of the flights, and the current network completes 99.68% [99.65, 99.71].

**It works on what it has never seen.** Three challenges have combinations that do not exist in training:

| Challenge outside training | Game AI [95% CI] | Three trainings: mean ± SD [95% CI] |
|---|---|---|
| Storm: arriving from afar in strong wind and gusts (in training, strong wind only on descents) | 100.00% [99.96, 100.00] | 100.00% ± 0.00 [99.99, 100.00] |
| Marathon: 10 targets and the landing while burning fuel (at most 3 targets in training) | 99.96% [99.90, 99.98] | 98.67% ± 1.86 [94.05, 100.00] |
| Mission impossible: 5 targets with a storm and a drifting barge (in training, missions have no wind) | 100.00% [99.96, 100.00] | 99.35% ± 0.65 [97.74, 100.00] |

**The method is repeatable.** Three trainings from scratch, with different seeds, reach 99.42% ± 0.29 [98.69, 100.00] averaged over the 12 challenges (mean ± standard deviation [95% CI]). The game AI is the best of them on a selection exam kept apart from the test.

![Learning curve of three independent trainings](assets/treino_en.png)

---

## How I got here

The first version used a genetic algorithm and got stuck: on the simplest mission, with a single target, it completed 26.5% [23.9, 29.3] of the flights, and more training did not help. Instead of pushing on, I measured why it failed.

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
- **610 automated tests**, including one that rejects any published percentage without an error or without source data.

---

## The game

You can play the 12 challenges, watch the AI or duel against it in split screen.

![Mission impossible: five targets in the middle of a storm and a landing on a drifting barge](assets/impossivel.gif)

> **Mission impossible:** take off, hit five targets in order in the middle of a storm and land on a drifting barge. The AI never trained on this combination, and it completes 100.00% [99.96, 100.00] of the flights.

![Storm, upside down, low and far, almost out of fuel](assets/desafios.gif)

> **Four challenges:** storm, upside-down start, low and far, and fuel for a single braking burn. First flight of each, no cherry-picking.

![The same start with the AI at different moments of training](assets/evolucao.gif)

> **The AI learning:** the same start with the network at different moments of training.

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
