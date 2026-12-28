# Contributing to ATC300 research

We welcome independent tests, corrections and public technical references. Open an [issue](https://github.com/trayracord1-dotcom/bmw-atc300-research/issues) or submit a pull request. A single counterexample with a clear method can be enough to improve the model.

## Questions we would like to resolve

1. **DDE torque reference.** Which losses and auxiliary loads are included in the reported engine torque? Describe how you checked it against converter input torque.
2. **DSC and VGSG scaling.** Compare CAN 0x0BB with 21 08, and DSC 21 04 with VGSG 21 09. Specify byte order, scaling and timing uncertainty.
3. **Clutch slip and holding.** Compare MK_IST with independently measured front propshaft torque on a test rig. Include the relative speed, torque direction, temperature range and uncertainty.
4. **Mathematical checks.** Provide a synthetic input, expected result and minimal test. Cases close to M = T/2 and changes in gear or WK are especially useful.

## Reporting a result

Include the vehicle family, drivetrain variant, signal names, units, sampling method, assumptions and a short table of aggregate results. Explain how you screened transient conditions and estimated measurement uncertainty. Link to public sources where possible.

Use existing observations or controlled bench data. Share synthetic examples and anonymized summaries only. Keep personal details, VINs, serial numbers, raw logs, firmware, diagnostic files and restricted documentation private.
