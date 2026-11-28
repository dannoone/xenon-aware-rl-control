# Physics Underlying the Reactor Model

This document explains *briefly* the physics behind the model in `src/reactor.hxx`. Parameter values and sources are in [PARAMETERS.md](PARAMETERS.md). <br>
*NOTE* Physics background done with the help of Claude, as I am not a nuclear physicist.

**Terms to highlight:** 
* *prompt* neutrons appear instantly at fission; 
* *delayed* neutrons appear seconds to minutes later; 
* *reactivity* is distance from critical; 
* *poison* is a neutron absorber that is not fuel; 
* *burnout* is destruction of xenon by absorbing a neutron.

## 1. Fission & Chain Reaction

1. A neutron hits the nucleus of a uranium-235 atom.
2. The nucleus splits into two new nuclei and releases
   - energy, mostly as heat, and
   - about 2.42 new neutrons on average ([DOE]), which can cause more splits. Thus a **chain reaction** occurs.

The **multiplication factor** *k* is the average number of neutrons from one generation that cause a split in the next. It describes criticality:

| *k* | State | Power |
|---|---|---|
| = 1 | critical | steady |
| > 1 | supercritical | grows |
| < 1 | subcritical | dies away |

## 2. Reactivity and dollars

The model works with **reactivity**, ρ = (k − 1)/k, which measures how far the reactor is from critical. ρ is dimensionless; ρ = 0 is critical.

Reactivity is often expressed in **dollars**: 
- ρ/β, where β is the **delayed-neutron fraction**, the share of fission neutrons that arrive late instead of instantly. For U-235, β ≈ 0.0065 (0.65%); the model uses β = 0.006502 ([CR]). One dollar is the reactivity at which the chain reaction would be sustained by prompt neutrons alone. <!-- TODO: cite a reactor-kinetics textbook or the DOE kinetics module for this definition -->

In the simulations, the input is a **step** of D dollars at time t_s, so the external reactivity is ρ_ext = D·β. A positive D is a power surge and a negative D shuts the reactor down. D is the *severity* knob for the divergence study.

## 3. Delayed neutrons

Some fission products (the **precursors**) are unstable. Each beta-decays into a nucleus that is excited enough to emit a neutron, seconds to minutes after the fission. These are the delayed neutrons.

Without them, power would change on the scale of the prompt generation time Λ = 10⁻⁴ s, far too fast for any mechanical controller. Because a small fraction β of neutrons are delayed, the average neutron lifetime is stretched and power changes slowly enough to be controlled. <!-- TODO: cite -->

The model groups the precursors into **six groups**, each with its own delayed fraction β_i and decay rate λ_i ([CR]). The groups range from a decay rate of 0.0124 s⁻¹ (slow) to 3.01 s⁻¹ (fast).

## 4. The point-kinetics equations

The model tracks **relative power** n (also called relative neutron density), where n = 1 is full power. The core is treated as a single point, with no spatial detail.

**Power:**

$$\frac{dn}{dt} = \frac{\rho - \beta}{\Lambda}\, n + \sum_{i=1}^{6} \frac{\beta_i}{\Lambda}\, c_i$$

The first term is prompt production minus loss; the second is delayed neutrons arriving from the precursors.

**Precursors** (relative to their steady-state values, so each starts at 1):

$$\frac{dc_i}{dt} = \lambda_i\,(n - c_i)$$

Each precursor group is fed by the power and decays at its own rate.

## 5. Thermal feedback

Power heats the reactor, and temperature changes reactivity. This is **feedback**.

The heat produced is P = P₀·n, where P₀ = 2500 MW is full power ([CR]). It is split:

- heat into the fuel: f_f · P
- heat into the coolant: (1 − f_f) · P

Two flows move heat around:

- fuel to coolant: Q_fc = Ω·(T_f − T_c)
- carried off by the coolant flow: Q_out = M·(T_l − T_e)

T_e is the coolant temperature entering the core, T_l is the temperature leaving it, and T_c = (T_l + T_e)/2 is the average coolant temperature. (The average is an assumption, since [CR] doesn't define T_c; it reproduces [CR]'s listed steady-state temperatures.)

The heat capacities μ_f and μ_c are the energy needed to raise the fuel or coolant by one kelvin:

$$\frac{dT_f}{dt} = \frac{f_f P - Q_{fc}}{\mu_f} \qquad\qquad \frac{dT_l}{dt} = \frac{(1-f_f)P + Q_{fc} - Q_{out}}{\mu_c}$$

**Feedback signs:** the fuel coefficient α_f is negative, so when power rises, the fuel heats up and reactivity falls, which pushes power back down. This is self-stabilizing. The coolant coefficient α_c is small and positive.

## 6. Iodine and xenon (the slow chain)

Fission also leaves behind tellurium-135, which decays into **iodine-135**, which decays (half-life about 6.6 h) into **xenon-135**, which decays (half-life about 9.2 h) into harmless products. The half-lives follow from the decay constants, ln 2 / λ ([DJ]).

Xenon-135 is a very strong neutron absorber (cross-section on the order of millions of barns, [DJ] [DOE] [MER]), so it acts as a **poison**: it adds negative reactivity.

Xenon is lost two ways: radioactive decay (rate λ_X) and absorbing a neutron, which is **burnout**. The burnout rate at full power is

$$b = \sigma_X\,\phi_0$$

where σ_X is the xenon absorption cross-section and φ₀ is the full-power neutron flux ([DJ], [MER]).

**Xenon and iodine equations** (relative to the full-power equilibrium, so both start at 1):

$$\frac{dI}{dt} = \lambda_I\,(n - I)$$

$$\frac{dX}{dt} = (\lambda_X + b)\,(f_X\, n + f_I\, I) - (\lambda_X + b\,n)\,X$$

Here f_I = γ_I/(γ_I+γ_X) is the share of xenon supply that comes from iodine decay (about 95%), and f_X = γ_X/(γ_I+γ_X) is the share produced directly by fission (about 5%). Check: at n = I = X = 1 both rates are zero, as they must be at equilibrium.

## 7. Total reactivity

All the feedback comes together in one equation:

$$\rho = \rho_{ext} + \alpha_f\,(T_f - T_{f,0}) + \alpha_c\,(T_c - T_{c,0}) - k_X\,(X - 1)$$

- ρ_ext is the scripted step (Section 2).
- The temperature terms are the feedback from Section 5.
- The xenon term is negative when X is above 1.

The constant k_X is the equilibrium xenon worth: the reactivity xenon removes at full power, about 2150 pcm for the parameters used here. It is derived from the model (see [PARAMETERS.md](PARAMETERS.md)).

The model starts at steady state, where every term is zero and ρ = 0.

## 8. What happens after a step

A reactivity step makes the power respond in two stages:

1. **Fast (seconds).** Power jumps to a new level and temperature feedback pulls it back toward the original, settling quickly.
2. **Slow (hours).** Xenon builds and burns off in response to the new power. Because the reactor must stay balanced, power follows xenon: after a positive step, xenon first dips, iodine rises, and xenon then overshoots, producing a damped oscillation over tens of hours. See the 48 h plot in the README.

At the end of the fast stage the reactivity terms nearly cancel, so power is "slaved" to xenon: power is set by what xenon is doing.

## 9. Why the model is stiff

The two stages above are about six orders of magnitude apart. The prompt mode decays with a rate of about 58 s⁻¹ (time constant about 0.017 s), while xenon evolves over hours (the xenon half-life is about 33,000 s).

A **stiff** system has fast and slow modes at once. An explicit method like Euler is stable only if its step h is smaller than about 2/|λ| for the fastest mode, which here means roughly h < 0.03 s, even though the interesting dynamics last for hours. That makes explicit methods wasteful, and for long runs, impractical. This is why the project plans an adaptive implicit (Rosenbrock) solver. The validation shows the same limit: Euler is stable at dt = 0.01 s and blows up at dt = 0.1 s.

## 10. What the model leaves out

- **No spatial detail.** A point model cannot show xenon oscillations that move across the core.
- **No control rods or boron.** The reactivity step stands in for them.
- **Published parameters, not a specific plant.** The values come from the papers in the references.
- **Single fuel, single energy group.** One thermal flux value, one cross-section.

## References

[See the main README](../README.md)