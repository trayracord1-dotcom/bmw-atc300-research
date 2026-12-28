# Sources and methods

- [BMW ST608, E60/E61](https://bmwtechinfo.bmwgroup.com/tech_training_manual/ST608%20xDrive%20Dynamics.pdf#page=56)
- [BMW ST608, ATC300 layout](https://bmwtechinfo.bmwgroup.com/tech_training_manual/ST608%20xDrive%20Dynamics.pdf#page=53)
- [Drive gear](https://maktrans.net/DRVG-ATC-300)
- [Idler](https://maktrans.net/IDLERG-ATC-300)
- [Output gear](https://maktrans.net/FA-GEAR-ATC300)
- [BMW E60, Pilot control](https://share.qclt.com/bmw%E8%B5%84%E6%96%99/ICT/English/Participant_manual/mfp-tnu_e60mu_en.pdf#page=41)
- [BMW ST608, reference run](https://bmwrepairguide.com/virtual-library/technical-training/ST608%20xDrive%20Dynamics.pdf#page=28)
- [Multi-plate clutch mechanics](https://mechanics.ju.se/MachineElements/brakes-clutches.html)
- [ATC300 kit](https://maktrans.net/komplekt-stalnyh-c-vosstanovlennoj-shagrenju-i-frikcionnyh-diskov-sceplenija-razdatochnyh-korobok-bmw-atc300-atc400-7-stalnyh-diskov-6-frikcionnyh-diskov-atc-ref-7s6f-1)
- [KAIST, sections 3–5](https://acl.kaist.ac.kr/wp-content/uploads/2021/10/2016FISITA_JHJ.pdf)
- [Texas Instruments TMS470R1x CAN reference, section 11.3](https://www.ti.com/lit/ug/spnu197e/spnu197e.pdf#page=70)

## Local evidence

The study uses BMW E60 SP-Daten 67.1, the diagnostic descriptions VGSG90, DSC_60PP and DXC8_P, and aggregate results from recorded observations. Synthetic responses were used to check diagnostic field layout and scaling. The installed software version and physical measurement errors require independent verification.

| Check | Method |
|---|---|
| CAN 0x0BB | Compare the DXC860 transmit descriptor with the VGSG90 receive table and the 21 08 handler. |
| MK_IST | Compare inverse interpolation from actuator angle against the diagnostic word. |
| Tracking | Select SOLL–IST–SOLL triplets from one connection with matching outer readings and a span of at most 500 ms. |
| Locked torque | Compare the feasible reaction interval with an explicit load-transfer scenario. |
| Display | Test the M/T = 0.5 threshold, rounding, invalid data and valid zero torque. |

The published example uses synthetic inputs. The external references provide mechanical context and signal descriptions. The software analysis and aggregate observations are original research.
