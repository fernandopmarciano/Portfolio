# A small neural network lands rockets in a game: multitask reinforcement learning against a classical controller

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/) · December 26, 2026 · project version 0.18.0

> Technical report in article form. **It has not been peer reviewed.** Bracketed numbers are the bibliography, at the end of the page. **D** codes are the [data files](#dados) behind each measurement, and **S** is the [open simulator code](../simulador/README.en.md).

## Abstract

**Background.** Powered rocket landing is usually solved by optimization, with a model of the vehicle. **Objective.** To measure how far a small neural network goes when trained from scratch, without a graphics card, in a game simulator with simplified physics, and to compare it with a classical controller tuned for the same tasks. **Method.** A 20,490-parameter network was trained with PPO on 23 scenarios at once, three times, with different seeds. The test has 12 challenges of 10,000 flights each, on seeds used neither for training nor for selection. **Results.** The chosen network completes 99.72% [99.69, 99.75] of the flights (95% CI), and the three trainings 99.49% ± 0.27 [98.82, 100.00] (mean ± standard deviation [95% CI]). The classical controller completes slightly more: 99.93% [99.92, 99.95], a difference of −0.21 [−0.25, −0.18] points. Across three trainings and three tunings of the controller, however, the difference is −0.40 [−1.09, +0.28] and cannot be told apart from zero. On three tests built to defeat the network, it drops to 34.55% [34.01, 35.09]; a second network dedicated to them reaches 91.42% [91.09, 91.73], still below the tuned controller at 98.19% [98.03, 98.33]. **Conclusion.** The network learns by itself a behavior almost as reliable as the hand-made controller's, and faster than two of its three versions. But it does not beat it in completed flights, and it loses its reliability when the task demands a margin that training never asked for.

**Keywords:** reinforcement learning; PPO; multitask; rocket landing; classical control; statistical evaluation.

## 1. Introduction

Landing a rocket on its own engine is a control problem with little fuel, a limited engine and a single chance [[1]](#ref-1). The reference solution is guidance by convex optimization, which computes the trajectory from a model of the vehicle [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4). Deep reinforcement learning [[30]](#ref-30) takes another path: the policy is learned by trial in simulation, and it has been applied to planetary landing with six degrees of freedom [[5]](#ref-5).

This work addresses a game version of the problem. The physics is inspired by the first stage of Falcon 9 [[31]](#ref-31), but simplified, and the vehicle's numbers are game values, not estimates of the real rocket. Three questions matter here:

1. Can a single small network, trained in about an hour on an ordinary computer, solve different tasks such as landing, chasing targets and flying missions?
2. Does it do better than a classical controller carefully tuned for the same tasks?
3. What happens when the task changes in a way training did not foresee?

**Contributions.** (i) An evaluation with 10,000 flights per challenge, three independent trainings and a confidence interval on every measurement. (ii) A comparison with a strong opponent, from the same starts, that shows where the network loses. (iii) A record of attempts that failed, judged by rules written before each test. (iv) An [open simulator](../simulador/README.en.md) with both networks, to play and to check.

## 2. Related work

**Landing guidance.** Açıkmeşe and Ploen formulated powered descent on Mars as convex programming [[2]](#ref-2). The approach was extended to minimize landing error [[3]](#ref-3) and to handle non-convex engine and pointing limits without loss [[4]](#ref-4). The classical controller in this work is simpler than those methods: it solves no optimization in flight. The comparison in section 4 does not extend to them.

**Reinforcement learning for landing.** Gaudet, Linares and Furfaro trained a policy for planetary landing with six degrees of freedom [[5]](#ref-5). Here the flight uses three, and the tasks include airborne targets and missions.

**Training on many scenarios.** Changing the simulator at every flight is the idea of domain randomization, proposed to take networks from simulation to the real world [[6]](#ref-6). Choosing the order or frequency of tasks is curriculum learning [[7]](#ref-7), [[8]](#ref-8). Simulating many agents in parallel cuts training from hours to minutes [[9]](#ref-9). This project uses all three ideas, without claiming transfer to a real vehicle.

**Neuroevolution.** Genetic algorithms can train deep networks on reinforcement tasks [[10]](#ref-10). The previous version of this project used one, and its models serve here as a starting point.

**Evaluation.** Reinforcement learning results vary a lot with the seed and with implementation details [[11]](#ref-11), and few repetitions call for intervals, not just means [[12]](#ref-12). The choices in section 3.6 come from there.

## 3. Method

### 3.1 Simulator

The state is integrated with a fourth-order Runge-Kutta method [[32]](#ref-32) every 0.02 s. The original equations have six degrees of freedom and the game uses three: horizontal position, height and one rotation. The rocket is 42.6 m tall, with 2 t of dry mass and up to 18 t of fuel. The engine throttles from 40% to 100% of its force, or is off, and burns mass. There is drag and lift, with air density falling exponentially with height from the standard sea-level value [[33]](#ref-33), a mean wind with a logarithmic profile [[34]](#ref-34) and gusts from an Ornstein-Uhlenbeck process [[13]](#ref-13). All constants are in the code [S: [fisica.py](../simulador/foguete/fisica.py)].

For training, the same game was compiled with Numba [[14]](#ref-14) and runs 1,024 rockets in parallel. On a single core, it does 1.31 ± 0.10 thousand [1.24, 1.38] times more steps per second than the original environment (mean ± SD of 10 repetitions [95% CI]) [[D23]](#dados). In the original environment, with a Gymnasium interface [[15]](#ref-15), the chosen network completed 99.6% [98.8, 99.9] of 720 flights [[D9]](#dados), consistent with Table 2.

### 3.2 Tasks and success criterion

Table 1 lists the 12 challenges and the three hard tests. Starts are drawn within the given ranges.

**Table 1.** Starting conditions. \* A combination that does not exist in training. Source: [S: [desafios.py](../simulador/foguete/desafios.py)].

| Challenge | Altitude (m) | Fall (m/s) | Wind + gust (m/s) | Tank (% of full) | Particularity |
|---|---|---|---|---|---|
| Classic landing | 150–350 | 12–35 | 0–3 + 0–1 | 70–100 | – |
| Fast approach | 240–300 | 8–20 | 0 | 75–100 | – |
| Low and far | 40–90 | 0–8 | 0 | 75–100 | – |
| Storm \* | 240–300 | 8–20 | 8–14 + 4–8 | 75–100 | – |
| Upside down | 400–550 | 0–25 | 0 | 75–100 | inverted ±54° |
| Drifting barge | 240–300 | 8–20 | 0 | 75–100 | barge at 2–4 m/s |
| Almost out of fuel | 300–450 | 10–40 | 0 | 5–10 | – |
| Target hunt | 60–120 | −5–5 | 0 | 70–100 | – |
| 3-target mission | – | – | 0 | 85–100 | 3 targets |
| 10-target marathon \* | – | – | 0 | 100 | 10 targets |
| Mission impossible \* | – | – | 8–14 + 4–8 | 85–100 | 5 targets; barge at 1–3 m/s |
| Chaos | 150–600 | −10–50 | 0–6 + 0–3 | 60–100 | any attitude |
| Rough sea | 240–300 | 8–20 | 0 | 75–100 | deck ±3–4 m. every 4–5 s |
| Moving target | 60–120 | −5–5 | 0 | 70–100 | circle of 60–80 m. lap in 10–14 s |
| Failing engine | 150–350 | 12–35 | 0–3 + 0–1 | 70–100 | cuts of 0.3–0.5 s. every 3–5 s |

A **landing** counts when legs or engine touch the barge at less than 5 m/s vertically and 8 m/s in total, with less than 10° of tilt and 15°/s of rotation, at least 5 m from the edge. A **target** counts when any part of the rocket comes within 8 m of its center. A **mission** requires every target, in order, and the landing. Any other ending is a failure, including running out of time [S: [voo.py](../simulador/foguete/voo.py)].

### 3.3 Network, observation and action

The policy is a network with two hidden layers of 128 tanh units: 20 → 128 → 128 → 10, with 20,490 parameters. The critic has the same size (19,329 parameters) and exists only in training. The 20 inputs are distances to the goal at two scales, velocities at two scales, sine and cosine of the tilt, rotation, weight-to-thrust ratio, current throttle, type of goal, position of the next goal and a clock of time without descending. The clock only runs early in training (section 3.5). In selection, in the test and in the game it is always zero, so the network flies on 19 useful inputs. Distances go through an inverse hyperbolic sine, which separates small values well without clipping large ones. The 10 outputs choose one of five throttle levels and one of five rotation levels. The network decides 10 times per second and, in the test, always uses the most likely action [S: [pilotos.py](../simulador/foguete/pilotos.py)].

### 3.4 Reward

The reward combines a potential term, small costs per decision and a value at the end of the flight. The potential term follows Ng, Harada and Russell, who proved that this form does not change the optimal policy [[16]](#ref-16). In missions the proof does not fully apply, as explained at the end of this section:

```math
r_t = \gamma\,\Phi(s_{t+1}) - \Phi(s_t) - 0.006 - 0.012\,|\omega| - 0.006\,n_t - 0.02\,c_t + R_{\mathrm{end}}
```

where $`\omega`$ is the rotation (rad/s), $`n_t`$ counts how many of the two commands changed, and $`c_t`$ is 1 when chasing targets and 0 when landing. The potential is

```math
\Phi = -\frac{4d}{d+100} - \frac{4d}{d+20} - \left[\,2\,\min\!\left(\max\!\left(\frac{v-1-\sqrt{5d}}{20},\,0\right),\,2\right) + \max\!\left(1-\frac{h}{60},\,0\right)\min(|\psi|,1)\right]_{\mathrm{landing}}
```

with $`d`$ the distance to the goal (m), $`v`$ the speed relative to the deck (m/s), $`h`$ the height above it (m) and $`\psi`$ the tilt (rad). The bracketed term exists only when landing. At the end of the flight, $`R_{\mathrm{end}}`$ is:

- landing or mission: $`10 + 5q`$, where $`q`$ goes from 0 to 1 and measures softness, centering and uprightness;
- target: $`5`$, also for each intermediate target of a mission, without ending the flight;
- crash: $`-(10 + 4\min(|\Delta x|/100,\,1) + 3\min(v/30,\,1))`$, so that a near miss costs less;
- leaving the flight area or an empty tank: $`-17`$;
- 3 s without descending, a rule that holds only early in training: $`-14`$.

Running out of time is not punished: it is treated as truncation, with the value estimated by the critic [[35]](#ref-35).

**Where the proof does not hold.** When the network hits an intermediate target, that target's potential is closed at zero, and the next goal's starts counting from its own value. At that step, the formula above loses the term $`\gamma\,\Phi(s_{t+1})`$. Since $`\Phi`$ is negative, this amounts to an extra prize per target, larger the farther away the next goal is. So in missions there is no guarantee that the optimal policy is the same as without the potential. I did not measure the effect.

### 3.5 Training

The algorithm is PPO [[17]](#ref-17) with generalized advantage estimation [[18]](#ref-18) and the Adam optimizer [[19]](#ref-19), in the Stable-Baselines3 implementation [[20]](#ref-20) on PyTorch [[21]](#ref-21) and NumPy [[22]](#ref-22).

| Hyperparameter | Value | Hyperparameter | Value |
|---|---|---|---|
| Decisions per training | 40 million | Discount γ | 0.998 (0.9995 in network 2) |
| Parallel rockets | 1,024 | GAE λ | 0.95 |
| Decisions per rollout | 64 per rocket | PPO clip | 0.2 |
| Epochs per rollout | 4 | Target KL | 0.03 |
| Minibatch | 4,096 | Entropy | 0.01 → 0.0005 |
| Learning rate | 5·10⁻⁴, linear decay | Maximum gradient norm | 0.5 |

A discount of 0.998 gives a horizon of $`1/(1-\gamma)`$ = 500 decisions [[30]](#ref-30), or 50 s. Training mixes 23 scenarios. Every five rollouts, the weight of each becomes $`0.25 + 4p(1-p)`$, with $`p`$ its recent success rate: scenarios being learned get more flights, and none is abandoned. During the first 30% of training, 3 s without descending ends a landing flight, which keeps the network from learning only to hover. On a Ryzen 5 5600G processor, without a graphics card, network 1's three trainings took 51.6 ± 3.4 minutes [43.1, 60.1], and the six with 26 scenarios, 29.2 ± 2.0 minutes [27.1, 31.3] [[D4]](#dados). I did not investigate why the latter were faster.

### 3.6 Evaluation

**Seed separation.** There are three disjoint ranges: training (below 1,000,000), selection (1,000,000 to 1,999,999) and test (2,000,000 and above). The game's network is the one with the best selection score among three trainings: 99.29% [99.14, 99.42], against 99.07% [98.90, 99.22] and 99.23% [99.07, 99.36] for the others [[D3]](#dados). All three nearly tie on that score.

**Opponent.** The classical controller computes the speed at which it can still brake, $`v=\sqrt{2ad}`$, turns the speed error into thrust and rotates the rocket with a proportional-derivative controller [[36]](#ref-36). It reads the same 20 variables, chooses among the same 25 actions and decides at the same rate. Its 38 gains were tuned with CMA-ES [[23]](#ref-23) on training flights. There are three versions: *precise* counts only lost flights, *fast* also counts time, and *calm* is the starting point of the tuning. A fourth was tuned for the three hard tests.

**Earlier models.** Six models from July 2026, trained with a genetic algorithm or PPO, one for each flying style. Each challenge uses the best of them, chosen on the test itself, which favors them [[37]](#ref-37).

**Statistics.** Flight proportions carry Wilson's 95% interval [[24]](#ref-24), which has better coverage than the usual one when the proportion is near 100% [[25]](#ref-25). Differences between pilots use Newcombe's method from the two intervals [[26]](#ref-26). Means across trainings carry a standard deviation and a t interval [[27]](#ref-27), and the difference between two training methods uses Welch's [[28]](#ref-28). If all three trainings tie at 100%, the Wilson interval of the pooled flights is used.

**Times.** Mean time counts completed flights only and is the plain average of the challenges. Its 95% interval comes from the standard deviation of the flights in each challenge. Across trainings, the standard deviation and the t interval apply.

**Adoption rules.** Every change to the game's AI was judged by a criterion written before the measurement. The judgment used the test seeds. So the test chose no network, but it decided whether a method entered the game (section 6).

## 4. Results

### 4.1 The 12 challenges

**Table 2.** Completed flights [95% CI]: 10,000 per challenge and pilot, and 2,000 for the earlier models. The controller is the precise version. Data: [[D1]](#dados), [[D2]](#dados), [[D5]](#dados), [[D7]](#dados).

| Challenge | Best earlier model | Classical controller | Network 1 | Network 1 − controller (points) | Three trainings, mean ± SD |
|---|---|---|---|---|---|
| Classic landing | 59.8% [57.6, 61.9] | 100.00% [99.96, 100.00] | **100.00% [99.96, 100.00]** | 0.00 [−0.04, +0.04] | 100.00% ± 0.01 [99.98, 100.00] |
| Fast approach | 76.5% [74.6, 78.3] | 100.00% [99.96, 100.00] | **100.00% [99.96, 100.00]** | 0.00 [−0.04, +0.04] | 100.00% ± 0.00 [99.99, 100.00] |
| Low and far | 83.0% [81.2, 84.5] | 100.00% [99.96, 100.00] | **99.40% [99.23, 99.53]** | −0.60 [−0.77, −0.46] | 99.68% ± 0.25 [99.06, 100.00] |
| Storm | 76.0% [74.1, 77.9] | 100.00% [99.96, 100.00] | **100.00% [99.96, 100.00]** | 0.00 [−0.04, +0.04] | 100.00% ± 0.00 [99.99, 100.00] |
| Upside down | 13.3% [11.9, 14.9] | 99.67% [99.54, 99.76] | **99.20% [99.01, 99.36]** | −0.47 [−0.68, −0.26] | 98.97% ± 0.27 [98.30, 99.64] |
| Drifting barge | 20.1% [18.4, 22.0] | 100.00% [99.96, 100.00] | **100.00% [99.96, 100.00]** | 0.00 [−0.04, +0.04] | 100.00% ± 0.00 [99.99, 100.00] |
| Almost out of fuel | 0.0% [0.0, 0.2] | 99.98% [99.93, 99.99] | **99.84% [99.74, 99.90]** | −0.14 [−0.24, −0.06] | 99.94% ± 0.09 [99.72, 100.00] |
| Target hunt | 86.5% [85.0, 88.0] | 100.00% [99.96, 100.00] | **100.00% [99.96, 100.00]** | 0.00 [−0.04, +0.04] | 100.00% ± 0.00 [99.99, 100.00] |
| 3-target mission | 0.6% [0.3, 1.0] | 100.00% [99.96, 100.00] | **100.00% [99.96, 100.00]** | 0.00 [−0.04, +0.04] | 99.66% ± 0.36 [98.76, 100.00] |
| 10-target marathon | 0.0% [0.0, 0.2] | 100.00% [99.96, 100.00] | **99.96% [99.90, 99.98]** | −0.04 [−0.10, 0.00] | 98.67% ± 1.86 [94.05, 100.00] |
| Mission impossible | 0.0% [0.0, 0.2] | 100.00% [99.96, 100.00] | **99.81% [99.70, 99.88]** | −0.19 [−0.30, −0.11] | 99.25% ± 0.68 [97.57, 100.00] |
| Chaos | 21.2% [19.5, 23.1] | 99.55% [99.40, 99.66] | **98.45% [98.19, 98.67]** | −1.10 [−1.38, −0.83] | 97.74% ± 0.62 [96.20, 99.28] |
| **Average** | 36.42% [35.82, 37.04] | 99.93% [99.92, 99.95] | **99.72% [99.69, 99.75]** | −0.21 [−0.25, −0.18] | 99.49% ± 0.27 [98.82, 100.00] |

![Difference in percentage points between the network and the classical controller in each challenge](figuras/diferenca_en.png)

**Figure 1.** Network minus controller in completed flights, with 95% CI: network 1 against the precise version on the 12 challenges, and network 2 against the tuned version on the three hard tests. Left of zero, the controller wins. The scale differs between panels. Data: [[D1]](#dados), [[D5]](#dados), [[D10]](#dados), [[D11]](#dados).

Network 1 completes 99.72% [99.69, 99.75] of the flights on average [[D1]](#dados). In seven challenges, the difference from the controller fits within the error. In the other five the controller completes more, and the largest gap is in Chaos: −1.10 [−1.38, −0.83] points.

**The method repeats, with one caveat.** The mean of the three trainings is 99.49% ± 0.27 [98.82, 100.00] [[D2]](#dados). The variation concentrates in the marathon, where one training completed 96.54% [96.16, 96.88].

**Unseen conditions.** On the three challenges marked \* in Table 1, the three trainings complete 100.00% ± 0.00 [99.99, 100.00] (Storm), 98.67% ± 1.86 [94.05, 100.00] (Marathon) and 99.25% ± 0.68 [97.57, 100.00] (Mission impossible) [[D2]](#dados). These are new combinations of conditions already seen, in the same simulator.

![Learning curve of the three trainings](../assets/treino_en.png)

**Figure 2.** Selection score along the three trainings. Data: [[D4]](#dados).

**Against the earlier models.** The best of six in each challenge completes 36.42% [35.82, 37.04] on average [[D7]](#dados). Seven of the 12 challenges did not exist in their training. On the five that did, and with fuel frozen as in the original training, the comparison is 66.18% [64.86, 67.48] against 99.98% [99.97, 99.99] [[D8]](#dados). It is the fairer of the two. The algorithm, the observation, the decision rate and the reward all changed at once, so the gain cannot be credited to any one of them.

### 4.2 Speed and duels

**Table 3.** Network 1 against the three versions of the controller, averaged over the 12 challenges. The network takes 24.41 s [24.38, 24.43] per flight. Times with 95% CI. In a duel, from the same start, whoever completes wins and, if both complete, whoever arrives first; under 0.1 s is a tie. Data: [[D1]](#dados), [[D5]](#dados), [[D6]](#dados).

| Controller | Completed | Mean time | Network 1 − controller | Network 1 wins | Network 1 loses | Ties |
|---|---|---|---|---|---|---|
| Precise | 99.93% [99.92, 99.95] | 27.35 s [27.32, 27.38] | −0.21 [−0.25, −0.18] | 81.98% [81.76, 82.19] | 15.23% [15.03, 15.43] | 2.79% [2.70, 2.89] |
| Fast | 99.78% [99.75, 99.80] | 23.56 s [23.54, 23.58] | −0.06 [−0.10, −0.02] | 27.65% [27.40, 27.91] | 68.71% [68.44, 68.97] | 3.64% [3.54, 3.75] |
| Calm | 99.79% [99.76, 99.82] | 30.56 s [30.54, 30.59] | −0.07 [−0.11, −0.03] | 95.51% [95.39, 95.63] | 3.86% [3.75, 3.97] | 0.63% [0.59, 0.68] |

The network is faster than the precise and calm versions and beats both in most duels. The fast version is better on both criteria: it completes more and arrives first.

### 4.3 Three tests built for the network to lose

The three tests repeat known starts with one twist each. Their difficulty was adjusted on training flights until it separated the pilots, so the size of network 1's drop is partly my choice, not a general property.

**Table 4.** Completed flights [95% CI], 10,000 per test and pilot; in the last two rows, differences in points. Data: [[D10]](#dados), [[D11]](#dados).

| Pilot | Rough sea | Moving target | Failing engine | Average |
|---|---|---|---|---|
| Network 2 | 99.39% [99.22, 99.52] | 90.80% [90.22, 91.35] | 84.06% [83.33, 84.76] | 91.42% [91.09, 91.73] |
| Network 1 | 49.67% [48.69, 50.65] | 43.05% [42.08, 44.02] | 10.93% [10.33, 11.56] | 34.55% [34.01, 35.09] |
| Tuned controller | 100.00% [99.96, 100.00] | 95.18% [94.74, 95.58] | 99.38% [99.21, 99.52] | 98.19% [98.03, 98.33] |
| Calm controller | 94.95% [94.50, 95.36] | 49.09% [48.11, 50.07] | 90.19% [89.59, 90.76] | 78.08% [77.60, 78.54] |
| Precise controller | 86.09% [85.40, 86.75] | 90.41% [89.82, 90.97] | 5.55% [5.12, 6.02] | 60.68% [60.13, 61.23] |
| Fast controller | 17.58% [16.85, 18.34] | 90.41% [89.82, 90.97] | 2.25% [1.98, 2.56] | 36.75% [36.20, 37.29] |
| Network 2 − Network 1 | +49.72 [+48.73, +50.71] | +47.75 [+46.62, +48.87] | +73.13 [+72.17, +74.05] | +56.87 [+56.24, +57.49] |
| Network 2 − tuned controller | −0.61 [−0.78, −0.47] | −4.38 [−5.08, −3.68] | −15.32 [−16.06, −14.60] | −6.77 [−7.12, −6.42] |

Network 1, which did not train under these conditions, completes 34.55% [34.01, 35.09]. The most likely explanation is a lack of margin. At the worst moment of the Classic landing descent, it uses 0.76 ± 0.04 of the available braking, and the tuned controller 0.24 ± 0.11 (mean ± deviation between landings) [[D15]](#dados). A pilot that brakes at the limit cannot make up for an engine that cuts out for half a second.

Failing engine is the hardest test for network 2: 84.06% [83.33, 84.76]. At least one of the pilots tested won every start of the sea and target tests. With the failing engine, 0.42% [0.31, 0.57] of the starts were won by none, 42 in 10,000 [[D13]](#dados).

In the duels pooled over the three tests, network 2 beats the tuned controller 72.11% [71.60, 72.61] of the time, although it completes fewer flights, because it arrives first in the sea and engine tests [[D12]](#dados).

### 4.4 One network for everything: three rejected attempts

Before using two networks, I tried three times to train one for all 15 tests. Among other criteria, the rule required the loss on the 12 challenges not to exceed 1 point, with the whole 95% CI above that limit. In the last two attempts, it also required a mean time per flight below 30.6 s, the calm controller's. That criterion used the mean, not the interval.

**Table 5.** Three trainings per attempt, mean ± deviation [95% CI]. The difference is from the three trainings of network 1. The last column gives the criteria that were enough to reject it. Data: [[D16]](#dados), [[D2]](#dados).

| Attempt | The 12 challenges | Difference (points) | Time per flight | The 3 hard tests | Why it was rejected |
|---|---|---|---|---|---|
| 26 scenarios, γ = 0.998 | 98.74% ± 0.21 [98.22, 99.25] | −0.75 [−1.38, −0.12] | 33.0 ± 3.1 s [25.4, 40.7] | 87.76% ± 1.55 [83.90, 91.62] | may lose more than 1 point |
| 26 scenarios, γ = 0.9995 | 97.79% ± 2.00 [92.82, 100.00] | −1.70 [−6.72, +3.32] | 32.9 ± 2.6 s [26.4, 39.3] | 88.12% ± 1.15 [85.25, 90.98] | may lose more than 1 point; slower than 30.6 s |
| Same, sampling the action | 99.29% ± 0.33 [98.48, 100.00] | −0.20 [−0.98, +0.58] | 30.8 ± 1.9 s [26.2, 35.4] | 88.91% ± 0.83 [86.86, 90.96] | slower than 30.6 s |

All three gain a lot on the hard tests and none passed the rule. On time, the rejection comes from the mean: with only three trainings, the intervals are wide and include 30.6 s. The way out was to use two networks, each where it is good. The second was chosen among 138 networks saved along six trainings, in two rounds of selection flights [[D17]](#dados). In the test, it beats network 1 on all three (Table 4). Elsewhere it is no use: on the 12 challenges it would complete 93.82% [93.68, 93.96] [[D14]](#dados). The game picks the network, by the name of the test, because none of the 20 variables carries that information.

### 4.5 Check in the open simulator

The published simulator was written anew, without Numba, with only the three degrees of freedom in use. In 258 reference flights spread over the 15 tests, every flight ends the same way and at the same step as in the original project [S: [test_simulador.py](../simulador/testes/test_simulador.py)]. In 10,000 new Failing-engine flights, on seeds no earlier stage had used, network 2 completes 83.94% [83.21, 84.65] [[D18]](#dados), consistent with the 84.06% [83.33, 84.76] of Table 4. To repeat it: `python testes/medir_ia.py motor 10000 --original`.

**The published game is not the same as this article's test.** After these measurements, it changed to play better. The `--original` option undoes the changes:

- the start is drawn from a larger area of the map;
- target challenges end only after the landing;
- Chaos, 3-target mission and 10-target marathon left the menu, and Mission impossible is now called 5 targets + landing.

The networks are the same, with no new training, but the numbers change. In 2,000 flights per challenge under the game's rules, network 1 completes 96.5% [95.6, 97.2] on Almost out of fuel, and network 2 completes 80.0% [78.2, 81.7] on Failing engine [[D19]](#dados). The values in this article hold only for the conditions in Table 1. The game also runs in the [browser](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/), with nothing to install.

### 4.6 How much varies from one model to another

Tables 2 to 4 measure finished pilots: their error is flight to flight. A new training would give another network, and a new tuning, another controller. Here each method was repeated three times from scratch, with different seeds, and all of them flew the same 10,000 test starts per challenge. The number is the mean ± standard deviation across models, with the 95% CI of the mean from Student's t [[27]](#ref-27), and the difference between methods uses Welch [[28]](#ref-28).

**Table 6.** Average of the 12 challenges, three models per method. The last column is network 1 minus the controller, in points. Data: [[D2]](#dados), [[D20]](#dados).

| Method | Completed flights | Time per flight | Network 1 − controller |
|---|---|---|---|
| Network 1, three trainings | 99.49% ± 0.27 [98.82, 100.00] | 24.1 ± 0.3 s [23.3, 25.0] | – |
| Precise controller, three tunings | 99.89% ± 0.04 [99.79, 100.00] | 29.4 ± 0.5 s [28.1, 30.7] | −0.40 [−1.09, +0.28] |
| Fast controller, three tunings | 99.73% ± 0.05 [99.60, 99.86] | 23.99 ± 0.01 s [23.96, 24.01] | −0.24 [−0.93, +0.45] |

**The controller's advantage is not confirmed between methods.** Between the two pilots of Table 2, the precise controller completes more, well beyond the error. Between the methods, the difference is −0.40 [−1.09, +0.28] points, and the interval includes zero: with three models on each side, there is no telling which method completes more. In these samples, the network varied more from training to training than the controller from tuning to tuning. The calm controller is not in the table because it is the starting point, with no tuning and no random draw.

**Table 7.** The three hard tests, three models per method. For network 2, each training contributes its network with the best selection score, not the best of all. The last column is the difference of the average from the tuned controller, in points. Data: [[D10]](#dados), [[D20]](#dados), [[D22]](#dados).

| Method | Rough sea | Moving target | Failing engine | Average | Minus the controller |
|---|---|---|---|---|---|
| Network 2, γ = 0.9995 | 99.41% ± 0.91 [97.15, 100.00] | 84.12% ± 3.83 [74.62, 93.63] | 87.11% ± 4.67 [75.51, 98.71] | 90.21% ± 0.52 [88.93, 91.50] | −7.72 [−9.08, −6.36] |
| Network 2, γ = 0.998 | 99.96% ± 0.07 [99.79, 100.00] | 80.23% ± 5.60 [66.31, 94.15] | 89.73% ± 6.12 [74.54, 100.00] | 89.97% ± 0.99 [87.51, 92.43] | −7.96 [−10.46, −5.46] |
| Network 1 | 43.70% ± 6.79 [26.84, 60.56] | 42.39% ± 13.10 [9.85, 74.92] | 9.86% ± 4.48 [0.00, 20.98] | 31.98% ± 2.65 [25.41, 38.56] | −65.95 [−72.54, −59.36] |
| Tuned controller | 99.95% ± 0.05 [99.83, 100.00] | 94.51% ± 0.59 [93.06, 95.97] | 99.34% ± 0.06 [99.19, 99.48] | 97.93% ± 0.18 [97.48, 98.39] | – |

**Here the controller's advantage is confirmed.** It is larger than the variation across models with both discounts. As for the game's network 2, it completes 91.42% [91.09, 91.73], above the average of the trainings: part of that number probably comes from it being the one chosen among 138 [[37]](#ref-37). From a new training, the value in Table 7 is what to expect.

**Table 8.** Duels on the 12 challenges, with each of network 1's three trainings against the controller versions in the game. Data: [[D21]](#dados).

| Controller | The network wins | The network loses | Ties |
|---|---|---|---|
| Precise | 81.33% ± 5.43 [67.84, 94.82] | 16.12% ± 5.06 [3.55, 28.68] | 2.55% ± 0.45 [1.42, 3.68] |
| Fast | 30.94% ± 7.21 [13.02, 48.86] | 65.62% ± 7.51 [46.95, 84.29] | 3.44% ± 0.43 [2.38, 4.51] |
| Calm | 93.57% ± 2.05 [88.48, 98.65] | 5.61% ± 1.84 [1.03, 10.18] | 0.83% ± 0.21 [0.31, 1.34] |

**What has no variation across models.** Each July model was trained only once, and the third attempt of Table 5 reuses the trainings of the second. For July, only the flight-to-flight error exists.

## 5. Discussion

**Question 1: can a small network solve different tasks?** Yes, within this simulator. A 20-thousand-parameter network completes landings, targets and missions, and three trainings from scratch reach similar results.

**Question 2: is it better than the classical controller?** Not in completed flights. Between the game's two pilots, the difference is small, −0.21 [−0.25, −0.18] points, but larger than the flight-to-flight error. Between the methods, counting the variation from model to model, it is −0.40 [−1.09, +0.28] and fits within the error (Table 6). What the network offers is something else: nobody wrote down how to fly. The controller needed one law for landing and another for chasing targets, corrected by hand. The network needed a reward and a set of scenarios, which are also human work. I did not measure the effort on either side, so I do not claim which costs less.

**Question 3: what happens when the task changes?** Network 1 loses almost all its reliability with a failing engine, from 100.00% [99.96, 100.00] on the equivalent landing to 10.93% [10.33, 11.56]. My reading is that it learned to fly at the limit: the reward pays for arriving early, and nothing in training asked for margin. The same happens to the precise and fast versions of the controller, tuned on the same scenarios (Table 4). The problem seems to lie in the objective, not in the network.

**Why was one network not enough?** One hypothesis is that the tasks pull the policy in opposite directions: haste in some, caution in others. Conflict between tasks is a known problem in multitask learning [[29]](#ref-29). I did not test methods that address it, nor did I tell the network which test it is in.

## 6. Limitations and threats to validity

**Internal validity**

- **Only three models per method.** This holds for the trainings and for the controller's tunings (section 4.6). The interval across trainings is wide, and small differences between methods cannot be seen [[12]](#ref-12).
- **Network 2 is the best of 138.** Its number was measured on flights separate from the choice, but it describes that network, not what a new training would give [[37]](#ref-37). Section 4.6 measures that variation.
- **The test was consulted more than once.** The same test seeds judged the attempts in Table 5 and network 2. No network was chosen on them, but decisions about the next step had seen those results.
- **Rules without external registration.** The criteria were written before each measurement in the private repository, not in a public registry [[40]](#ref-40).
- **Hyperparameters.** They come from short tests with one training each. There was no systematic search and no full ablation study.

**Statistical validity**

- **Paired starts treated as independent.** Network and controller fly the same starts, and the interval of the difference does not use that, as a method for paired proportions would [[38]](#ref-38). If outcomes tend to fail together, it is wider than needed.
- **No correction for multiple comparisons.** There are 15 challenges, with no adjustment such as Holm's [[39]](#ref-39). The conclusions rest on the averages, not on a single challenge near the limit.
- **Averages of different challenges.** The interval of the average treats the flights as a single sample, which is conservative when rates differ between challenges [[41]](#ref-41).

**External validity**

- **It is a game.** The physics is simplified, the flight is planar and the state is read perfectly. Nothing here supports conclusions about a real rocket.
- **No claim of robustness to reading errors.** I ran a test with sensor errors, and it was one of the rule's criteria in the last two attempts of Table 5. The third also failed it. The results were left out of this article, which is about the game, where readings are perfect.
- **The opponent is not the state of the art.** I did not compare with guidance by convex optimization [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4).
- **No test with people.** The difficulty levels in the open simulator (Easy to Extreme) were assigned by me, not measured with players.
- **The training is not public.** The networks, the simulator and the data are; the training code is not. Section 3 describes what is needed to redo it, but an exact repetition depends on the author.

## 7. Conclusion

A 20-thousand-parameter network, trained in under an hour without a graphics card, completes 99.72% [99.69, 99.75] of the flights in 12 challenges of a rocket game. A well-tuned classical controller completes 99.93% [99.92, 99.95]. Counting the variation across three models of each method, the difference is −0.40 [−1.09, +0.28] points, and there is no telling which method completes more. The game's network does not beat it in reliability, but wins 81.98% [81.76, 82.19] of the duels against the precise version, by arriving first. When the task starts to demand margin, it fails, and the fix cost a second network.

**Future work**, in order of usefulness: tell the network which test it is in, to go back to having one; repeat each method more times, because three models leave wide intervals; compare with optimization-based guidance; and measure difficulty with players.

## Data and code availability

- **Data:** every file cited with a D code is in [dados/](dados/). The program [conferir.py](conferir.py) redoes the arithmetic and checks every measurement with an interval on this page, on the project's page and on the simulator's. It also rejects any percentage without an error.
- **Simulator and networks:** [open source](../simulador/README.en.md), MIT license, also [in the browser](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/).
- **Training code:** private repository, available from the author on request.

## How to cite

MARCIANO, F. *A small neural network lands rockets in a game: multitask reinforcement learning against a classical controller*. Technical report, 2026. <https://github.com/fernandopmarciano/Portfolio/tree/main/rocket-landing-rl/artigo>

## Statements

**Use of generative AI.** The code, the analyses and this text were made with the assistance of Claude, by Anthropic. The author set the objectives and criteria and answers for the content. **Funding:** none. **Conflict of interest:** the author is also the developer of the system evaluated. **Human participants:** none.

<a id="dados"></a>
## Data

| Code | What it measures | Files |
|---|---|---|
| D1 | The first network on the 12 challenges, 10,000 flights each | [piloto_desafios.json](dados/piloto_desafios.json) |
| D2 | The three trainings on the same 12 challenges | [sementes_desafios.json](dados/sementes_desafios.json) |
| D3 | The three trainings on the selection test | [sementes_selecao.json](dados/sementes_selecao.json) |
| D4 | Learning curve and minutes of each training | [curva_s0.csv](dados/curva_s0.csv), [curva_s1.csv](dados/curva_s1.csv), [curva_s2.csv](dados/curva_s2.csv), [tempos_treino.csv](dados/tempos_treino.csv) |
| D5 | The three versions of the classical controller on the 12 challenges | [controle_desafios.json](dados/controle_desafios.json), [controle_rapido_desafios.json](dados/controle_rapido_desafios.json), [controle_calmo_desafios.json](dados/controle_calmo_desafios.json) |
| D6 | Duels of the first network against the controller, same starts | [duelo_controle.json](dados/duelo_controle.json) |
| D7 | The six earlier models on the 12 challenges, 2,000 flights each | [julho_ga_mission1_gen100.json](dados/julho_ga_mission1_gen100.json), [julho_ppo_mission3_best.json](dados/julho_ppo_mission3_best.json), [julho_ppo_target_best.json](dados/julho_ppo_target_best.json), [julho_realistic_best.json](dados/julho_realistic_best.json), [julho_realistic_general.json](dados/julho_realistic_general.json), [julho_target_best.json](dados/julho_target_best.json) |
| D8 | The AI and the earlier models with fuel use switched off | [tanque_parado_piloto_desafios.json](dados/tanque_parado_piloto_desafios.json), [tanque_parado_julho_ga_mission1_gen100.json](dados/tanque_parado_julho_ga_mission1_gen100.json), [tanque_parado_julho_ppo_mission3_best.json](dados/tanque_parado_julho_ppo_mission3_best.json), [tanque_parado_julho_ppo_target_best.json](dados/tanque_parado_julho_ppo_target_best.json), [tanque_parado_julho_realistic_best.json](dados/tanque_parado_julho_realistic_best.json), [tanque_parado_julho_realistic_general.json](dados/tanque_parado_julho_realistic_general.json), [tanque_parado_julho_target_best.json](dados/tanque_parado_julho_target_best.json) |
| D9 | The first network in the original game environment | [jogo_desafios.json](dados/jogo_desafios.json) |
| D10 | Both networks on the three hard tests, and network 1's three trainings on them | [novos_piloto_provas.json](dados/novos_piloto_provas.json), [novos_piloto.json](dados/novos_piloto.json), [novos_sementes.json](dados/novos_sementes.json) |
| D11 | The four versions of the controller on the three hard tests | [novos_controle.json](dados/novos_controle.json), [novos_controle_rapido.json](dados/novos_controle_rapido.json), [novos_controle_calmo.json](dados/novos_controle_calmo.json), [novos_controle_novos.json](dados/novos_controle_novos.json) |
| D12 | Duels of the second network on the three hard tests | [novos_duelo_provas.json](dados/novos_duelo_provas.json) |
| D13 | Starts that nobody won | [novos_sem_solucao.json](dados/novos_sem_solucao.json) |
| D14 | The second network on the 12 challenges | [novos_piloto_provas_nos_12.json](dados/novos_piloto_provas_nos_12.json) |
| D15 | How much of the available braking each pilot uses | [novos_freada.csv](dados/novos_freada.csv) |
| D16 | The three single-network attempts, three trainings each | [regra_5_7_nova_12.json](dados/regra_5_7_nova_12.json), [regra_5_7_nova_provas.json](dados/regra_5_7_nova_provas.json), [regra_5_8_nova_12.json](dados/regra_5_8_nova_12.json), [regra_5_8_nova_provas.json](dados/regra_5_8_nova_provas.json), [regra_5_9_nova_12.json](dados/regra_5_9_nova_12.json), [regra_5_9_nova_provas.json](dados/regra_5_9_nova_provas.json) |
| D17 | How the second network was chosen among 138 | [regra_5_10_rodada_1.csv](dados/regra_5_10_rodada_1.csv), [regra_5_10_rodada_2.json](dados/regra_5_10_rodada_2.json) |
| D18 | The second network in the open simulator, with the original starts, 10,000 new Failing-engine flights | [simulador_aberto.json](dados/simulador_aberto.json) |
| D19 | Both networks in the published game, with the game's starts, 2,000 flights per challenge | [simulador_jogo.json](dados/simulador_jogo.json) |
| D20 | Three independent tunings of the controller: precise and fast on the 12 challenges, and the hard tests' one on them | [controle_ajustes.json](dados/controle_ajustes.json), [controle_rapido_ajustes.json](dados/controle_rapido_ajustes.json), [novos_controle_ajustes.json](dados/novos_controle_ajustes.json) |
| D21 | Duels of network 1's three trainings against each controller | [duelo_treinos_preciso.json](dados/duelo_treinos_preciso.json), [duelo_treinos_rapido.json](dados/duelo_treinos_rapido.json), [duelo_treinos_calmo.json](dados/duelo_treinos_calmo.json) |
| D22 | The network with the best selection score in each of the six trainings, on the three hard tests | [novos_provas_treinos_0998.json](dados/novos_provas_treinos_0998.json), [novos_provas_treinos_09995.json](dados/novos_provas_treinos_09995.json) |
| D23 | Steps per second of the original and the compiled environments, 10 repetitions | [velocidade.json](dados/velocidade.json) |

In the files, `n` is the number of flights, `sucesso` the percentage completed, `ic95` the Wilson interval, and `falhas` counts the reasons for failure. The [dados/](dados/) folder holds unmodified copies of the project's files. D18 and D19 come from the open simulator.

## References

<a id="ref-1"></a>[1] BLACKMORE, L. Autonomous Precision Landing of Space Rockets. In: *Frontiers of Engineering: Reports on Leading-Edge Engineering from the 2016 Symposium*. Washington: National Academies Press, 2017. <https://www.nap.edu/read/23659/chapter/10>

<a id="ref-2"></a>[2] AÇIKMEŞE, B.; PLOEN, S. R. Convex Programming Approach to Powered Descent Guidance for Mars Landing. *Journal of Guidance, Control, and Dynamics*, v. 30, n. 5, p. 1353–1366, 2007. <https://doi.org/10.2514/1.27553>

<a id="ref-3"></a>[3] BLACKMORE, L.; AÇIKMEŞE, B.; SCHARF, D. P. Minimum-Landing-Error Powered-Descent Guidance for Mars Landing Using Convex Optimization. *Journal of Guidance, Control, and Dynamics*, v. 33, n. 4, p. 1161–1171, 2010. <https://doi.org/10.2514/1.47202>

<a id="ref-4"></a>[4] AÇIKMEŞE, B.; CARSON, J. M.; BLACKMORE, L. Lossless Convexification of Nonconvex Control Bound and Pointing Constraints of the Soft Landing Optimal Control Problem. *IEEE Transactions on Control Systems Technology*, v. 21, n. 6, p. 2104–2113, 2013. <https://doi.org/10.1109/TCST.2012.2237346>

<a id="ref-5"></a>[5] GAUDET, B.; LINARES, R.; FURFARO, R. Deep reinforcement learning for six degree-of-freedom planetary landing. *Advances in Space Research*, v. 65, n. 7, p. 1723–1741, 2020. <https://doi.org/10.1016/j.asr.2019.12.030>

<a id="ref-6"></a>[6] TOBIN, J. et al. Domain randomization for transferring deep neural networks from simulation to the real world. In: *IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)*, 2017, p. 23–30. <https://doi.org/10.1109/IROS.2017.8202133>

<a id="ref-7"></a>[7] BENGIO, Y. et al. Curriculum learning. In: *Proceedings of the 26th Annual International Conference on Machine Learning (ICML)*, 2009, p. 41–48. <https://doi.org/10.1145/1553374.1553380>

<a id="ref-8"></a>[8] NARVEKAR, S. et al. Curriculum Learning for Reinforcement Learning Domains: A Framework and Survey. *Journal of Machine Learning Research*, v. 21, n. 181, p. 1–50, 2020. <https://jmlr.org/papers/v21/20-212.html>

<a id="ref-9"></a>[9] RUDIN, N. et al. Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning. arXiv:2109.11978, 2021. <https://arxiv.org/abs/2109.11978>

<a id="ref-10"></a>[10] SUCH, F. P. et al. Deep Neuroevolution: Genetic Algorithms Are a Competitive Alternative for Training Deep Neural Networks for Reinforcement Learning. arXiv:1712.06567, 2017. <https://arxiv.org/abs/1712.06567>

<a id="ref-11"></a>[11] HENDERSON, P. et al. Deep Reinforcement Learning That Matters. *Proceedings of the AAAI Conference on Artificial Intelligence*, v. 32, n. 1, 2018. <https://doi.org/10.1609/aaai.v32i1.11694>

<a id="ref-12"></a>[12] AGARWAL, R. et al. Deep Reinforcement Learning at the Edge of the Statistical Precipice. arXiv:2108.13264, 2021. <https://arxiv.org/abs/2108.13264>

<a id="ref-13"></a>[13] UHLENBECK, G. E.; ORNSTEIN, L. S. On the Theory of the Brownian Motion. *Physical Review*, v. 36, n. 5, p. 823–841, 1930. <https://doi.org/10.1103/PhysRev.36.823>

<a id="ref-14"></a>[14] LAM, S. K.; PITROU, A.; SEIBERT, S. Numba. In: *Proceedings of the Second Workshop on the LLVM Compiler Infrastructure in HPC*, 2015, p. 1–6. <https://doi.org/10.1145/2833157.2833162>

<a id="ref-15"></a>[15] TOWERS, M. et al. Gymnasium: A Standard Interface for Reinforcement Learning Environments. arXiv:2407.17032, 2024. <https://arxiv.org/abs/2407.17032>

<a id="ref-16"></a>[16] NG, A. Y.; HARADA, D.; RUSSELL, S. Policy Invariance Under Reward Transformations: Theory and Application to Reward Shaping. In: *International Conference on Machine Learning (ICML)*, 1999, p. 278–287. <https://mlanthology.org/icml/1999/ng1999icml-policy/>

<a id="ref-17"></a>[17] SCHULMAN, J. et al. Proximal Policy Optimization Algorithms. arXiv:1707.06347, 2017. <https://arxiv.org/abs/1707.06347>

<a id="ref-18"></a>[18] SCHULMAN, J. et al. High-Dimensional Continuous Control Using Generalized Advantage Estimation. arXiv:1506.02438, 2015. <https://arxiv.org/abs/1506.02438>

<a id="ref-19"></a>[19] KINGMA, D. P.; BA, J. Adam: A Method for Stochastic Optimization. arXiv:1412.6980, 2014. <https://arxiv.org/abs/1412.6980>

<a id="ref-20"></a>[20] RAFFIN, A. et al. Stable-Baselines3: Reliable Reinforcement Learning Implementations. *Journal of Machine Learning Research*, v. 22, n. 268, p. 1–8, 2021. <https://jmlr.org/papers/v22/20-1364.html>

<a id="ref-21"></a>[21] PASZKE, A. et al. PyTorch: An Imperative Style, High-Performance Deep Learning Library. arXiv:1912.01703, 2019. <https://arxiv.org/abs/1912.01703>

<a id="ref-22"></a>[22] HARRIS, C. R. et al. Array programming with NumPy. *Nature*, v. 585, n. 7825, p. 357–362, 2020. <https://doi.org/10.1038/s41586-020-2649-2>

<a id="ref-23"></a>[23] HANSEN, N.; OSTERMEIER, A. Completely Derandomized Self-Adaptation in Evolution Strategies. *Evolutionary Computation*, v. 9, n. 2, p. 159–195, 2001. <https://doi.org/10.1162/106365601750190398>

<a id="ref-24"></a>[24] WILSON, E. B. Probable Inference, the Law of Succession, and Statistical Inference. *Journal of the American Statistical Association*, v. 22, n. 158, p. 209–212, 1927. <https://doi.org/10.1080/01621459.1927.10502953>

<a id="ref-25"></a>[25] BROWN, L. D.; CAI, T. T.; DASGUPTA, A. Interval Estimation for a Binomial Proportion. *Statistical Science*, v. 16, n. 2, p. 101–133, 2001. <https://doi.org/10.1214/ss/1009213286>

<a id="ref-26"></a>[26] NEWCOMBE, R. G. Interval estimation for the difference between independent proportions: comparison of eleven methods. *Statistics in Medicine*, v. 17, n. 8, p. 873–890, 1998. [doi:10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I](https://doi.org/10.1002/%28SICI%291097-0258%2819980430%2917%3A8%3C873%3A%3AAID-SIM779%3E3.0.CO%3B2-I)

<a id="ref-27"></a>[27] STUDENT. The Probable Error of a Mean. *Biometrika*, v. 6, n. 1, p. 1–25, 1908. <https://doi.org/10.1093/biomet/6.1.1>

<a id="ref-28"></a>[28] WELCH, B. L. The Generalization of 'Student's' Problem when Several Different Population Variances are Involved. *Biometrika*, v. 34, p. 28–35, 1947. <https://doi.org/10.1093/biomet/34.1-2.28>

<a id="ref-29"></a>[29] YU, T. et al. Gradient Surgery for Multi-Task Learning. arXiv:2001.06782, 2020. <https://arxiv.org/abs/2001.06782>

<a id="ref-30"></a>[30] SUTTON, R. S.; BARTO, A. G. *Reinforcement Learning: An Introduction*. 2. ed. Cambridge: MIT Press, 2018. <https://mitpressbookstore.mit.edu/book/9780262039246>

<a id="ref-31"></a>[31] SPACEX. *Falcon User's Guide*. 2025. <https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf>

<a id="ref-32"></a>[32] HAIRER, E.; NØRSETT, S. P.; WANNER, G. *Solving Ordinary Differential Equations I: Nonstiff Problems*. 2. ed. Berlin: Springer, 1993. <https://doi.org/10.1007/978-3-540-78862-1>

<a id="ref-33"></a>[33] NOAA; NASA; USAF. *U.S. Standard Atmosphere, 1976*. NASA-TM-X-74335, 1976. <https://ntrs.nasa.gov/citations/19770009539>

<a id="ref-34"></a>[34] STULL, R. B. (ed.). *An Introduction to Boundary Layer Meteorology*. Dordrecht: Springer, 1988. <https://doi.org/10.1007/978-94-009-3027-8>

<a id="ref-35"></a>[35] PARDO, F. et al. Time Limits in Reinforcement Learning. In: *Proceedings of the 35th International Conference on Machine Learning (ICML)*, PMLR, v. 80, p. 4045–4054, 2018. <https://proceedings.mlr.press/v80/pardo18a.html>

<a id="ref-36"></a>[36] ÅSTRÖM, K. J.; MURRAY, R. M. *Feedback Systems: An Introduction for Scientists and Engineers*. Princeton: Princeton University Press, 2008. <https://www.degruyterbrill.com/document/doi/10.1515/9781400828739/html>

<a id="ref-37"></a>[37] CAWLEY, G. C.; TALBOT, N. L. C. On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. *Journal of Machine Learning Research*, v. 11, p. 2079–2107, 2010. <https://www.jmlr.org/papers/v11/cawley10a.html>

<a id="ref-38"></a>[38] McNEMAR, Q. Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika*, v. 12, n. 2, p. 153–157, 1947. <https://doi.org/10.1007/BF02295996>

<a id="ref-39"></a>[39] HOLM, S. A Simple Sequentially Rejective Multiple Test Procedure. *Scandinavian Journal of Statistics*, v. 6, n. 2, p. 65–70, 1979. <https://www.jstor.org/stable/4615733>

<a id="ref-40"></a>[40] NOSEK, B. A. et al. The preregistration revolution. *Proceedings of the National Academy of Sciences*, v. 115, n. 11, p. 2600–2606, 2018. <https://doi.org/10.1073/pnas.1708274114>

<a id="ref-41"></a>[41] HOEFFDING, W. On the Distribution of the Number of Successes in Independent Trials. *The Annals of Mathematical Statistics*, v. 27, n. 3, p. 713–721, 1956. <https://doi.org/10.1214/aoms/1177728178>
