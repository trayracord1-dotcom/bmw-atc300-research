# BMW xDrive ATC300 · Torque split research

[Sources](SOURCES.md) · [Contributing](CONTRIBUTING.md) · [Python example](display.py)

How much torque reaches the front propshaft of a BMW E60 or E61? This study examines what can be inferred from DSC8+, VGSG90 and ZF 6HP signals. It includes a simple model for displaying estimated axle shares and a physical model for evaluating the uncertainty of those estimates.

**Help us validate the model.** We welcome contributions from drivetrain engineers, BMW diagnostic specialists and researchers working with test rigs. Please share a public reference, a reproducible calculation or an anonymized summary in [GitHub Issues](https://github.com/trayracord1-dotcom/bmw-atc300-research/issues). The most useful evidence would be a comparison of MK_IST with independently measured shaft torque during slip and static engagement.

## Display model

Let T be positive torque at the transfer case input, downstream of the torque converter and gearbox. Let M be the valid MK_IST locking torque in Nm. The model assumes equal demand on both axles and treats M as nominal clutch capacity.

    F = min(T / 2, M)
    R = T − F
    Front (%) = round_half_up(100 × F / T)
    Rear (%) = 100 − Front (%)

When M reaches half the input torque, the model displays 50/50. Below that threshold, the front share decreases in proportion to M at fixed T. Missing or invalid inputs yield no estimate. A valid zero reading gives 0/100. Integer percentages describe the display resolution. The accuracy of the physical torque estimate remains unverified.

![Front and rear shares versus M/T](split.svg)

| T (Nm) | M (Nm) | Front / rear (%) |
|---:|---:|---:|
| 253 | 418 | 50/50 |
| 253 | 126.5 | 50/50 |
| 253 | 100 | 40/60 |
| 253 | 95 | 38/62 |
| 200 | 75 | 38/62 |
| 200 | 0 | 0/100 |

The 50% front ceiling is a modelling choice. BMW describes 40/60 for normal driving with minimal clutch slip and changes in distribution with available traction. The front axle can receive more than half of the torque under static engagement. [BMW ST608, E60/E61](https://bmwtechinfo.bmwgroup.com/tech_training_manual/ST608%20xDrive%20Dynamics.pdf#page=56)

## Mechanical layout and input torque

![Simplified ATC300 torque paths](driveline.svg)

The input is permanently connected to the rear branch. A multi-plate clutch connects the front branch through two external gear meshes. The catalog tooth counts of 41, 75 and 41 give the same direction of rotation and an ideal torque ratio of K_ref = (75/41) × (41/75) = 1 from the clutch to the front propshaft. [BMW ST608, ATC300 layout](https://bmwtechinfo.bmwgroup.com/tech_training_manual/ST608%20xDrive%20Dynamics.pdf#page=53) · [Drive gear](https://maktrans.net/DRVG-ATC-300) · [Idler](https://maktrans.net/IDLERG-ATC-300) · [Output gear](https://maktrans.net/FA-GEAR-ATC300)

Under steady positive traction, T = T_turbine × i_gear × η_gearbox. The 6HP profile used in this study has forward ratios of 4.171, 2.340, 1.521, 1.143, 0.867 and 0.691. Check the selected gear against the turbine-to-output speed ratio. DDE reports a calculated engine torque. Its equivalence to net converter input torque T_net requires independent verification.

| Converter lock-up clutch (WK) | Gearbox input torque model |
|---|---|
| Locked | T_net when pump and turbine speeds are close |
| Open | T_net × TR(s) |
| Controlled slip | T_net + (TR(s) − 1) × (n_pump / K(s))² |

Here s = n_turbine / n_pump. TR is the torque ratio and K is the pump capacity factor in consistent units. With controlled slip the pump contribution must be between zero and T_net. The calculation requires the correct converter maps, gearbox efficiency and time-aligned signals.

## DSC request and VGSG feedback

DSC8+ uses accelerator position, engine torque and speed, vehicle speed, gear and steering angle. It also accounts for differences in tyre circumference, traction and vehicle dynamics. [BMW E60, Pilot control](https://share.qclt.com/bmw%E8%B5%84%E6%96%99/ICT/English/Participant_manual/mfp-tnu_e60mu_en.pdf#page=41)

| Diagnostic signal | Interpretation |
|---|---|
| MK_SOLL, 21 08 | Requested locking torque S = U16 BE × 10/256 Nm |
| MK_IST, 21 09 | Set locking torque M = U16 BE × 10/256 Nm |
| DSC STATUS_CAN, 21 04 | KUPPLUNG is labelled MK_IST. The DSC scaling requires verification. |

In the analysed SP-Daten 67.1 versions, DXC860 transmits a four-byte CAN frame with ID 0x0BB. VGSG90 uses the first three bytes. In its normal receive path, U = B0 + 256 × B1. The 21 08 response returns U in big-endian order. The internal conversion gives floor(5U/16) in units of 1/8 Nm. The meaning of the fourth byte and the DSC demand maps remain open questions.

Use M − S to examine tracking and S/T to express the request relative to input torque. During forward slip, if requested capacity equals target friction torque, the equivalent requested front share is 100 × S/T for 0 ≤ S ≤ T. Under static engagement S/T describes the size of the request relative to the input.

## How VGSG90 calculates MK_IST

An inverse map converts corrected actuator position to torque. On the positive branch the controller interpolates between adjacent angle codes y and torque codes x using integer arithmetic.

    u = 16 × angle_in_degrees + correction
    t8 = x[i] + floor((u − y[i]) × (x[i+1] − x[i]) / (y[i+1] − y[i]))
    M = floor(16 × t8 / 5) × 10/256

Of 15 resistor classes, C, H and N with scale 1.000 fit the archive. Using one stable pair as a reference gives a calculated start of the positive branch at 135.5°. The 1400 Nm target lies near 196.78°, beyond the recorded angular range. The two adjacent codes give 1399.375 and 1401.375 Nm. The map slope varies from 2.46 to 32.08 Nm per degree. At M ≈ 154.73 Nm the calculated travel is 31.52% of the reference range and the torque is 11.05% of the scale.

The controller selects one of two position corrections. In the regular adaptation path the step limit varies from 10° to 0.25° with the mileage index. When enabled, the mileage correction spans −0.6875° to +0.5625° and the temperature correction spans −0.375° to +0.8125°. Both are included in the calibration.

During the reference run the controller integrates an internal current signal over actuator travel and subtracts background resistance and a dynamic term. Diagnostic current 21 02 has a resolution of 0.1 A and a separate processing path. Estimating clamp force from current requires motor characteristics, losses and the cam lift profile. [BMW ST608, reference run](https://bmwrepairguide.com/virtual-library/technical-training/ST608%20xDrive%20Dynamics.pdf#page=28)

For quasi-static motion, axial force F_axial = η × M_drive / (dh/dθ), where h is pack displacement and θ is the angle in radians on the same shaft as M_drive. Clutch capacity C ≈ z × μ × F_axial × R_eff. With 12 friction interfaces, μ = 0.1 and a radius of 50–67.175 mm, a capacity of 154.73 Nm would require 1.92–2.58 kN. The radii are based on repair kit dimensions. Actual contact geometry and friction are unknown. Inferring force from M and then using that force to estimate C would be circular. [Multi-plate clutch mechanics](https://mechanics.ju.se/MachineElements/brakes-clutches.html) · [ATC300 kit](https://maktrans.net/komplekt-stalnyh-c-vosstanovlennoj-shagrenju-i-frikcionnyh-diskov-sceplenija-razdatochnyh-korobok-bmw-atc300-atc400-7-stalnyh-diskov-6-frikcionnyh-diskov-atc-ref-7s6f-1)

## Clutch state and physical torque

Commands 5, 10 and 16 increase, decrease and hold the setting. Special sequence 55 uses a 1400 Nm target. The controller tolerance is 26.25 Nm at a target of 418 Nm and zero at 1400 Nm. The comparison variable can contain the angle-based estimate or a copy of the target. A mechanical lock requires independent evidence from shaft motion under load.

Convert all four DSC wheel speeds to rpm using effective rolling radii. Multiply each axle mean by its final drive ratio. The relative speed is Δn = n_rear − K_ref × n_front. Account for cornering, quantization and timing uncertainty. A positive Δn above the uncertainty band with confirmed clutch engagement supports forward slip.

| State | Positive traction without circulating power |
|---|---|
| OPEN | 0/100 when residual drag is negligible |
| SLIPPING | F = k × M for forward slip with independently calibrated k |
| LOCKED | F + R = T and 0 ≤ F ≤ min(T, C). The reaction depends on axle loads. |
| UNKNOWN | Share unavailable |

During slip, k = F/M requires an independent front torque measurement. Under static engagement this ratio varies with load. For intervals of T and M during forward slip, the front fraction ranges from k_min × M_min / T_max to k_max × M_max / T_min. A verified capacity limit C < T_min provides an upper bound C/T_min. The physical estimator uses ESTIMATED, UPPER_BOUND and UNAVAILABLE. It reports a single pair only when the interval rounds consistently.

One locked-clutch scenario on a straight, level road uses f = f_static − h × a/(L × g) + b/T. Here h is centre-of-mass height, L is wheelbase, a is longitudinal acceleration and b is a torque bias in Nm. This assumes traction proportional to normal loads. [KAIST, sections 3–5](https://acl.kaist.ac.kr/wp-content/uploads/2021/10/2016FISITA_JHJ.pdf)

## Evidence and limitations

- The archive contains 2,669 requests and 2,659 feedback readings. All 41 distinct positive request codes fit a candidate step of about 0.91564 Nm. The diagnostic decoding scale remains 10/256.
- Among 1,706 SOLL–IST–SOLL triplets spanning up to 500 ms, 27 had matching requests above 100 Nm. M − S ranged from −0.742 to +9.648 Nm. The largest relative discrepancy was 3.24% in this sample. At zero request, M reached 1.484 Nm.
- The inverse map reproduced all 67 positive observations bracketed by equal M readings. They represent six distinct pairs, only one above 2 Nm. A further 33 Probe readings fit the map.
- Four Probe P2 windows had estimated input torque of 40.09–146.62 Nm with M = 154.73 Nm. The display model gives 50/50 in all four. Even with C = M and a locked clutch, the capacity constraint alone allows front fractions of 0–100%. The two windows with wheel data showed rear minus front mean speeds of −0.1125 and −0.225 km/h. Radius and timing uncertainty prevent a reliable slip direction estimate.
- Of 15 legacy observations with positive DDE torque and WK = 2 in the same recorded second, five gave M < T. Only one retained the same gear and WK at adjacent samples. DDE torque changed rapidly in that case. The 38.97% ratio occurred near a gear change.

The archive lacks synchronized S and verified T, as well as independent propshaft torque measurements. A physical validation needs simultaneous measurements of input and branch torques, speeds on both sides of the clutch and control state. For display validation, stable windows on both sides of T/2 are particularly useful.

## Reproduce the calculation

Run `python display.py` with Python 3. The example uses the standard library and synthetic inputs. See [Contributing](CONTRIBUTING.md) for ways to help.
