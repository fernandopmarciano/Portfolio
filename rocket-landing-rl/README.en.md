# Multitask reinforcement learning for rocket landing in simulation: a comparison with classical control

🇧🇷 [Português](README.md)  ·  🇬🇧 **English**

**Fernando Marciano** · [LinkedIn](https://www.linkedin.com/in/fernandomarciano/) · December 29, 2026

**[Browser game](https://fernandopmarciano.github.io/Portfolio/rocket-landing-rl/simulador/web/)** · **[Open simulator](simulador/README.en.md)** · **[Data](#dados)**

> Technical report, not peer reviewed. Citations: **[n]**, bibliography; **[D]**, [data files](#dados); **S**, [simulator code](simulador/README.en.md). A method is given as mean ± standard deviation across its trainings; a network, by its own success rate (section 3.7).

## Abstract

**Background.** Powered rocket landing is usually solved by optimization with a model of the vehicle.

**Objective.** To evaluate a small neural network, trained without a graphics card in a simulator with simplified physics, against a classical controller tuned for the same tasks.

**Method.** A 20,490-parameter policy was trained with PPO on 23 simultaneous scenarios (PPO-MT23). The training was repeated ten times, from scratch, and each network was evaluated on 11 challenges with 10,000 flights each, on seeds used neither for training nor for choosing the network.

**Results.** The method reached a success rate of 99.60% ± 0.24%, and the classical controller CC-P, 99.96% ± 0.02% over three independent tunings. The network chosen for the game, PPO-MT23-t0, reached 99.84%. On three disturbance challenges, absent from training, it reached 27.85%; PPO-MT26b-sel, trained with them, 91.42%; and the CC-X controller, 98.19%.

**Conclusion.** The learned policy comes close to the classical controller under training conditions, but does not exceed its success rate and degrades under untrained disturbances.

**Keywords:** reinforcement learning; PPO; multitask; rocket landing; classical control; statistical evaluation.

![Method: training, testing and validation](figuras/metodo_en.png)

**Figure 1.** Method. (a) Training: the policy receives 20 variables from the simulator and chooses the action; the reward feeds PPO, which updates the weights (sections 3.1 to 3.5). The weight of each scenario depends on its recent success rate, p. (b) Choice of the game network on the test flights and final measurement on the validation flights, the same for the network and for CC-P (sections 3.6 and 3.7). PPO-MT26b-sel and CC-X follow a similar flow, on the three disturbance challenges.

## 1. Introduction

Landing a rocket on its own engine is a control problem with scarce fuel, bounded thrust and a single attempt [[1]](#ref-1). The reference solution is guidance by convex optimization, which computes the trajectory from a model of the vehicle [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4). In deep reinforcement learning [[27]](#ref-27), the policy is obtained by trial in simulation, an approach already applied to planetary landing with six degrees of freedom [[5]](#ref-5).

This work studies a simplified version of the problem, in a game simulator inspired by the first stage of Falcon 9 [[28]](#ref-28). The vehicle parameters are game values, not estimates of the real rocket. Three questions are investigated:

1. **Q1.** Does a single small network learn distinct tasks (landing, target interception and missions)?
2. **Q2.** Does it outperform a classical controller tuned for the same tasks?
3. **Q3.** How does performance change under disturbances absent from training?

**Contributions.** (i) Evaluation with 10,000 flights per challenge, ten independent trainings of the main method and the variation across them; (ii) comparison with classical controllers from the same initial conditions; (iii) a record of negative results, judged by criteria set before each test; (iv) an [open simulator](simulador/README.en.md) with the evaluated models.

## 2. Related work

The literature review is in a separate chapter: **[2. Related work](capitulos/2-trabalhos-relacionados.en.md)**. It covers landing guidance, reinforcement learning for landing, training on many scenarios, neuroevolution and evaluation.

<a id="sec-3"></a>

## 3. Method

### 3.1 Simulator

The state is integrated with a fourth-order Runge-Kutta method [[29]](#ref-29) every 0.02 s. The original equations have six degrees of freedom and the game uses three: horizontal position, height and one rotation. The rocket is 42.6 m tall, with 2 t of dry mass and up to 18 t of fuel. The engine throttles from 40% to 100% of its force, or is off, and burns mass. There is drag and lift, with air density falling exponentially with height from the standard sea-level value [[30]](#ref-30), a mean wind with a logarithmic profile [[31]](#ref-31) and gusts from an Ornstein-Uhlenbeck process [[13]](#ref-13). All constants are in the code [S: [fisica.py](simulador/foguete/fisica.py)].

For training, the same game was compiled with Numba [[14]](#ref-14) and runs 1,024 rockets in parallel. On a single core, it does 1,310 ± 101 times more steps per second than the original environment (mean ± standard deviation of 10 repetitions) [[D23]](#dados). In the original environment, with a Gymnasium interface [[15]](#ref-15), PPO-MT23-t0 completed 99.85% of 660 flights [[D9]](#dados), close to the result in Table 4.

### 3.2 Tasks and success criterion

Table 1 lists the 11 standard challenges and the three disturbance challenges. Initial conditions are drawn within the given ranges.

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
| Rough sea | 240–300 | 8–20 | 0 | 75–100 | deck ±3–4 m, every 4–5 s |
| Moving target | 60–120 | −5–5 | 0 | 70–100 | circle of 60–80 m, lap in 10–14 s |
| Failing engine | 150–350 | 12–35 | 0–3 + 0–1 | 70–100 | cuts of 0.3–0.5 s, every 3–5 s |

A **landing** counts when legs or engine touch the barge at less than 5 m/s vertically and 8 m/s in total, with less than 10° of tilt and 15°/s of rotation, at least 5 m from the edge. A **target** counts when any part of the rocket comes within 8 m of its center. A **mission** requires every target, in order, and the landing. Any other ending is a failure, including running out of time [S: [voo.py](simulador/foguete/voo.py)].

### 3.3 Network, observation and action

The policy is a network with two hidden layers of 128 tanh units: 20 → 128 → 128 → 10, with 20,490 parameters. The critic has the same size (19,329 parameters) and exists only in training. The 20 inputs are distances to the goal at two scales, velocities at two scales, sine and cosine of the tilt, rotation, weight-to-thrust ratio, current throttle, type of goal, position of the next goal and a clock of time without descending. The clock only runs early in training (section 3.5). In testing, in validation and in the game it is always zero, so the network flies on 19 useful inputs. Distances go through an inverse hyperbolic sine, which separates small values well without clipping large ones. The 10 outputs choose one of five throttle levels and one of five rotation levels. The network decides 10 times per second and, outside training, always uses the most likely action [S: [pilotos.py](simulador/foguete/pilotos.py)].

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

Running out of time is not punished: it is treated as truncation, with the value estimated by the critic [[32]](#ref-32).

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

A discount of 0.998 gives a horizon of $`1/(1-\gamma)`$ = 500 decisions [[27]](#ref-27), or 50 s. PPO-MT23 training combines 23 scenarios; PPO-MT26a and PPO-MT26b, 26. Every five rollouts, the weight of each becomes $`0.25 + 4p(1-p)`$, with $`p`$ its recent success rate: scenarios being learned get more flights, and none is abandoned. During the first 30% of training, 3 s without descending ends a landing flight, which keeps the network from learning only to hover. On a Ryzen 5 5600G processor, without a graphics card, three PPO-MT23 trainings took 51.6 ± 3.4 minutes, and the six with 26 scenarios, 29.2 ± 2.0 minutes [[D4]](#dados). The cause of this difference was not investigated. The duration of the ten trainings evaluated here is not reported, because they shared the processor with other programs.

### 3.6 Evaluated models

Table 2 defines the identifier of each model, used throughout the text, tables, figures and videos. The suffix *-t0* to *-t9* denotes the training run; without a suffix, the identifier denotes the method, with all its trainings.

**Table 2.** Model identification.

| Identifier | Method | Training or tuning | Use |
|---|---|---|---|
| **PPO-MT23** | Multitask PPO, γ = 0.998 | 23 scenarios, 10 trainings | Main method |
| **PPO-MT23-t0** | Same | Training t0, the best test score; the game network | 11 standard challenges |
| **PPO-MT26a** | Multitask PPO, γ = 0.998 | 26 scenarios (23 + 3 with disturbance), 3 trainings | Comparison |
| **PPO-MT26b** | Multitask PPO, γ = 0.9995 | The same 26 scenarios, 3 trainings | Comparison |
| **PPO-MT26b-sel** | Same | Second training, at 27.5 million decisions; selected among 138 networks | 3 disturbance challenges |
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

**Classical control (CC).** Computes the maximum speed that still allows braking, $`v=\sqrt{2ad}`$, converts the speed error into thrust and orients the rocket with a proportional-derivative controller [[33]](#ref-33). It uses the same 20 variables, the same 25 actions and the same decision rate as the network. Its 38 gains were tuned with CMA-ES [[23]](#ref-23) on training flights. CC-P, CC-T and CC-X combine the best landing and interception gains of three independent tunings.

**Baseline models.** Six models from an earlier version of the project, each trained once for one type of task. For each challenge the best of them is reported, chosen on the validation itself, which favors them [[34]](#ref-34).

### 3.7 Evaluation

**Training, test and validation.** There is no fixed data set: each flight is generated by the simulator, and the seed sets its initial condition. The seeds were split into three ranges without repetition. Training uses those below 1,000,000. The test, from 1,000,000 to 1,999,999, serves to choose the game network. The validation, from 2,000,000 on, measures the final result and chooses no network. All results in section 4 are validation results, unless stated otherwise.

**Model variation.** On fixed data sets, the variation of a model is usually measured by cross-validation, with training repeated on different partitions. Here the data are generated during training, and the source of variation is the seed, which sets the initial weights, the random draws and the initial conditions of the flights. Reinforcement learning results change considerably with it [[11]](#ref-11), so the whole training was repeated with ten seeds, under the same configuration. The number of trainings and the rule for choosing the network were set beforehand, and no training was discarded.

**Choice of the game network.** Each network flew 1,000 times on each of 14 test scenarios, and its score is the mean of the success rates. PPO-MT23-t0 had the highest score, 99.39%; those of the other nine trainings range from 99.01% to 99.23%. A network from an earlier training, then in use in the game, also competed and scored 99.29% [[D3]](#dados). It is not part of the mean of the ten.

**Notation.** A method is given as **mean ± sample standard deviation** (divisor n − 1) across its independent trainings or tunings. The deviation shows how much the result changes when training is repeated. A single network is given only by its success rate, with no deviation, because there is no repetition. Differences are in percentage points (pp). In the tables, the best result is in bold, with all ties.

**Flight time.** Simple mean over the challenges, computed on completed flights.

**Duel.** Two models start from the same initial condition. The one that completes the challenge wins; if both do, the faster one. Differences below 0.1 s are ties.

**Adoption criteria.** Each change of method was judged by a criterion set before the measurement, on the validation seeds (section 6).

## 4. Results

### 4.1 Training, test and validation

**Table 3.** Success rate of PPO-MT23 averaged over the 11 challenges, with 10,000 flights per challenge and network at each stage. Data: [[D1]](#dados), [[D2]](#dados), [[D3]](#dados).

| Stage | Seeds | PPO-MT23, 10 trainings | PPO-MT23-t0, in the game |
| --- | --- | --- | --- |
| Training | < 1,000,000 | 99.61% ± 0.24% | 99.84% |
| Test | 1,000,000 to 1,999,999 | 99.60% ± 0.23% | 99.82% |
| Validation | ≥ 2,000,000 | 99.60% ± 0.24% | 99.84% |

The three stages give practically the same rate. There is no sign that the networks memorized the initial conditions of training.

![Success rate during PPO-MT23 training](figuras/treinamento_en.png)

**Figure 2.** Success rate during PPO-MT23 training, on 14 test scenarios with 200 flights each. Band: mean ± standard deviation of the ten trainings. Data: [[D4]](#dados).

Variation across trainings is large at the start and shrinks after about 12 million decisions (Figure 2).

### 4.2 Success rate on the 11 challenges

**Table 4.** Success rate by challenge. n = 10,000 flights per challenge and model (2,000 for baseline models). Δ: PPO-MT23 − CC-P, in pp. \* Combination of conditions absent from PPO-MT23 training. † Challenge absent from the training of the baseline models. Data: [[D1]](#dados), [[D2]](#dados), [[D7]](#dados), [[D20]](#dados).

| Challenge | Best baseline | CC-P, 3 tunings | PPO-MT23, 10 trainings | PPO-MT23-t0, in the game | Δ (pp) |
| --- | --- | --- | --- | --- | --- |
| Classic landing | 59.80% (GA-L1) | **100.00% ± 0.00%** | 99.99% ± 0.01% | **100.00%** | −0.01 |
| Fast approach | 76.50% (GA-L1) | **100.00% ± 0.00%** | **100.00% ± 0.00%** | **100.00%** | 0.00 |
| Low and far | 82.95% (GA-L2) | **100.00% ± 0.00%** | 99.61% ± 0.25% | 99.92% | −0.39 |
| Storm \* † | 76.05% (GA-L1) | **100.00% ± 0.00%** | **100.00% ± 0.00%** | **100.00%** | 0.00 |
| Upside down † | 13.30% (GA-L2) | **99.52% ± 0.18%** | 99.03% ± 0.35% | 99.48% | −0.49 |
| Drifting barge † | 20.15% (GA-L2) | **100.00% ± 0.00%** | 99.99% ± 0.02% | **100.00%** | −0.01 |
| Almost out of fuel † | 0.00% | 99.99% ± 0.01% | 99.98% ± 0.03% | **100.00%** | −0.01 |
| Target hunt | 86.55% (GA-T1) | **100.00% ± 0.00%** | **100.00% ± 0.00%** | **100.00%** | 0.00 |
| 3-target mission | 0.55% (GA-M1) | **100.00% ± 0.00%** | 99.58% ± 0.38% | 99.84% | −0.42 |
| 10-target marathon \* † | 0.00% | **100.00% ± 0.00%** | 98.44% ± 1.49% | 99.33% | −1.56 |
| Mission impossible \* † | 0.00% | **100.00% ± 0.00%** | 98.95% ± 0.76% | 99.65% | −1.05 |
| **Mean** | 37.80% | **99.96% ± 0.02%** | 99.60% ± 0.24% | 99.84% | −0.36 |

![Success rate by challenge](figuras/sucesso_en.png)

**Figure 3.** Success rate by challenge: PPO-MT23, CC-P and the best baseline model. Bars: standard deviation across ten trainings (PPO-MT23) and three tunings (CC-P). The baseline models were trained only once. Data: [[D2]](#dados), [[D7]](#dados), [[D20]](#dados).

PPO-MT23 reached 99.60% ± 0.24% on average, and CC-P, 99.96% ± 0.02%. The difference is −0.36 pp. The result holds in every training: the best of the ten reached 99.84%, and the worst of the three CC-P tunings, 99.94%. PPO-MT23 does not exceed CC-P on any challenge, and the largest difference is on the 10-target marathon, −1.56 pp (Figure 4a).

![Success rate difference between PPO and classical control](figuras/diferenca_en.png)

**Figure 4.** Difference between mean success rates: (a) PPO-MT23 − CC-P on the 11 challenges; (b) PPO-MT26b − CC-X on the disturbance challenges. Negative values favor classical control. Bars: standard deviation across the trainings of the network. Data: [[D2]](#dados), [[D20]](#dados), [[D22]](#dados).

**Variation across trainings.** The largest variation was on the 10-target marathon, 98.44% ± 1.49%, where the trainings range from 95.17% to 99.77%. One possible explanation is accumulated risk: the mission requires ten targets in a row, and a failure on any of them ends the flight.

**Combinations absent from training.** On the three challenges marked \*, PPO-MT23 reached 100.00% ± 0.00% (Storm), 98.44% ± 1.49% (10-target marathon) and 98.95% ± 0.76% (Mission impossible) [[D2]](#dados). These are new combinations of trained conditions, in the same simulator.

**Baseline models.** The best on each challenge reached 37.80% on average [[D7]](#dados), but six of the 11 challenges were not part of their training. On the remaining five, with constant fuel mass, as in the original training for four of them, the comparison is 66.18% against 99.96% for PPO-MT23-t0 [[D8]](#dados). Since algorithm, observation, decision rate and reward changed together, the gain cannot be attributed to a single factor.

### 4.3 Flight time and duels

**Table 5.** PPO-MT23-t0 and classical controllers, mean of the 11 challenges. Data: [[D1]](#dados), [[D5]](#dados), [[D6]](#dados).

| Model | Success rate | Flight time | PPO wins | PPO loses | Tie |
| --- | --- | --- | --- | --- | --- |
| PPO-MT23-t0 | 99.84% | **24.09 s** | – | – | – |
| CC-P | **99.97%** | 28.04 s | 90.70% | 7.41% | 1.89% |
| CC-T | 99.87% | 24.18 s | 39.80% | 55.67% | 4.53% |
| CC-0 | 99.93% | 31.27 s | 97.96% | 1.51% | 0.53% |

PPO-MT23-t0 has the shortest flight time, but completes fewer flights than the three controllers. It wins most duels against CC-P and CC-0 and loses most against CC-T, whose mean time is almost the same.

### 4.4 Disturbance challenges

The three challenges repeat the initial conditions of Fast approach, Target hunt and Classic landing, with one disturbance each (Table 1). Their intensity was chosen on training flights to tell the models apart; the size of the drop of PPO-MT23 therefore depends on that choice.

**Table 6.** Success rate on the disturbance challenges. n = 10,000 flights per challenge and model. Differences in pp. Data: [[D10]](#dados), [[D11]](#dados).

| Model | Rough sea | Moving target | Failing engine | Mean |
| --- | --- | --- | --- | --- |
| PPO-MT26b-sel | 99.39% | 90.80% | 84.06% | 91.42% |
| PPO-MT23-t0 | 38.35% | 37.13% | 8.07% | 27.85% |
| CC-X | **100.00%** | **95.18%** | **99.38%** | **98.19%** |
| CC-0 | 94.95% | 49.09% | 90.19% | 78.08% |
| CC-P | 86.09% | 90.41% | 5.55% | 60.68% |
| CC-T | 17.58% | 90.41% | 2.25% | 36.75% |
| PPO-MT26b-sel − PPO-MT23-t0 | +61.04 | +53.67 | +75.99 | +63.57 |
| PPO-MT26b-sel − CC-X | −0.61 | −4.38 | −15.32 | −6.77 |

PPO-MT23-t0 reached 27.85%. The likely cause is its small braking reserve: at the most demanding moment of Classic landing, it uses a mean fraction of 0.784 of the available deceleration, against 0.238 for CC-X, over 1,000 landings [[D15]](#dados).

PPO-MT26b-sel exceeds PPO-MT23-t0 on all three challenges and stays below CC-X on all of them, with the largest difference on Failing engine. In duels over the three challenges, it beats CC-X in 72.11% of the cases, by finishing sooner [[D12]](#dados). On Failing engine, 0.42% of the initial conditions were completed by no model [[D13]](#dados).

### 4.5 Training a single network for the 14 challenges

Three configurations were tested to replace the two networks with one, with three trainings each. They were compared with the three PPO-MT23 trainings that existed when the criteria were applied, at 99.65% ± 0.26% on the 11 challenges [[D21]](#dados). The criterion required, among other items, a loss of at most 1 pp in the worst case. The worst case is the difference between the means minus a safety margin, which grows with the standard deviation and shrinks with the number of trainings, computed with Student's t distribution [[24]](#ref-24) and Welch's method [[25]](#ref-25). For the last two configurations, it also required a mean flight time below that of CC-0, 31.27 s.

**Table 7.** Single-network configurations, with three trainings each, evaluated at the end of training. Δ: difference from the three earlier PPO-MT23 trainings. Data: [[D16]](#dados), [[D21]](#dados).

| Configuration | 11 challenges | Δ (pp) | Worst case (pp) | Flight time | 3 with disturbance | Criterion not met |
| --- | --- | --- | --- | --- | --- | --- |
| PPO-MT26a | 99.16% ± 0.24% | −0.49 | −1.15 | 33.9 ± 3.2 s | 87.76% ± 1.55% | Loss |
| PPO-MT26b | 98.19% ± 1.97% | −1.46 | −6.40 | 33.7 ± 2.8 s | 88.12% ± 1.15% | Loss and time |
| PPO-MT26b, sampled action | **99.51% ± 0.19%** | **−0.15** | **−0.74** | **31.4 ± 2.0 s** | **88.91% ± 0.83%** | Time |

No configuration met the criterion. Two networks were therefore adopted: one from PPO-MT23 on the 11 standard challenges and PPO-MT26b-sel on the three with disturbance. The latter was selected among 138 networks saved along the six trainings with 26 scenarios, in two rounds of test flights [[D17]](#dados). On the 11 standard challenges, it reaches 95.18% [[D14]](#dados). The network is chosen by the name of the challenge, since none of the 20 input variables gives it.

### 4.6 Comparison between methods

Tables 5 and 6 evaluate individual models. Here, each method is evaluated through all its trainings or tunings, on the same 10,000 initial conditions per challenge.

**Table 8.** Mean of the 11 challenges, by method. Δ: PPO-MT23 − controller. Data: [[D2]](#dados), [[D20]](#dados).

| Method | Success rate | Flight time | Δ (pp) |
| --- | --- | --- | --- |
| PPO-MT23, 10 trainings | 99.60% ± 0.24% | **24.33 ± 0.37 s** | – |
| CC-P, 3 tunings | **99.96% ± 0.02%** | 30.18 ± 0.54 s | −0.36 |
| CC-T, 3 tunings | 99.83% ± 0.04% | 24.62 ± 0.02 s | −0.23 |

PPO-MT23 is the fastest method on average and the one with the lowest success rate of the three. CC-0 is not shown because it has a single tuning.

**Table 9.** Disturbance challenges, by method. For PPO-MT26a and PPO-MT26b, the network with the best test score of each training is used. Δ: method − CC-X. Data: [[D10]](#dados), [[D20]](#dados), [[D22]](#dados).

| Method | Rough sea | Moving target | Failing engine | Mean | Δ (pp) |
| --- | --- | --- | --- | --- | --- |
| PPO-MT26b, 3 trainings | 99.41% ± 0.91% | 84.12% ± 3.83% | 87.11% ± 4.67% | 90.21% ± 0.52% | −7.72 |
| PPO-MT26a, 3 trainings | **99.96% ± 0.07%** | 80.23% ± 5.60% | 89.73% ± 6.12% | 89.97% ± 0.99% | −7.96 |
| PPO-MT23, 10 trainings | 38.97% ± 3.74% | 45.41% ± 14.59% | 7.62% ± 3.28% | 30.67% ± 4.48% | −67.27 |
| CC-X, 3 tunings | 99.95% ± 0.05% | **94.51% ± 0.59%** | **99.34% ± 0.06%** | **97.93% ± 0.18%** | – |

CC-X has the highest mean. PPO-MT26b-sel, at 91.42%, is above the mean of PPO-MT26b, which is compatible with selection bias among 138 networks [[34]](#ref-34).

**Table 10.** Duels of PPO-MT23 (ten trainings) against the controllers on the 11 challenges. Data: [[D21]](#dados).

| Controller | PPO wins | PPO loses | Tie |
| --- | --- | --- | --- |
| CC-P | 85.51% ± 4.39% | 12.16% ± 4.04% | 2.32% ± 0.58% |
| CC-T | 35.84% ± 5.18% | 60.09% ± 5.67% | 4.07% ± 0.56% |
| CC-0 | 95.86% ± 2.12% | 3.36% ± 1.87% | 0.78% ± 0.32% |

### 4.7 Verification in the open simulator

The published simulator is a reimplementation without Numba, restricted to the three degrees of freedom in use. In 258 verification flights over the 14 challenges and one removed from the game, each flight ends with the same outcome and at the same step as in the original project [S: [test_simulador.py](simulador/testes/test_simulador.py)]. In 10,000 additional Failing engine flights, on unused seeds, PPO-MT26b-sel reached 83.94% [[D18]](#dados), close to the result in Table 6. Command: `python testes/medir_ia.py motor 10000 --original`.

The published game differs from the validation conditions of this paper; the `--original` option restores the conditions of Table 1:

- initial position drawn from a larger area;
- target challenges end only after landing;
- 3-target mission and 10-target marathon removed, and Mission impossible renamed 5 targets + landing.

Under the game's rules, with 2,000 flights per challenge, PPO-MT23-t0 reaches 98.35% on Almost out of fuel, and PPO-MT26b-sel, 80.00% on Failing engine [[D19]](#dados).

### 4.8 Demonstrations

Example flights, which do not represent averages. Videos 1 to 3 play at 2x. On-screen text is in Portuguese.

![Classic landing: GA-L1 (left) and PPO-MT23-t0 (right), on the first three validation seeds](assets/comparacao.gif)

**Video 1.** Classic landing: GA-L1 (left) and PPO-MT23-t0 (right), on the first three validation seeds.

![Disturbance challenges: CC-X (left) and PPO-MT26b-sel (right), on the first validation seed of each challenge](assets/novos.gif)

**Video 2.** Disturbance challenges: CC-X (left) and PPO-MT26b-sel (right), on the first validation seed of each challenge.

![Mission impossible: five targets and landing, with a storm and a moving barge (PPO-MT23-t0)](assets/impossivel.gif)

**Video 3.** Mission impossible: five targets and landing, with a storm and a moving barge (PPO-MT23-t0).

![Open simulator, at real speed: challenge selection and a Failing engine duel](assets/simulador.gif)

**Video 4.** Open simulator, at real speed: challenge selection and a Failing engine duel. The player (P1) is a test autopilot; the duel was chosen among those it won.

## 5. Discussion

**Q1: distinct tasks.** Yes. A single 20,490-parameter network completed landings, interceptions and missions, and the result held in all ten trainings, from 99.05% to 99.84%.

**Q2: comparison with classical control.** It does not outperform it. PPO-MT23 is 0.36 pp below CC-P, with a shorter flight time (Table 8). Classical control required separate laws for landing and interception, corrected by hand; the network required defining a reward and a set of scenarios. The design effort of the two approaches was not measured.

**Q3: disturbances absent from training.** Performance drops. With engine failures, the success rate of PPO-MT23-t0 goes from 100.00% to 8.07%. The proposed interpretation is that the reward favors fast flights and does not pay for braking reserve. CC-P and CC-T, tuned on the same scenarios, show a similar drop on Failing engine, which suggests an effect of the optimization objective rather than of the network.

**Single network.** One hypothesis for the result of section 4.5 is conflict between tasks, known in multitask learning [[26]](#ref-26): some challenges favor speed and others, caution. Methods that address this conflict were not tested.

## 6. Limitations

**Internal validity**

- **Number of models.** PPO-MT23 has ten trainings, but the other methods have three, and the baseline models, one. With few repetitions, the standard deviation itself is uncertain [[12]](#ref-12).
- **Selection bias.** The results of PPO-MT23-t0 and PPO-MT26b-sel describe those networks, chosen among several, not the expected performance of a new training [[34]](#ref-34). That is given by the method (Tables 8 and 9).
- **Validation reuse.** The same validation seeds evaluated the configurations of Table 7 and PPO-MT26b-sel. No network was selected with them, but design decisions took those results into account.
- **Removed challenge.** One challenge removed from the game was measured and is not included in the averages; the data are [available](dados/). It was part of the averages when the criteria of section 4.5 were defined and applied; without it, the decisions are the same.
- **No public preregistration.** The criteria were recorded before each measurement in a private repository [[35]](#ref-35).
- **Hyperparameters.** Set in short tests, with one training each, without a systematic search or a full ablation study.

**Statistical validity**

- **Paired samples.** The models use the same initial conditions, and no hypothesis test was applied to the differences. Comparisons rest on the means, the deviations and the results of each training.
- **Deviation near the maximum.** When the mean is close to 100%, adding the standard deviation can exceed the maximum of the scale.

**External validity**

- **Simulation.** Simplified physics, planar flight and noise-free observation. The results do not extend to a real vehicle.
- **Observation noise.** It was evaluated as an additional criterion for the last two configurations of Table 7; the last one did not meet it. Those results are not part of this paper, and no robustness to noise is claimed.
- **Comparison method.** There was no comparison with guidance by convex optimization [[2]](#ref-2), [[3]](#ref-3), [[4]](#ref-4).
- **Game difficulty.** The levels of the open simulator were assigned by the author, without user testing.
- **Reproducibility.** Networks, simulator and data are public; the training code is not.

## 7. Conclusion

A single 20,490-parameter network, trained in about an hour without a graphics card, learned landings, interceptions and missions. Over ten independent trainings, the method reached a success rate of 99.60% ± 0.24% on 11 simulated challenges, against 99.96% ± 0.02% for the classical controller CC-P. The network used in the game, PPO-MT23-t0, reached 99.84% and beats CC-P in 90.70% of the duels, owing to its shorter flight time. Under disturbances absent from training, its performance drops to 27.85%, and a second network, trained with them, still stays below the tuned classical controller.

**Future work:** give the network the challenge, to return to a single policy; increase the number of trainings of the other methods; compare with guidance by convex optimization; and assess difficulty with users.

## Data and code availability

- **Data:** every file cited with a D code is in [dados/](dados/). The program [conferir.py](conferir.py) recomputes and checks every measurement on this page and on the simulator's. The program [figuras.py](figuras.py) generates Figures 1 to 4.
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
| D1 | PPO-MT23-t0 on the 11 challenges, validation, 10,000 flights each | [piloto_desafios.json](dados/piloto_desafios.json) |
| D2 | PPO-MT23, ten trainings, on the 11 challenges, validation | [treinos_validacao.json](dados/treinos_validacao.json) |
| D3 | PPO-MT23, ten trainings, on the training and test seeds, and the score that chooses the game network | [treinos_treino.json](dados/treinos_treino.json), [treinos_teste.json](dados/treinos_teste.json), [treinos_escolha.json](dados/treinos_escolha.json) |
| D4 | PPO-MT23 training curves and duration of each training | [treinos_curva_t0.csv](dados/treinos_curva_t0.csv), [treinos_curva_t1.csv](dados/treinos_curva_t1.csv), [treinos_curva_t2.csv](dados/treinos_curva_t2.csv), [treinos_curva_t3.csv](dados/treinos_curva_t3.csv), [treinos_curva_t4.csv](dados/treinos_curva_t4.csv), [treinos_curva_t5.csv](dados/treinos_curva_t5.csv), [treinos_curva_t6.csv](dados/treinos_curva_t6.csv), [treinos_curva_t7.csv](dados/treinos_curva_t7.csv), [treinos_curva_t8.csv](dados/treinos_curva_t8.csv), [treinos_curva_t9.csv](dados/treinos_curva_t9.csv), [tempos_treino.csv](dados/tempos_treino.csv) |
| D5 | CC-P, CC-T and CC-0 on the 11 challenges | [controle_desafios.json](dados/controle_desafios.json), [controle_rapido_desafios.json](dados/controle_rapido_desafios.json), [controle_calmo_desafios.json](dados/controle_calmo_desafios.json) |
| D6 | Duels of PPO-MT23-t0 against CC-P, CC-T and CC-0 | [duelo_controle.json](dados/duelo_controle.json) |
| D7 | Baseline models on the 11 challenges, 2,000 flights each | [ref_GA-L1.json](dados/ref_GA-L1.json), [ref_GA-L2.json](dados/ref_GA-L2.json), [ref_GA-T1.json](dados/ref_GA-T1.json), [ref_GA-M1.json](dados/ref_GA-M1.json), [ref_PPO-T1.json](dados/ref_PPO-T1.json), [ref_PPO-M3.json](dados/ref_PPO-M3.json) |
| D8 | PPO-MT23-t0 and baseline models with constant fuel mass | [tanque_parado_piloto_desafios.json](dados/tanque_parado_piloto_desafios.json), [tanque_parado_ref_GA-L1.json](dados/tanque_parado_ref_GA-L1.json), [tanque_parado_ref_GA-L2.json](dados/tanque_parado_ref_GA-L2.json), [tanque_parado_ref_GA-T1.json](dados/tanque_parado_ref_GA-T1.json), [tanque_parado_ref_GA-M1.json](dados/tanque_parado_ref_GA-M1.json), [tanque_parado_ref_PPO-T1.json](dados/tanque_parado_ref_PPO-T1.json), [tanque_parado_ref_PPO-M3.json](dados/tanque_parado_ref_PPO-M3.json) |
| D9 | PPO-MT23-t0 in the original environment | [jogo_desafios.json](dados/jogo_desafios.json) |
| D10 | PPO-MT26b-sel, PPO-MT23-t0 and the ten PPO-MT23 trainings on the disturbance challenges | [novos_piloto_provas.json](dados/novos_piloto_provas.json), [novos_piloto.json](dados/novos_piloto.json), [treinos_novos.json](dados/treinos_novos.json) |
| D11 | CC-P, CC-T, CC-0 and CC-X on the disturbance challenges | [novos_controle.json](dados/novos_controle.json), [novos_controle_rapido.json](dados/novos_controle_rapido.json), [novos_controle_calmo.json](dados/novos_controle_calmo.json), [novos_controle_novos.json](dados/novos_controle_novos.json) |
| D12 | Duels of PPO-MT26b-sel on the disturbance challenges | [novos_duelo_provas.json](dados/novos_duelo_provas.json) |
| D13 | Initial conditions completed by no model | [novos_sem_solucao.json](dados/novos_sem_solucao.json) |
| D14 | PPO-MT26b-sel on the 11 challenges | [novos_piloto_provas_nos_12.json](dados/novos_piloto_provas_nos_12.json) |
| D15 | Fraction of the available deceleration used by each model | [novos_freada.csv](dados/novos_freada.csv) |
| D16 | PPO-MT26a, PPO-MT26b and PPO-MT26b with sampled action, three trainings each | [regra_5_7_nova_12.json](dados/regra_5_7_nova_12.json), [regra_5_7_nova_provas.json](dados/regra_5_7_nova_provas.json), [regra_5_8_nova_12.json](dados/regra_5_8_nova_12.json), [regra_5_8_nova_provas.json](dados/regra_5_8_nova_provas.json), [regra_5_9_nova_12.json](dados/regra_5_9_nova_12.json), [regra_5_9_nova_provas.json](dados/regra_5_9_nova_provas.json) |
| D17 | Selection of PPO-MT26b-sel among 138 networks | [regra_5_10_rodada_1.csv](dados/regra_5_10_rodada_1.csv), [regra_5_10_rodada_2.json](dados/regra_5_10_rodada_2.json) |
| D18 | PPO-MT26b-sel in the open simulator, Failing engine, 10,000 flights | [simulador_aberto.json](dados/simulador_aberto.json) |
| D19 | PPO-MT23-t0 and PPO-MT26b-sel under the published game's rules, 2,000 flights per challenge | [simulador_jogo.json](dados/simulador_jogo.json) |
| D20 | Three independent tunings of CC-P, CC-T and CC-X | [controle_ajustes.json](dados/controle_ajustes.json), [controle_rapido_ajustes.json](dados/controle_rapido_ajustes.json), [novos_controle_ajustes.json](dados/novos_controle_ajustes.json) |
| D21 | Duels of PPO-MT23 (ten trainings) against CC-P, CC-T and CC-0, and the three earlier PPO-MT23 trainings | [treinos_duelo_preciso.json](dados/treinos_duelo_preciso.json), [treinos_duelo_rapido.json](dados/treinos_duelo_rapido.json), [treinos_duelo_calmo.json](dados/treinos_duelo_calmo.json), [treinos_anteriores.json](dados/treinos_anteriores.json) |
| D22 | Network with the best selection score of each PPO-MT26a and PPO-MT26b training | [novos_provas_treinos_0998.json](dados/novos_provas_treinos_0998.json), [novos_provas_treinos_09995.json](dados/novos_provas_treinos_09995.json) |
| D23 | Steps per second of the original and compiled environments, 10 repetitions | [velocidade.json](dados/velocidade.json) |

In the files, `n` is the number of flights, `sucesso` the percentage completed, `segundos` the mean time, fields ending in `_dp` the standard deviation across flights, and `falhas` counts the reasons for failure. The [dados/](dados/) folder holds copies of the project's files; those of the baseline models were renamed with the identifiers of Table 2. D18 and D19 come from the open simulator.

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

<a id="ref-24"></a>[24] STUDENT. The Probable Error of a Mean. *Biometrika*, v. 6, n. 1, p. 1–25, 1908. <https://doi.org/10.1093/biomet/6.1.1>

<a id="ref-25"></a>[25] WELCH, B. L. The Generalization of 'Student's' Problem when Several Different Population Variances are Involved. *Biometrika*, v. 34, p. 28–35, 1947. <https://doi.org/10.1093/biomet/34.1-2.28>

<a id="ref-26"></a>[26] YU, T. et al. Gradient Surgery for Multi-Task Learning. arXiv:2001.06782, 2020. <https://arxiv.org/abs/2001.06782>

<a id="ref-27"></a>[27] SUTTON, R. S.; BARTO, A. G. *Reinforcement Learning: An Introduction*. 2. ed. Cambridge: MIT Press, 2018. <https://mitpressbookstore.mit.edu/book/9780262039246>

<a id="ref-28"></a>[28] SPACEX. *Falcon User's Guide*. 2025. <https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf>

<a id="ref-29"></a>[29] HAIRER, E.; NØRSETT, S. P.; WANNER, G. *Solving Ordinary Differential Equations I: Nonstiff Problems*. 2. ed. Berlin: Springer, 1993. <https://doi.org/10.1007/978-3-540-78862-1>

<a id="ref-30"></a>[30] NOAA; NASA; USAF. *U.S. Standard Atmosphere, 1976*. NASA-TM-X-74335, 1976. <https://ntrs.nasa.gov/citations/19770009539>

<a id="ref-31"></a>[31] STULL, R. B. (ed.). *An Introduction to Boundary Layer Meteorology*. Dordrecht: Springer, 1988. <https://doi.org/10.1007/978-94-009-3027-8>

<a id="ref-32"></a>[32] PARDO, F. et al. Time Limits in Reinforcement Learning. In: *Proceedings of the 35th International Conference on Machine Learning (ICML)*, PMLR, v. 80, p. 4045–4054, 2018. <https://proceedings.mlr.press/v80/pardo18a.html>

<a id="ref-33"></a>[33] ÅSTRÖM, K. J.; MURRAY, R. M. *Feedback Systems: An Introduction for Scientists and Engineers*. Princeton: Princeton University Press, 2008. <https://www.degruyterbrill.com/document/doi/10.1515/9781400828739/html>

<a id="ref-34"></a>[34] CAWLEY, G. C.; TALBOT, N. L. C. On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. *Journal of Machine Learning Research*, v. 11, p. 2079–2107, 2010. <https://www.jmlr.org/papers/v11/cawley10a.html>

<a id="ref-35"></a>[35] NOSEK, B. A. et al. The preregistration revolution. *Proceedings of the National Academy of Sciences*, v. 115, n. 11, p. 2600–2606, 2018. <https://doi.org/10.1073/pnas.1708274114>

## License

**All Rights Reserved.** The project's source code is in a private repository. The [simulador](simulador/) folder is open source, under the [MIT license](simulador/LICENSE).
