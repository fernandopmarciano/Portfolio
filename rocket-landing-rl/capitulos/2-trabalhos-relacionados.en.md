🇧🇷 [Português](2-trabalhos-relacionados.md)  ·  🇬🇧 **English**

[Article](../README.en.md) · [3. Method](../README.en.md#sec-3) →

# 2. Related work

**Landing guidance.** Açıkmeşe and Ploen formulated powered descent on Mars as convex programming [[2]](../README.en.md#ref-2). The approach was extended to minimize landing error [[3]](../README.en.md#ref-3) and to handle non-convex engine and pointing limits without loss [[4]](../README.en.md#ref-4). The classical controller in this work solves no optimization in flight; the comparison in section 4 does not extend to those methods.

**Reinforcement learning for landing.** Gaudet, Linares and Furfaro trained a policy for planetary landing with six degrees of freedom [[5]](../README.en.md#ref-5). Here the flight uses three, and the tasks include airborne targets and missions.

**Training on many scenarios.** Changing the simulator at every flight is the idea of domain randomization, proposed to take networks from simulation to the real world [[6]](../README.en.md#ref-6). Choosing the order or frequency of tasks is curriculum learning [[7]](../README.en.md#ref-7), [[8]](../README.en.md#ref-8). Simulating many agents in parallel cuts training from hours to minutes [[9]](../README.en.md#ref-9). This work combines the three techniques, without evaluating transfer to a real vehicle.

**Neuroevolution.** Genetic algorithms can train deep networks on reinforcement tasks [[10]](../README.en.md#ref-10). Four of the baseline models in this work were obtained this way.

**Evaluation.** Reinforcement learning results vary a lot with the seed and with implementation details [[11]](../README.en.md#ref-11), and few repetitions call for reporting the variation across them, in addition to the mean [[12]](../README.en.md#ref-12). The protocol in [section 3.7](../README.en.md#sec-3) follows these recommendations.

---

[Article](../README.en.md) · [3. Method](../README.en.md#sec-3) →
