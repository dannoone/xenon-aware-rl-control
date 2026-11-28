# Parameters

Every number in `make_params()` (`src/reactor.hxx`), with its unit and source. Physical constants come from published work. Derived constants are computed from them in code.

**Source keys:** [CR] Chen & Ray 2020, [DJ] Djaroum et al. 2023, [MER] Mercier et al. 2020, [DOE] DOE Fundamentals Handbook. Full citations are in the [README](../README.md#references).

## Physical Constants

<h3 align="center"><u>Kinetics</u></h3>
<div align="center">
  <table>
    <tr>
      <th>Symbol</th>
      <th>Meaning</th>
      <th>Value</th>
      <th>Unit</th>
      <th>Source</th>
    </tr>
    <tr>
      <td align="center">&Lambda;</td>
      <td>prompt neutron generation time</td>
      <td>1.0e-4</td>
      <td>s</td>
      <td>[CR]</td>
    </tr>
  </table>
</div>

<h3 align="center"><u>Delayed Neutron Groups</u></h3>
<div align="center">
  <table>
    <tr>
      <th>Group i</th>
      <th>&beta;<sub>i</sub> (delayed fraction)</th>
      <th>&lambda;<sub>i</sub> (decay rate, 1/s)</th>
      <th>Source</th>
    </tr>
    <tr><td align="center">1</td><td>0.000215</td><td>0.0124</td><td>[CR]</td></tr>
    <tr><td align="center">2</td><td>0.001424</td><td>0.0305</td><td>[CR]</td></tr>
    <tr><td align="center">3</td><td>0.001274</td><td>0.111</td><td>[CR]</td></tr>
    <tr><td align="center">4</td><td>0.002568</td><td>0.301</td><td>[CR]</td></tr>
    <tr><td align="center">5</td><td>0.000748</td><td>1.14</td><td>[CR]</td></tr>
    <tr><td align="center">6</td><td>0.000273</td><td>3.01</td><td>[CR]</td></tr>
  </table>
</div>

<h3 align="center"><u>Thermal Model</u></h3>
<div align="center">
  <table>
    <tr>
      <th>Symbol</th>
      <th>Meaning</th>
      <th>Value</th>
      <th>Unit</th>
      <th>Source</th>
    </tr>
    <tr>
      <td align="center">P<sub>0</sub></td>
      <td>nominal thermal power</td>
      <td>2500</td>
      <td>MW</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">f<sub>f</sub></td>
      <td>fraction of fission heat deposited into fuel</td>
      <td>0.98</td>
      <td>-</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">&mu;<sub>f</sub></td>
      <td>fuel heat capacity</td>
      <td>26.3</td>
      <td>MW*s/K</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">&mu;<sub>c</sub></td>
      <td>coolant heat capacity</td>
      <td>70.5</td>
      <td>MW*s/K</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">&Omega;</td>
      <td>fuel-to-coolant heat transfer</td>
      <td>6.53</td>
      <td>MW/K</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">M</td>
      <td>coolant flow x heat capacity</td>
      <td>92.8</td>
      <td>MW/K</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">T<sub>e</sub></td>
      <td>coolant inlet temperature</td>
      <td>563.15</td>
      <td>K</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">&alpha;<sub>f</sub></td>
      <td>fuel reactivity feedback</td>
      <td>-5.0e-5</td>
      <td>1/K</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">&alpha;<sub>c</sub></td>
      <td>coolant reactivity feedback</td>
      <td>+1.0e-5</td>
      <td>1/K</td>
      <td>[CR]</td>
    </tr>
  </table>
</div>

<h3 align="center"><u>Iodine & Xenon</u></h3>
<div align="center">
  <table>
    <tr>
      <th>Symbol</th>
      <th>Meaning</th>
      <th>Value</th>
      <th>Unit</th>
      <th>Source</th>
    </tr>
    <tr>
      <td align="center">&gamma;<sub>I</sub></td>
      <td>I-135 fission yield (incl. Te-135 parents)</td>
      <td>0.059</td>
      <td>-</td>
      <td>[DJ]</td>
    </tr>
    <tr>
      <td align="center">&gamma;<sub>X</sub></td>
      <td>Xe-135 fission yield</td>
      <td>0.003</td>
      <td>-</td>
      <td>[DJ]</td>
    </tr>
    <tr>
      <td align="center">&lambda;<sub>I</sub></td>
      <td>I-135 decay rate</td>
      <td>2.9e-5</td>
      <td>1/s</td>
      <td>[DJ]</td>
    </tr>
    <tr>
      <td align="center">&lambda;<sub>X</sub></td>
      <td>Xe-135 decay rate</td>
      <td>2.1e-5</td>
      <td>1/s</td>
      <td>[DJ]</td>
    </tr>
    <tr>
      <td align="center">&sigma;<sub>X</sub></td>
      <td>Xe-135 absorption cross-section</td>
      <td>3.0e-18</td>
      <td>cm<sup>2</sup></td>
      <td>[DJ]</td>
    </tr>
    <tr>
      <td align="center">&phi;<sub>0</sub></td>
      <td>full-power neutron flux (PWR fuel-pin average)</td>
      <td>3.7e13</td>
      <td>n/cm<sup>2</sup>/s</td>
      <td>[MER]</td>
    </tr>
    <tr>
      <td align="center">&nu;</td>
      <td>neutrons per fission (U-235 thermal)</td>
      <td>2.42</td>
      <td>-</td>
      <td>[DOE]</td>
    </tr>
  </table>
</div>

## Derived Constants

Computed in `make_params()` from the constants above.

<h3 align="center"><u>Derived</u></h3>
<div align="center">
  <table>
    <tr>
      <th>Symbol</th>
      <th>Meaning</th>
      <th>Formula</th>
      <th>Value</th>
      <th>Unit</th>
      <th>Source</th>
    </tr>
    <tr>
      <td align="center">&beta;</td>
      <td>total delayed-neutron fraction</td>
      <td>&Sigma; &beta;<sub>i</sub></td>
      <td>0.006502</td>
      <td>-</td>
      <td>sum of [CR] values; [CR] lists the same total</td>
    </tr>
    <tr>
      <td align="center">T<sub>l0</sub></td>
      <td>steady-state coolant outlet temperature</td>
      <td>T<sub>e</sub> + P<sub>0</sub>/M</td>
      <td>590.09</td>
      <td>K</td>
      <td>steady-state energy balance of [CR]; matches [CR] T<sub>l</sub>(0)</td>
    </tr>
    <tr>
      <td align="center">T<sub>c0</sub></td>
      <td>steady-state average coolant temperature</td>
      <td>&frac12;(T<sub>l0</sub> + T<sub>e</sub>)</td>
      <td>576.62</td>
      <td>K</td>
      <td>my definition; reproduces [CR] T<sub>f</sub>(0) (see Notes)</td>
    </tr>
    <tr>
      <td align="center">T<sub>f0</sub></td>
      <td>steady-state fuel temperature</td>
      <td>T<sub>c0</sub> + f<sub>f</sub>P<sub>0</sub>/&Omega;</td>
      <td>951.81</td>
      <td>K</td>
      <td>steady-state energy balance of [CR]; matches [CR] T<sub>f</sub>(0)</td>
    </tr>
    <tr>
      <td align="center">b</td>
      <td>Xe-135 burnout rate at full power (chance per second an atom absorbs a neutron)</td>
      <td>&sigma;<sub>X</sub> &middot; &phi;<sub>0</sub></td>
      <td>1.11e-4</td>
      <td>1/s</td>
      <td>cross-section x flux; inputs from [DJ], [MER]</td>
    </tr>
    <tr>
      <td align="center">f<sub>I</sub></td>
      <td>share of Xe-135 supply from I-135 decay</td>
      <td>&gamma;<sub>I</sub> / (&gamma;<sub>I</sub> + &gamma;<sub>X</sub>)</td>
      <td>0.9516</td>
      <td>-</td>
      <td>yields from [DJ]</td>
    </tr>
    <tr>
      <td align="center">f<sub>X</sub></td>
      <td>share of Xe-135 supply directly from fission</td>
      <td>&gamma;<sub>X</sub> / (&gamma;<sub>I</sub> + &gamma;<sub>X</sub>)</td>
      <td>0.0484</td>
      <td>-</td>
      <td>yields from [DJ]</td>
    </tr>
    <tr>
      <td align="center">k<sub>X</sub></td>
      <td>reactivity removed per unit of relative Xe-135</td>
      <td>(&gamma;<sub>I</sub> + &gamma;<sub>X</sub>)/&nu; &middot; b/(&lambda;<sub>X</sub> + b)</td>
      <td>0.02154</td>
      <td>-</td>
      <td>derived (see Notes); no paper gives it directly</td>
    </tr>
  </table>
</div>

## State Variables

The `State` array holds 11 doubles.

<h3 align="center"><u>State</u></h3>
<div align="center">
  <table>
    <tr>
      <th>Index</th>
      <th>Symbol</th>
      <th>Meaning</th>
      <th>Steady-state value</th>
      <th>Source</th>
    </tr>
    <tr>
      <td align="center">0</td>
      <td align="center">n<sub>r</sub></td>
      <td>relative power (1 = full power)</td>
      <td>1</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">1 - 6</td>
      <td align="center">c<sub>1</sub> - c<sub>6</sub></td>
      <td>relative precursor concentration, groups 1 - 6</td>
      <td>1</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">7</td>
      <td align="center">T<sub>f</sub></td>
      <td>fuel temperature (K)</td>
      <td>951.81</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">8</td>
      <td align="center">T<sub>l</sub></td>
      <td>coolant outlet temperature (K)</td>
      <td>590.09</td>
      <td>[CR]</td>
    </tr>
    <tr>
      <td align="center">9</td>
      <td align="center">I</td>
      <td>relative I-135 (1 = full-power equilibrium)</td>
      <td>1</td>
      <td>[DJ] model (normalized here, not in [DJ])</td>
    </tr>
    <tr>
      <td align="center">10</td>
      <td align="center">X</td>
      <td>relative Xe-135 (1 = full-power equilibrium)</td>
      <td>1</td>
      <td>[DJ] model (normalized here, not in [DJ])</td>
    </tr>
  </table>
</div>

## Inputs & Numerical Settings

<h3 align="center"><u>Scenario & Solver</u></h3>
<div align="center">
  <table>
    <tr>
      <th>Symbol</th>
      <th>Meaning</th>
      <th>Unit</th>
      <th>Source</th>
    </tr>
    <tr>
      <td align="center">D</td>
      <td>reactivity step size in dollars; &rho;<sub>ext</sub> = D &middot; &beta; after t<sub>s</sub> (the severity knob)</td>
      <td>$</td>
      <td>this project</td>
    </tr>
    <tr>
      <td align="center">t<sub>s</sub></td>
      <td>time the step is applied</td>
      <td>s</td>
      <td>this project</td>
    </tr>
    <tr>
      <td align="center">t<sub>end</sub></td>
      <td>simulation length</td>
      <td>s</td>
      <td>this project</td>
    </tr>
    <tr>
      <td align="center">dt</td>
      <td>fixed time step (command-line argument)</td>
      <td>s</td>
      <td>this project; checked by the convergence and stiffness tests</td>
    </tr>
  </table>
</div>

## Notes

**Source of the values.** Kinetics and thermal values were checked against the published tables: [CR] Table 1 lists every kinetics and thermal value above, plus T<sub>l</sub>(0) = 590.09 K, T<sub>f</sub>(0) = 951.81 K and the total &beta; = 0.006502. The xenon yields, decay rates and &sigma;<sub>X</sub> come from [DJ] Table 2, &phi;<sub>0</sub> from [MER] Section 3, and &nu; from the [DOE] handbook.

**T<sub>c</sub> definition.** [CR] does not define the average coolant temperature. The model uses &frac12;(T<sub>l</sub> + T<sub>e</sub>), which reproduces [CR]'s listed T<sub>f</sub>(0) and T<sub>l</sub>(0) exactly, so as to be consistent with their table.

**&sigma;<sub>X</sub> varies across sources.** [DJ] gives 3.0e-18 cm<sup>2</sup>, [MER] 2e-18, and [DOE] 2.6e-18. The model uses [DJ] because it takes the rest of the xenon block from there. It enters the model through the Xe-135 burnout rate (b = &sigma;&phi;.)

**&phi;<sub>0</sub>.** [MER] gives 3.7e13 n/cm<sup>2</sup>/s as the average thermal flux in PWR fuel pins. [DOE] says thermal power reactors are normally limited to about 5e13, so the value sits under that ceiling.

**PWR**: Stands for Pressurized Water Reactor, the most common type of commercial nuclear power reactor. 
* Water acts as both the coolant to carry heat away from the fuel, and the moderator to slow neutrons down so they're more likely to cause fission. 
* Water kept under high pressure, so it stays a liquid instead of boiling off at high temperatures
* Two loops: hot primary water flows through a steam generator and heats a secondary loop, in which the secondary water boils to steam and spins the turbine to generate electricity.


**Where k<sub>X</sub> comes from.** No source gives it. At full-power equilibrium, X<sub>eq</sub> = (&gamma;<sub>I</sub> + &gamma;<sub>X</sub>)&Sigma;<sub>f</sub>&phi;<sub>0</sub> / (&lambda;<sub>X</sub> + &sigma;<sub>X</sub>&phi;<sub>0</sub>), and the reactivity xenon removes is approximately &sigma;<sub>X</sub>X<sub>eq</sub> / (&nu;&Sigma;<sub>f</sub>). The fission cross-section &Sigma;<sub>f</sub> cancels, leaving the formula in the table.