# 6×6 Unsigned Wallace-Tree Multiplier — Schematic to Verified Layout (SkyWater sky130)

**Course project, EE5311 Digital Integrated Circuits, IIT Madras (Oct–Nov 2026)**<br>
**Author:** Dipro Sen (EE26M064)

A full-custom 6×6 unsigned multiplier taken through the complete flow: schematic and test-bench, layout, DRC, LVS, parasitic extraction, and pre- and post-layout delay measurement.

📄 **Full report:** [`report/EE5311_final_project_report.pdf`](report/EE5311_final_project_report.pdf)

---

## Results at a glance

| Item | Result | Evidence |
|---|---|---|
| Transistor count | **1,006** (34 FA, 36 NAND2, 23 INV) | [LVS output](#3-layout-versus-schematic-netgen) |
| Magic DRC | **0 errors** | [screenshot](#2-design-rule-check-magic) |
| LVS (Netgen) | **Circuits match uniquely** — 1,006 devices, 517 nets | [`comp.out`](verification/lvs/comp.out), [screenshot](#3-layout-versus-schematic-netgen) |
| Exhaustive logic check (pre- **and** post-layout netlists) | **4,096 / 4,096 input pairs correct, 0 mismatches** | [script](verification/exhaustive_test/check_multiplier.py) |
| Delay to MSB (P11), pre-layout | **1.27 ns** (mean of rise/fall) | [ngspice output](#delay-pre--vs-post-layout) |
| Delay to MSB (P11), post-layout | **2.22 ns** (+74% from extracted R, C) | [ngspice output](#delay-pre--vs-post-layout) |

Technology: SkyWater sky130, VDD = 1.8 V, typical corner, 27 °C<br>
Tools: xschem, ngspice, Magic (layout, extraction, DRC), KLayout, Netgen (LVS)

---

## Architecture

```
a5..a0, b5..b0 → 36 × NAND2 → Stage 1 (12 FA) → Stage 2 (8 FA) → Stage 3 (6 FA) → 8-bit ripple vector merge (8 FA + 12 INV) → P11..P0
```

- **Partial products:** 36 NAND2 gates, so the partial products enter the tree complemented.
- **Wallace reduction:** 3 stages with 26 full adders in total. Full adders with one input tied to a rail act as half adders, so no separate half-adder cell is needed.
- **Single adder cell:** a 24-transistor inverting mirror full adder. Because the cell is **self-dual** (FA(Ā, B̄, C̄) = complement of FA(A, B, C)), signal polarity alternates from stage to stage. The tree is arranged so that operands meeting in an adder have the same polarity, and **only 23 small inverters** are needed in the whole design instead of one per adder output.
- **Vector merge:** an 8-bit ripple-carry chain whose polarity alternates column by column.

| Cell | Transistors | Instances | Devices |
|---|---|---|---|
| Mirror full adder (inverting) | 24 | 34 | 816 |
| NAND2 | 4 | 36 | 144 |
| Inverter | 2 | 23 | 46 |
| **Total** | | **93** | **1,006** |

---

## Schematics (xschem)

**Partial-product generation**
![Partial products](images/partial_products.png)

**Wallace stage 1**
![Stage 1](images/stage1.png)

**Wallace stages 2 and 3**
<p>
<img src="images/stage2.png" width="55%"> <img src="images/stage3.png" width="40%">
</p>

**Vector-merge (ripple-carry) row**
![Merge row](images/merge_row.png)

**Top level with test-bench**
![Top-level test-bench](images/top_testbench.png)

---

## Layout and verification

### 1. Layout
![Layout](images/layout.png)

### 2. Design-rule check (Magic)
![DRC clean](images/drc_clean.png)

### 3. Layout versus schematic (Netgen)
![LVS match](images/lvs_match.png)

### 4. Exhaustive logic-level check
Both the schematic netlist and the **post-layout extracted netlist** (with 2,900 parasitic wire resistors) were checked for all 64 × 64 = 4,096 input pairs, and the 12 outputs were compared with A × B.

| Netlist | Transistors | Input pairs | Mismatches | Shorts / floating outputs |
|---|---|---|---|---|
| `absolute_final.spice` (schematic) | 1,006 | 4,096 | **0** | 0 |
| `absolute_final_extracted.spice` (layout) | 1,006 | 4,096 | **0** | 0 |

Script: [`verification/exhaustive_test/check_multiplier.py`](verification/exhaustive_test/check_multiplier.py). It flattens the netlist to its 1,006 transistors, evaluates every input pair at switch level, and also checks that no output is ever shorted or floating.

---

## Delay: pre- vs post-layout

Test vector: A toggles 33 ↔ 37 with B = 62 (product 2046 ↔ 2294, so P11 toggles). The delay is measured with `.meas` from 50% of the input edge to 50% of `op_11`.

| | Pre-layout | Post-layout | Change |
|---|---|---|---|
| tpLH (output rise) | 1.324 ns | 2.092 ns | +58% |
| tpHL (output fall) | 1.226 ns | 2.356 ns | +92% |
| **tp (mean)** | **1.275 ns** | **2.224 ns** | **+74%** |

<p>
<img src="images/delay_pre_layout.png" width="48%"> <img src="images/delay_post_layout.png" width="48%">
</p>

**Post-layout transient** (input pulse in red, P11 in blue):
![Post-layout transient](images/post_layout_transient.png)

### Critical path
The critical path runs from a1/b3 through one NAND2, three Wallace sum stages and the full 8-FA ripple chain to z11. In a relative gate-delay model the ripple chain accounts for about 60% of the path.

![Critical path](images/critical_path.png)

---

## Repository layout

```
├── report/            Final project report (PDF)
├── schematic/         xschem schematics (.sch)
├── layout/            GDS layout (absolute_final.gds)
├── netlist/           Pre-layout and extracted SPICE netlists
├── simulation/        ngspice test-bench
├── verification/
│   ├── lvs/           Netgen comp.out
│   └── exhaustive_test/  Exhaustive logic-check script
└── images/            Figures used in this README
```

## Reproducing the results

Requires the sky130 PDK (set `PDK_ROOT`), xschem, ngspice, Magic and Netgen.

```bash
# DRC
magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc layout/absolute_final.gds
#   then in Magic: drc check; drc count

# LVS
netgen -batch lvs "netlist/absolute_final_extracted.spice absolute_final" "netlist/absolute_final.spice absolute_final" \
       $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl verification/lvs/comp.out

# Post-layout delay: .control block listed in Appendix B of the report

# Exhaustive logic check
python3 verification/exhaustive_test/check_multiplier.py netlist/absolute_final.spice
```

## Possible improvements
- Replace the ripple-carry merge with a carry-select or carry-lookahead adder, since the ripple chain dominates the critical path.
- Up-size the full adders in the carry chain (all FAs currently use W = 0.42 µm).
- Confirm the worst-case delay in SPICE using the critical input transitions identified in the report (Table 8).

## References
1. C. S. Wallace, "A suggestion for a fast multiplier," *IEEE Trans. Electronic Computers*, EC-13(1), 1964.
2. N. Weste and D. Harris, *CMOS VLSI Design*.
3. J. Rabaey, A. Chandrakasan and B. Nikolić, *Digital Integrated Circuits*.
4. [SkyWater SKY130 PDK documentation](https://skywater-pdk.readthedocs.io)
