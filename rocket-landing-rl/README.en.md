# Multitask reinforcement learning for rocket landing in simulation: a comparison with classical control

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandopmarciano/) · December 26, 2026 · project version 0.18.0

**[Browser game](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)** · **[Open simulator](simulador/README.en.md)** · **[Data](#dados)**

> Technical report, not peer reviewed. Citations: **[n]**, bibliography; **[D]**, [data files](#dados); **S**, [simulator code](simulador/README.en.md). Every measurement is given as estimate ± margin of the 95% CI (section 3.7).

## Abstract

**Background.** Powered rocket landing is usually solved by optimization with a model of the vehicle. 

**Objective.** To evaluate a small neural network, trained without a graphics card in a simulator with simplified physics, against a classical controller tuned for the same tasks.

**Method.** A 20,490-parameter policy was trained with PPO on 23 simultaneous scenarios (PPO-MT23), in three independent trainings, and evaluated on 12 challenges with 10,000 flights each, on seeds used neither for training nor for selection. 

**Results.** The selected model, PPO-MT23-s1, reached a success rate of 99.72% ± 0.03%, and the CC-P controller, 99.93% ± 0.02%. Across three trainings and three controller tunings, the mean difference was −0.40 ± 0.69 pp, not significant. On three disturbance challenges, absent from training, PPO-MT23-s1 reached 34.55% ± 0.54%; PPO-MT26b-sel, trained with them, 91.42% ± 0.32%; and the CC-X controller, 98.19% ± 0.16%. **Conclusion.** The learned policy performs close to the classical controller under training conditions, but does not exceed its success rate and degrades under untrained disturbances.

**Keywords:** reinforcement learning; PPO; multitask; rocket landing; classical control; statistical evaluation.

![Method: training, selection and evaluation](figuras/metodo_en.png)

**Figure 1.** Method. (a) Training: the policy receives 20 variables from the simulator and chooses the action; the reward feeds PPO, which updates the weights (sections 3.1 to 3.5). The weight of each scenario depends on its recent success rate, p. (b) Selection and evaluation of PPO-MT23-s1 and CC-P, with the same seed ranges for both methods (sections 3.6 and 3.7). PPO-MT26b-sel and CC-X follow a similar flow, on the three disturbance challenges.

## 1. Introduction

Landing a rocket on its own engine is a control problem with scarce fuel, bounded thrust and a single attempt [[1]](#ref-1). The reference solution is guidance by convex optimization, which computes the trajectory from a model of the vehicle [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4). In deep reinforcement learning [[30]](#ref-30), the policy is obtained by trial in simulation, an approach already applied to planetary landing with six degrees of freedom [[5]](#ref-5).

This work studies a simplified version of the problem, in a game simulator inspired by the first stage of Falcon 9 [[31]](#ref-31). The vehicle parameters are game values, not estimates of the real rocket. Three questions are investigated:

1. **Q1.** Does a single small network learn distinct tasks (landing, target interception and missions)?
2. **Q2.** Does it outperform a classical controller tuned for the same tasks?
3. **Q3.** How does performance change under disturbances absent from training?

**Contributions.** (i) Evaluation with 10,000 flights per challenge, three independent trainings and a 95% CI on every measurement; (ii) comparison with classical controllers from the same initial conditions; (iii) a record of negative results, judged by criteria set before each test; (iv) an [open simulator](simulador/README.en.md) with the evaluated models.

## 2. Related work

**Landing guidance.** Açıkmeşe and Ploen formulated powered descent on Mars as convex programming [[2]](#ref-2). The approach was extended to minimize landing error [[3]](#ref-3) and to handle non-convex engine and pointing limits without loss [[4]](#ref-4). The classical controller in this work solves no optimization in flight; the comparison in section 4 does not extend to those methods.

**Reinforcement learning for landing.** Gaudet, Linares and Furfaro trained a policy for planetary landing with six degrees of freedom [[5]](#ref-5). Here the flight uses three, and the tasks include airborne targets and missions.

**Training on many scenarios.** Changing the simulator at every flight is the idea of domain randomization, proposed to take networks from simulation to the real world [[6]](#ref-6). Choosing the order or frequency of tasks is curriculum learning [[7]](#ref-7), [[8]](#ref-8). Simulating many agents in parallel cuts training from hours to minutes [[9]](#ref-9). This work combines the three techniques, without evaluating transfer to a real vehicle.

**Neuroevolution.** Genetic algorithms can train deep networks on reinforcement tasks [[10]](#ref-10). Four of the baseline models in this work were obtained this way.

**Evaluation.** Reinforcement learning results vary a lot with the seed and with implementation details [[11]](#ref-11), and few repetitions call for intervals, in addition to means [[12]](#ref-12). The protocol in section 3.7 follows these recommendations.

## 3. Method

### 3.1 Simulator

The state is integrated with a fourth-order Runge-Kutta method [[32]](#ref-32) every 0.02 s. The original equations have six degrees of freedom and the game uses three: horizontal position, height and one rotation. The rocket is 42.6 m tall, with 2 t of dry mass and up to 18 t of fuel. The engine throttles from 40% to 100% of its force, or is off, and burns mass. There is drag and lift, with air density falling exponentially with height from the standard sea-level value [[33]](#ref-33), a mean wind with a logarithmic profile [[34]](#ref-34) and gusts from an Ornstein-Uhlenbeck process [[13]](#ref-13). All constants are in the code [S: [fisica.py](simulador/foguete/fisica.py)].

For training, the same game was compiled with Numba [[14]](#ref-14) and runs 1,024 rockets in parallel. On a single core, it does 1310 ± 72 times more steps per second than the original environment (mean of 10 repetitions) [[D23]](#dados). In the original environment, with a Gymnasium interface [[15]](#ref-15), PPO-MT23-s1 completed 99.58% ± 0.80% of 720 flights [[D9]](#dados), consistent with Table 3.

### 3.2 Tasks and success criterion

Table 1 lists the 12 standard challenges and the three disturbance challenges. Initial conditions are drawn within the given ranges.

**Table 1.** Initial conditions by challenge. \* Combination absent from PPO-MT23 training. Source: [S: [desafios.py](simulador/foguete/desafios.py)].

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
| Rough sea | 240–300 | 8–20 | 0 | 75–100 | deck ±3–4 m, every 4–5 s |
| Moving target | 60–120 | −5–5 | 0 | 70–100 | circle of 60–80 m, lap in 10–14 s |
| Failing engine | 150–350 | 12–35 | 0–3 + 0–1 | 70–100 | cuts of 0.3–0.5 s, every 3–5 s |

A **landing** counts when legs or engine touch the barge at less than 5 m/s vertically and 8 m/s in total, with less than 10° of tilt and 15°/s of rotation, at least 5 m from the edge. A **target** counts when any part of the rocket comes within 8 m of its center. A **mission** requires every target, in order, and the landing. Any other ending is a failure, including running out of time [S: [voo.py](simulador/foguete/voo.py)].

### 3.3 Network, observation and action

The policy is a network with two hidden layers of 128 tanh units: 20 → 128 → 128 → 10, with 20,490 parameters. The critic has the same size (19,329 parameters) and exists only in training. The 20 inputs are distances to the goal at two scales, velocities at two scales, sine and cosine of the tilt, rotation, weight-to-thrust ratio, current throttle, type of goal, position of the next goal and a clock of time without descending. The clock only runs early in training (section 3.5). In selection, in the test and in the game it is always zero, so the network flies on 19 useful inputs. Distances go through an inverse hyperbolic sine, which separates small values well without clipping large ones. The 10 outputs choose one of five throttle levels and one of five rotation levels. The network decides 10 times per second and, in the test, always uses the most likely action [S: [pilotos.py](simulador/foguete/pilotos.py)].

### 3.4 Reward

The reward combines a potential term, small costs per decision and a value at the end of the flight. The potential term follows Ng, Harada and Russell, who proved that this form does not change the optimal policy [[16]](#ref-16). In missions this guarantee is partial, as described at the end of the section:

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

**Limit of the guarantee.** When the network hits an intermediate target, that target's potential is closed at zero, and the next goal's starts counting from its own value. At that step, the formula above loses the term $`\gamma\,\Phi(s_{t+1})`$. Since $`\Phi`$ is negative, this amounts to an extra prize per target, larger the farther away the next goal is. So in missions there is no guarantee that the optimal policy is the same as without the potential. This effect was not measured.

### 3.5 Training

The algorithm is PPO [[17]](#ref-17) with generalized advantage estimation [[18]](#ref-18) and the Adam optimizer [[19]](#ref-19), in the Stable-Baselines3 implementation [[20]](#ref-20) on PyTorch [[21]](#ref-21) and NumPy [[22]](#ref-22).

| Hyperparameter | Value | Hyperparameter | Value |
|---|---|---|---|
| Decisions per training | 40 million | Discount γ | 0.998 (0.9995 in PPO-MT26b) |
| Parallel rockets | 1,024 | GAE λ | 0.95 |
| Decisions per rollout | 64 per rocket | PPO clip | 0.2 |
| Epochs per rollout | 4 | Target KL | 0.03 |
| Minibatch | 4,096 | Entropy | 0.01 → 0.0005 |
| Learning rate | 5·10⁻⁴, linear decay | Maximum gradient norm | 0.5 |

A discount of 0.998 gives a horizon of $`1/(1-\gamma)`$ = 500 decisions [[30]](#ref-30), or 50 s. PPO-MT23 training combines 23 scenarios; PPO-MT26a and PPO-MT26b, 26. Every five rollouts, the weight of each becomes $`0.25 + 4p(1-p)`$, with $`p`$ its recent success rate: scenarios being learned get more flights, and none is abandoned. During the first 30% of training, 3 s without descending ends a landing flight, which keeps the network from learning only to hover. On a Ryzen 5 5600G processor, without a graphics card, the three PPO-MT23 trainings took 51.6 ± 8.5 minutes, and the six with 26 scenarios, 29.2 ± 2.1 minutes [[D4]](#dados). The cause of this difference was not investigated.

### 3.6 Evaluated models

Table 2 defines the identifier of each model, used throughout the text, tables, figures and videos. The suffix *-s0*, *-s1* or *-s2* denotes the training run; without a suffix, the identifier denotes the method, with its three trainings.

**Table 2.** Model identification.

| Identifier | Method | Training or tuning | Use |
|---|---|---|---|
| **PPO-MT23** | Multitask PPO, γ = 0.998 | 23 scenarios, 3 trainings | Main method |
| **PPO-MT23-s1** | Same | Training s1, the best selection score | 12 standard challenges |
| **PPO-MT26a** | Multitask PPO, γ = 0.998 | 26 scenarios (23 + 3 with disturbance), 3 trainings | Comparison |
| **PPO-MT26b** | Multitask PPO, γ = 0.9995 | The same 26 scenarios, 3 trainings | Comparison |
| **PPO-MT26b-sel** | Same | Training s1, at 27.5 million decisions; selected among 138 networks | 3 disturbance challenges |
| **CC-0** | Classical control | Initial gains, from a single preliminary tuning | Comparison |
| **CC-P** | Classical control | Tuned for success rate | Main comparison |
| **CC-T** | Classical control | Tuned for success rate and flight time | Comparison |
| **CC-X** | Classical control | Tuned on the 3 disturbance challenges | Main comparison |
| **GA-L1** | Genetic algorithm | Landing with approach | Baseline |
| **GA-L2** | Genetic algorithm | Landing from random initial positions | Baseline |
| **GA-T1** | Genetic algorithm | Interception of one target | Baseline |
| **GA-M1** | Genetic algorithm | One-target mission | Baseline |
| **PPO-T1** | Single-task PPO | Interception of one target | Baseline |
| **PPO-M3** | Single-task PPO | Three-target mission | Baseline |

**Classical control (CC).** Computes the maximum speed that still allows braking, $`v=\sqrt{2ad}`$, converts the speed error into thrust and orients the rocket with a proportional-derivative controller [[36]](#ref-36). It uses the same 20 variables, the same 25 actions and the same decision rate as the network. Its 38 gains were tuned with CMA-ES [[23]](#ref-23) on training flights. CC-P, CC-T and CC-X combine the best landing and interception gains of three independent tunings.

**Baseline models.** Six models from an earlier version of the project, each trained once for one type of task. For each challenge the best of them is reported, chosen on the test itself, which favors them [[37]](#ref-37).

### 3.7 Evaluation

**Seeds.** Three disjoint ranges: training (below 1,000,000), selection (1,000,000 to 1,999,999) and test (2,000,000 and above). In selection, PPO-MT23-s0, -s1 and -s2 scored 99.07% ± 0.17%, 99.29% ± 0.15% and 99.23% ± 0.16% [[D3]](#dados).

**Notation.** Every measurement is given as **estimate ± margin of the 95% CI**. When the interval is asymmetric, the margin is the larger distance between the estimate and its limits; the sum may therefore exceed the maximum of the scale. Differences are given in percentage points (pp) and considered not significant when the 95% CI includes zero.

**Intervals.** For a model, the margin reflects flight-to-flight variation: Wilson's interval [[24]](#ref-24), with better coverage for rates near the maximum [[25]](#ref-25), and Newcombe's method for differences [[26]](#ref-26). For a method, the margin reflects variation across its three trainings or tunings: Student's t interval [[27]](#ref-27) and Welch's method for differences [[28]](#ref-28). When the three trainings coincide, the Wilson interval of the pooled flights is used.

**Flight time.** Plain average over the challenges, computed on completed flights.

**Duel.** Two models start from the same initial condition. The one that completes the challenge wins; if both complete it, the faster one. Differences under 0.1 s are ties.

**Adoption criteria.** Each change of method was judged by a criterion set before the measurement, on the test seeds (section 6).

## 4. Results

### 4.1 Success rate on the 12 challenges

**Table 3.** Success rate by challenge. n = 10,000 flights per challenge and model (2,000 for baseline models). Δ: PPO-MT23-s1 − CC-P. \* Combination of conditions absent from PPO-MT23 training. † Challenge absent from the training of the baseline models. Data: [[D1]](#dados), [[D2]](#dados), [[D5]](#dados), [[D7]](#dados).

| Challenge | Best baseline | CC-P | PPO-MT23-s1 | Δ (pp) | PPO-MT23, 3 trainings |
|---|---|---|---|---|---|
| Classic landing | 59.80% ± 2.17% (GA-L1) | 100.00% ± 0.04% | 100.00% ± 0.04% | 0.00 ± 0.04 | 100.00% ± 0.01% |
| Fast approach | 76.50% ± 1.91% (GA-L1) | 100.00% ± 0.04% | 100.00% ± 0.04% | 0.00 ± 0.04 | 100.00% ± 0.01% |
| Low and far | 82.95% ± 1.71% (GA-L2) | 100.00% ± 0.04% | 99.40% ± 0.17% | −0.60 ± 0.17 | 99.68% ± 0.62% |
| Storm \* † | 76.05% ± 1.92% (GA-L1) | 100.00% ± 0.04% | 100.00% ± 0.04% | 0.00 ± 0.04 | 100.00% ± 0.01% |
| Upside down † | 13.30% ± 1.56% (GA-L2) | 99.67% ± 0.13% | 99.20% ± 0.19% | −0.47 ± 0.22 | 98.97% ± 0.68% |
| Drifting barge † | 20.15% ± 1.81% (GA-L2) | 100.00% ± 0.04% | 100.00% ± 0.04% | 0.00 ± 0.04 | 100.00% ± 0.01% |
| Almost out of fuel † | 0.00% ± 0.19% | 99.98% ± 0.05% | 99.84% ± 0.10% | −0.14 ± 0.10 | 99.94% ± 0.22% |
| Target hunt | 86.55% ± 1.57% (GA-T1) | 100.00% ± 0.04% | 100.00% ± 0.04% | 0.00 ± 0.04 | 100.00% ± 0.01% |
| 3-target mission | 0.55% ± 0.43% (GA-M1) | 100.00% ± 0.04% | 100.00% ± 0.04% | 0.00 ± 0.04 | 99.66% ± 0.90% |
| 10-target marathon \* † | 0.00% ± 0.19% | 100.00% ± 0.04% | 99.96% ± 0.06% | −0.04 ± 0.06 | 98.67% ± 4.62% |
| Mission impossible \* † | 0.00% ± 0.19% | 100.00% ± 0.04% | 99.81% ± 0.11% | −0.19 ± 0.11 | 99.25% ± 1.68% |
| Chaos † | 21.25% ± 1.85% (GA-L2) | 99.55% ± 0.15% | 98.45% ± 0.26% | −1.10 ± 0.28 | 97.74% ± 1.54% |
| **Mean** | 36.43% ± 0.61% | 99.93% ± 0.02% | 99.72% ± 0.03% | −0.21 ± 0.03 | 99.49% ± 0.68% |

![Success rate by challenge](figuras/sucesso_en.png)

**Figure 2.** Success rate by challenge: PPO-MT23-s1, CC-P and the best baseline model. Bars: 95% CI. Data: [[D1]](#dados), [[D5]](#dados), [[D7]](#dados).

PPO-MT23-s1 reached 99.72% ± 0.03% on average [[D1]](#dados). The difference from CC-P is not significant on seven challenges and favors CC-P on the other five; the largest is on Chaos, −1.10 ± 0.28 pp (Figure 3a).

![Success rate difference between PPO and classical control](figuras/diferenca_en.png)

**Figure 3.** Success rate difference: (a) PPO-MT23-s1 − CC-P on the 12 challenges; (b) PPO-MT26b-sel − CC-X on the disturbance challenges. Negative values favor classical control. Bars: 95% CI. Data: [[D1]](#dados), [[D5]](#dados), [[D10]](#dados), [[D11]](#dados).

**Variation across trainings.** The mean of the three trainings was 99.49% ± 0.68% [[D2]](#dados). The largest variation was on the 10-target marathon, where the weakest training reached 96.54% ± 0.38%.

![Success rate during PPO-MT23 training](figuras/treinamento_en.png)

**Figure 4.** Success rate during PPO-MT23 training, on 14 evaluation scenarios with 200 flights each. Band: 95% CI of the mean of three trainings. Data: [[D4]](#dados).

**Combinations absent from training.** On the three challenges marked \*, the mean of the three trainings was 100.00% ± 0.01% (Storm), 98.67% ± 4.62% (10-target marathon) and 99.25% ± 1.68% (Mission impossible) [[D2]](#dados). These are new combinations of trained conditions, in the same simulator.

**Baseline models.** The best on each challenge reached 36.43% ± 0.61% on average [[D7]](#dados), but seven of the 12 challenges were not part of their training. On the remaining five, with constant fuel mass, as in the original training for four of them, the comparison is 66.18% ± 1.32% against 99.98% ± 0.02% for PPO-MT23-s1 [[D8]](#dados). Since algorithm, observation, decision rate and reward changed together, the gain cannot be attributed to a single factor.

### 4.2 Flight time and duels

**Table 4.** PPO-MT23-s1 and classical controllers, average of the 12 challenges. Δ: PPO-MT23-s1 − controller. Data: [[D1]](#dados), [[D5]](#dados), [[D6]](#dados).

| Model | Success rate | Flight time | Δ (pp) | PPO wins | PPO loses | Tie |
|---|---|---|---|---|---|---|
| PPO-MT23-s1 | 99.72% ± 0.03% | 24.41 ± 0.03 s | – | – | – | – |
| CC-P | 99.93% ± 0.02% | 27.35 ± 0.03 s | −0.21 ± 0.03 | 81.98% ± 0.22% | 15.23% ± 0.20% | 2.79% ± 0.09% |
| CC-T | 99.78% ± 0.03% | 23.56 ± 0.02 s | −0.06 ± 0.04 | 27.65% ± 0.25% | 68.71% ± 0.26% | 3.64% ± 0.11% |
| CC-0 | 99.79% ± 0.03% | 30.56 ± 0.03 s | −0.07 ± 0.04 | 95.51% ± 0.12% | 3.86% ± 0.11% | 0.63% ± 0.05% |

PPO-MT23-s1 has a shorter flight time than CC-P and CC-0 and wins most duels against both. CC-T outperforms PPO-MT23-s1 in success rate and in time.

### 4.3 Disturbance challenges

The three challenges repeat the initial conditions of Fast approach, Target hunt and Classic landing, with one disturbance each (Table 1). Their intensity was chosen on training flights to tell the models apart; the size of the drop of PPO-MT23-s1 therefore depends on that choice.

**Table 5.** Success rate on the disturbance challenges. n = 10,000 flights per challenge and model. Differences in pp. Data: [[D10]](#dados), [[D11]](#dados).

| Model | Rough sea | Moving target | Failing engine | Mean |
|---|---|---|---|---|
| PPO-MT26b-sel | 99.39% ± 0.17% | 90.80% ± 0.58% | 84.06% ± 0.73% | 91.42% ± 0.32% |
| PPO-MT23-s1 | 49.67% ± 0.98% | 43.05% ± 0.97% | 10.93% ± 0.63% | 34.55% ± 0.54% |
| CC-X | 100.00% ± 0.04% | 95.18% ± 0.44% | 99.38% ± 0.17% | 98.19% ± 0.16% |
| CC-0 | 94.95% ± 0.45% | 49.09% ± 0.98% | 90.19% ± 0.60% | 78.08% ± 0.47% |
| CC-P | 86.09% ± 0.69% | 90.41% ± 0.59% | 5.55% ± 0.47% | 60.68% ± 0.55% |
| CC-T | 17.58% ± 0.76% | 90.41% ± 0.59% | 2.25% ± 0.31% | 36.75% ± 0.55% |
| PPO-MT26b-sel − PPO-MT23-s1 | +49.72 ± 1.00 | +47.75 ± 1.13 | +73.13 ± 0.96 | +56.87 ± 0.63 |
| PPO-MT26b-sel − CC-X | −0.61 ± 0.17 | −4.38 ± 0.71 | −15.32 ± 0.74 | −6.77 ± 0.35 |

PPO-MT23-s1 reached 34.55% ± 0.54%. The probable cause is a small braking reserve: at the most demanding instant of Classic landing, it uses a fraction of 0.757 ± 0.002 of the available deceleration, against 0.238 ± 0.007 for CC-X (mean of 1,000 landings) [[D15]](#dados).

PPO-MT26b-sel outperforms PPO-MT23-s1 on the three challenges and stays below CC-X on all of them, with the largest difference on Failing engine. In the duels over the three challenges, it beats CC-X in 72.11% ± 0.51% of the cases, by finishing sooner [[D12]](#dados). On Failing engine, 0.42% ± 0.15% of the initial conditions were completed by no model [[D13]](#dados).

### 4.4 Training a single network for the 15 challenges

Three configurations were tested to replace the two networks with one. The criterion required, among other items, a loss of at most 1 pp on the 12 challenges, with the whole 95% CI above that limit. For the last two, it also required a mean flight time below 30.6 s, that of CC-0.

**Table 6.** Single-network configurations, three trainings each, evaluated at the end of training. Δ: difference from PPO-MT23. Data: [[D2]](#dados), [[D16]](#dados).

| Configuration | 12 challenges | Δ (pp) | Flight time | 3 with disturbance | Criterion not met |
|---|---|---|---|---|---|
| PPO-MT26a | 98.74% ± 0.51% | −0.75 ± 0.63 | 33.0 ± 7.6 s | 87.76% ± 3.86% | Loss |
| PPO-MT26b | 97.79% ± 4.97% | −1.70 ± 5.02 | 32.9 ± 6.5 s | 88.12% ± 2.86% | Loss and time |
| PPO-MT26b, sampled action | 99.29% ± 0.81% | −0.20 ± 0.78 | 30.8 ± 4.6 s | 88.91% ± 2.05% | Time |

No configuration met the criterion. The time criterion uses the mean, and the intervals include 30.6 s. Two networks were therefore adopted: PPO-MT23-s1 on the 12 standard challenges and PPO-MT26b-sel on the three with disturbance. The latter was selected among 138 networks saved along the six trainings with 26 scenarios, in two rounds of selection flights [[D17]](#dados). On the 12 standard challenges it reaches 93.82% ± 0.14% [[D14]](#dados). The network is chosen by the name of the challenge, since none of the 20 input variables carries it.

### 4.5 Variation across models of the same method

Tables 3 to 5 evaluate individual models, and their margin reflects flight-to-flight variation. Here, the margin reflects the variation across three independently obtained models per method, all evaluated from the same 10,000 initial conditions per challenge.

**Table 7.** Average of the 12 challenges, three models per method. Δ: PPO-MT23 − controller. Data: [[D2]](#dados), [[D20]](#dados).

| Method | Success rate | Flight time | Δ (pp) |
|---|---|---|---|
| PPO-MT23 | 99.49% ± 0.68% | 24.1 ± 0.9 s | – |
| CC-P | 99.89% ± 0.11% | 29.4 ± 1.3 s | −0.40 ± 0.69 |
| CC-T | 99.73% ± 0.13% | 23.99 ± 0.03 s | −0.24 ± 0.69 |

Between methods, the differences are not significant. CC-0 is absent because it has a single tuning.

**Table 8.** Disturbance challenges, three models per method. For PPO-MT26a and PPO-MT26b, the network with the best selection score of each training is used. Δ: method − CC-X. Data: [[D10]](#dados), [[D20]](#dados), [[D22]](#dados).

| Method | Rough sea | Moving target | Failing engine | Mean | Δ (pp) |
|---|---|---|---|---|---|
| PPO-MT26b | 99.41% ± 2.26% | 84.12% ± 9.50% | 87.11% ± 11.60% | 90.21% ± 1.28% | −7.72 ± 1.36 |
| PPO-MT26a | 99.96% ± 0.17% | 80.23% ± 13.92% | 89.73% ± 15.19% | 89.97% ± 2.46% | −7.96 ± 2.50 |
| PPO-MT23 | 43.70% ± 16.86% | 42.39% ± 32.54% | 9.86% ± 11.12% | 31.98% ± 6.57% | −65.95 ± 6.59 |
| CC-X | 99.95% ± 0.13% | 94.51% ± 1.46% | 99.34% ± 0.15% | 97.93% ± 0.46% | – |

The advantage of CC-X is significant against all three methods. PPO-MT26b-sel, with 91.42% ± 0.32%, is above the mean of PPO-MT26b, which is consistent with selection bias among 138 networks [[37]](#ref-37).

**Table 9.** Duels of PPO-MT23 (three trainings) against the controllers on the 12 challenges. Data: [[D21]](#dados).

| Controller | PPO wins | PPO loses | Tie |
|---|---|---|---|
| CC-P | 81.33% ± 13.49% | 16.12% ± 12.56% | 2.55% ± 1.13% |
| CC-T | 30.94% ± 17.92% | 65.62% ± 18.67% | 3.44% ± 1.07% |
| CC-0 | 93.57% ± 5.09% | 5.61% ± 4.57% | 0.83% ± 0.51% |

The baseline models were trained once; for them, only flight-to-flight variation is available.

### 4.6 Verification in the open simulator

The published simulator is a reimplementation without Numba, restricted to the three degrees of freedom in use. In 258 verification flights over the 15 challenges, each flight ends with the same outcome and at the same step as in the original project [S: [test_simulador.py](simulador/testes/test_simulador.py)]. In 10,000 additional Failing engine flights, on unused seeds, PPO-MT26b-sel reached 83.94% ± 0.73% [[D18]](#dados), consistent with Table 5. Command: `python testes/medir_ia.py motor 10000 --original`.

The published game differs from the test conditions of this paper; the `--original` option restores the conditions of Table 1:

- initial position drawn from a larger area;
- target challenges end only after landing;
- Chaos, 3-target mission and 10-target marathon removed, and Mission impossible renamed 5 targets + landing.

Under the game's rules, with 2,000 flights per challenge, PPO-MT23-s1 reaches 96.50% ± 0.90% on Almost out of fuel, and PPO-MT26b-sel, 80.00% ± 1.81% on Failing engine [[D19]](#dados).

### 4.7 Demonstrations

Example flights, which do not represent averages. Videos 1 to 6 play at 2x. On-screen text is in Portuguese.

![Classic landing: GA-L1 (left) and PPO-MT23-s1 (right), on the first three test seeds](assets/comparacao.gif)

**Video 1.** Classic landing: GA-L1 (left) and PPO-MT23-s1 (right), on the first three test seeds.

![Disturbance challenges: CC-X (left) and PPO-MT26b-sel (right), on the first test seed of each challenge](assets/novos.gif)

**Video 2.** Disturbance challenges: CC-X (left) and PPO-MT26b-sel (right), on the first test seed of each challenge.

![Mission impossible: five targets and landing, with a storm and a moving barge (PPO-MT23-s1)](assets/impossivel.gif)

**Video 3.** Mission impossible: five targets and landing, with a storm and a moving barge (PPO-MT23-s1).

![Storm, Upside down, Low and far and Almost out of fuel (PPO-MT23-s1)](assets/desafios.gif)

**Video 4.** Storm, Upside down, Low and far and Almost out of fuel (PPO-MT23-s1).

![PPO-MT23-s1 after 1, 2 and 3 minutes of training and at the end, from the same initial condition](assets/evolucao.gif)

**Video 5.** PPO-MT23-s1 after 1, 2 and 3 minutes of training and at the end, from the same initial condition.

![Failure of PPO-MT23-s1 on Chaos: exit from the flight area](assets/falha.gif)

**Video 6.** Failure of PPO-MT23-s1 on Chaos: exit from the flight area.

![Open simulator, at real speed: challenge selection and a Failing engine duel](assets/simulador.gif)

**Video 7.** Open simulator, at real speed: challenge selection and a Failing engine duel. The player (P1) is a test autopilot; the duel was chosen among those it won.

## 5. Discussion

**Q1: distinct tasks.** A single 20,490-parameter network completed landings, interceptions and missions, with similar results in three independent trainings.

**Q2: comparison with classical control.** PPO-MT23-s1 is 0.21 ± 0.03 pp below CC-P. Between methods, the difference is not significant (Table 7). Classical control required separate laws for landing and interception, corrected by hand; the network required defining a reward and a set of scenarios. The design effort of the two approaches was not measured.

**Q3: disturbances absent from training.** With engine failures, the success rate of PPO-MT23-s1 drops from 100.00% ± 0.04% to 10.93% ± 0.63%. The proposed interpretation is that the reward favors fast flights and does not pay for braking reserve. CC-P and CC-T, tuned on the same scenarios, show a similar drop on Failing engine, which suggests an effect of the optimization objective rather than of the network.

**Single network.** One hypothesis for the result of section 4.4 is conflict between tasks, known in multitask learning [[29]](#ref-29): some challenges favor speed and others, caution. Methods that address this conflict were not tested.

## 6. Limitations

**Internal validity**

- **Number of models.** With three models per method, the intervals are wide and small differences cannot be detected [[12]](#ref-12).
- **Selection bias.** The result of PPO-MT26b-sel describes that network, not the expected performance of a new training [[37]](#ref-37) (Table 8).
- **Test reuse.** The same test seeds evaluated the configurations of Table 6 and PPO-MT26b-sel. No network was selected with them, but design decisions took those results into account.
- **No public preregistration.** The criteria were recorded before each measurement in a private repository [[40]](#ref-40).
- **Hyperparameters.** Set in short tests, with one training each, without a systematic search or a full ablation study.

**Statistical validity**

- **Paired samples.** The models use the same initial conditions, but the interval of the difference treats them as independent [[38]](#ref-38). When outcomes are positively correlated, the margin is conservative.
- **Multiple comparisons.** There is no correction for the 15 challenges [[39]](#ref-39); the conclusions rest on the averages.
- **Average over challenges.** The interval treats the flights as a single sample, which is conservative when the rates differ [[41]](#ref-41).

**External validity**

- **Simulation.** Simplified physics, planar flight and noise-free observation. The results do not extend to a real vehicle.
- **Observation noise.** It was evaluated as an additional criterion for the last two configurations of Table 6; the last one did not meet it. Those results are not part of this paper, and no robustness to noise is claimed.
- **Comparison method.** There was no comparison with guidance by convex optimization [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4).
- **Game difficulty.** The levels of the open simulator were assigned by the author, without user testing.
- **Reproducibility.** Networks, simulator and data are public; the training code is not.

## 7. Conclusion

PPO-MT23-s1, trained in about an hour without a graphics card, reached a success rate of 99.72% ± 0.03% on 12 simulated challenges, against 99.93% ± 0.02% for CC-P. Taking the variation across models into account, the difference between the methods is −0.40 ± 0.69 pp, not significant. In duels, PPO-MT23-s1 beats CC-P in 81.98% ± 0.22% of the cases, owing to its shorter flight time. Under disturbances absent from training, its performance drops to 34.55% ± 0.54%, and a second network, trained with them, still stays below the tuned classical controller.

**Future work:** give the network the challenge, to return to a single policy; increase the number of trainings per method; compare with guidance by convex optimization; and assess difficulty with users.

## Data and code availability

- **Data:** every file cited with a D code is in [dados/](dados/). The program [conferir.py](conferir.py) recomputes and checks every measurement on this page and on the simulator's, and rejects percentages without a margin of error. The program [figuras.py](figuras.py) generates Figures 1 to 4.
- **Simulator and networks:** [open source](simulador/README.en.md), MIT license, also [in the browser](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/).
- **Training code:** private repository, available from the author on request.

## How to cite

MARCIANO, F. *Multitask reinforcement learning for rocket landing in simulation: a comparison with classical control*. Technical report, 2026. <https://github.com/fernandopmarciano/Portfolio/tree/main/rocket-landing-rl>

## Statements

**Use of generative AI.** The code, the analyses and this text were made with the assistance of Claude, by Anthropic. The author set the objectives and criteria and answers for the content. **Funding:** none. **Conflict of interest:** the author is also the developer of the system evaluated. **Human participants:** none.

<a id="dados"></a>
## Data

| Code | Content | Files |
|---|---|---|
| D1 | PPO-MT23-s1 on the 12 challenges, 10,000 flights each | [piloto_desafios.json](dados/piloto_desafios.json) |
| D2 | PPO-MT23-s0, -s1 and -s2 on the 12 challenges | [sementes_desafios.json](dados/sementes_desafios.json) |
| D3 | PPO-MT23-s0, -s1 and -s2 on the selection seeds | [sementes_selecao.json](dados/sementes_selecao.json) |
| D4 | PPO-MT23 training curves and duration of each training | [curva_s0.csv](dados/curva_s0.csv), [curva_s1.csv](dados/curva_s1.csv), [curva_s2.csv](dados/curva_s2.csv), [tempos_treino.csv](dados/tempos_treino.csv) |
| D5 | CC-P, CC-T and CC-0 on the 12 challenges | [controle_desafios.json](dados/controle_desafios.json), [controle_rapido_desafios.json](dados/controle_rapido_desafios.json), [controle_calmo_desafios.json](dados/controle_calmo_desafios.json) |
| D6 | Duels of PPO-MT23-s1 against CC-P, CC-T and CC-0 | [duelo_controle.json](dados/duelo_controle.json) |
| D7 | Baseline models on the 12 challenges, 2,000 flights each | [ref_GA-L1.json](dados/ref_GA-L1.json), [ref_GA-L2.json](dados/ref_GA-L2.json), [ref_GA-T1.json](dados/ref_GA-T1.json), [ref_GA-M1.json](dados/ref_GA-M1.json), [ref_PPO-T1.json](dados/ref_PPO-T1.json), [ref_PPO-M3.json](dados/ref_PPO-M3.json) |
| D8 | PPO-MT23-s1 and baseline models with constant fuel mass | [tanque_parado_piloto_desafios.json](dados/tanque_parado_piloto_desafios.json), [tanque_parado_ref_GA-L1.json](dados/tanque_parado_ref_GA-L1.json), [tanque_parado_ref_GA-L2.json](dados/tanque_parado_ref_GA-L2.json), [tanque_parado_ref_GA-T1.json](dados/tanque_parado_ref_GA-T1.json), [tanque_parado_ref_GA-M1.json](dados/tanque_parado_ref_GA-M1.json), [tanque_parado_ref_PPO-T1.json](dados/tanque_parado_ref_PPO-T1.json), [tanque_parado_ref_PPO-M3.json](dados/tanque_parado_ref_PPO-M3.json) |
| D9 | PPO-MT23-s1 in the original environment | [jogo_desafios.json](dados/jogo_desafios.json) |
| D10 | PPO-MT26b-sel, PPO-MT23-s1 and the three PPO-MT23 trainings on the disturbance challenges | [novos_piloto_provas.json](dados/novos_piloto_provas.json), [novos_piloto.json](dados/novos_piloto.json), [novos_sementes.json](dados/novos_sementes.json) |
| D11 | CC-P, CC-T, CC-0 and CC-X on the disturbance challenges | [novos_controle.json](dados/novos_controle.json), [novos_controle_rapido.json](dados/novos_controle_rapido.json), [novos_controle_calmo.json](dados/novos_controle_calmo.json), [novos_controle_novos.json](dados/novos_controle_novos.json) |
| D12 | Duels of PPO-MT26b-sel on the disturbance challenges | [novos_duelo_provas.json](dados/novos_duelo_provas.json) |
| D13 | Initial conditions completed by no model | [novos_sem_solucao.json](dados/novos_sem_solucao.json) |
| D14 | PPO-MT26b-sel on the 12 challenges | [novos_piloto_provas_nos_12.json](dados/novos_piloto_provas_nos_12.json) |
| D15 | Fraction of the available deceleration used by each model | [novos_freada.csv](dados/novos_freada.csv) |
| D16 | PPO-MT26a, PPO-MT26b and PPO-MT26b with sampled action, three trainings each | [regra_5_7_nova_12.json](dados/regra_5_7_nova_12.json), [regra_5_7_nova_provas.json](dados/regra_5_7_nova_provas.json), [regra_5_8_nova_12.json](dados/regra_5_8_nova_12.json), [regra_5_8_nova_provas.json](dados/regra_5_8_nova_provas.json), [regra_5_9_nova_12.json](dados/regra_5_9_nova_12.json), [regra_5_9_nova_provas.json](dados/regra_5_9_nova_provas.json) |
| D17 | Selection of PPO-MT26b-sel among 138 networks | [regra_5_10_rodada_1.csv](dados/regra_5_10_rodada_1.csv), [regra_5_10_rodada_2.json](dados/regra_5_10_rodada_2.json) |
| D18 | PPO-MT26b-sel in the open simulator, Failing engine, 10,000 flights | [simulador_aberto.json](dados/simulador_aberto.json) |
| D19 | PPO-MT23-s1 and PPO-MT26b-sel under the published game's rules, 2,000 flights per challenge | [simulador_jogo.json](dados/simulador_jogo.json) |
| D20 | Three independent tunings of CC-P, CC-T and CC-X | [controle_ajustes.json](dados/controle_ajustes.json), [controle_rapido_ajustes.json](dados/controle_rapido_ajustes.json), [novos_controle_ajustes.json](dados/novos_controle_ajustes.json) |
| D21 | Duels of PPO-MT23 (three trainings) against CC-P, CC-T and CC-0 | [duelo_treinos_preciso.json](dados/duelo_treinos_preciso.json), [duelo_treinos_rapido.json](dados/duelo_treinos_rapido.json), [duelo_treinos_calmo.json](dados/duelo_treinos_calmo.json) |
| D22 | Network with the best selection score of each PPO-MT26a and PPO-MT26b training | [novos_provas_treinos_0998.json](dados/novos_provas_treinos_0998.json), [novos_provas_treinos_09995.json](dados/novos_provas_treinos_09995.json) |
| D23 | Steps per second of the original and compiled environments, 10 repetitions | [velocidade.json](dados/velocidade.json) |

In the files, `n` is the number of flights, `sucesso` the percentage completed, `ic95` the Wilson interval, and `falhas` counts the reasons for failure. The [dados/](dados/) folder holds copies of the project's files with unchanged content; those of the baseline models were renamed with the identifiers of Table 2. D18 and D19 come from the open simulator.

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

## License

**All Rights Reserved.** The project's source code is in a private repository. The [simulador](simulador/) folder is open source, under the [MIT license](simulador/LICENSE).
