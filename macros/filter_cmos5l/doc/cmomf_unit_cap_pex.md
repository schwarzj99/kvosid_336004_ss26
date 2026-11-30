# cmomf unit capacitors: PEX check of the model (SG13CMOS5L)

Date 2026-11-30. All runs: TT, the cap_cmomf PCell from the PDK (KLayout SG13_dev library, Metal1–Metal4), extracted with
kpex 0.6.8 (Magic, 2.5D analytical, FasterCap 3D) and cross-checked with Palace. Scripts and raw data:
[scripts/pex/](../scripts/pex/).

## Summary

- The cmomf model (`C = 1.287 fF/µm² · w·l`) gets the **area density right** (fit: 1.27–1.29 fF/µm²), but it has
  **no edge term**. Every engine sees an edge loss of about **−0.40 fF per µm of perimeter**:

  $$C_u \approx k\,a^2 + p \cdot 4a, \qquad k \approx 1.28\ \mathrm{fF/\mu m^2}, \quad p \approx -0.40\ \mathrm{fF/\mu m}$$

  For a quick estimate: $C_u \approx 1.287\,a^2 - 1.6\,a$ (fF, $a$ in µm).
- The chosen unit (a = 19.71 µm, model value 500 fF) is really **461 fF (FasterCap) / 469 fF (Magic)**, i.e. **−6 to −8 %**.
- **Arrays of units add almost nothing**: 2×2 = 4 units +0.2 %, 3×3 = 9 units +0.03 %.
- **Ratios stay exact with unit caps**, because every unit has the same relative error. A single large C1 (−1.6 %) next to a
  single-unit C2 (−6 %) would put C1/C2 off by about 5 %. With units, only the absolute value shifts (f₋₃dB up by about 6–8 %).
- **Spacing s between units hardly matters** (mirrored layout, see below): 0.25–4 µm changes C by 0.1 %, but the substrate
  capacitance goes up by 15 % and the area grows. **Recommendation: s = 0.25–0.5 µm**, DRC clean from 0.25 µm.
- **Substrate:** about 8–14 fF per node and unit (2–3 % of C). It is not in the model. At net3/net2 it adds directly to C1.

## Unit cell, PLUS–MINUS

| unit a | model | Magic | 2.5D | FasterCap | Palace | deviation (FasterCap) |
|---|---|---|---|---|---|---|
| 5 µm | 32.2 fF | 24.13 | 24.04 | 24.16 (1 % tol.) / 24.43 | 27.9 (mesh not converged) | −25 % |
| 10 µm | 128.7 fF | 112.31 | 110.81 | 110.34 | – | −14 % |
| 19.71 µm | 500.0 fF | 469.21 | 462.48 | 460.78 | – | −8 % |

Substrate capacitance per node (PLUS or MINUS to substrate):

| unit a | Magic | 2.5D | FasterCap (sum of both entries) |
|---|---|---|---|
| 5 µm | 2.7 fF | 2.8 fF | 1.8–2.0 fF |
| 10 µm | 6.3 fF | 6.4 fF | 4.8 fF |
| 19.71 µm | 16.8 fF | 17.3 fF | 13.6–13.8 fF |

Fit $C = k a^2 + 4 p a$ over the three sizes:

| engine | k [fF/µm²] | p [fF/µm] | relative edge error at a = 15 / 20 / 25 / 30 µm |
|---|---|---|---|
| FasterCap | 1.267 | −0.400 | −8.3 / −6.2 / −5.0 / −4.1 % |
| Magic | 1.293 | −0.421 | −8.7 / −6.5 / −5.2 / −4.4 % |

Rule of thumb: units below about 10 µm lose a lot; 15–25 µm is a good range, 19.71 µm fits.

## Arrays and spacing

Layout ([gen_cmomf_array.py](../scripts/pex/gen_cmomf_array.py)): odd columns are mirrored in x and odd rows in y, so
in every gap both edges belong to the **same net**. The facing bars are bridged in Metal4; one TopMetal1 strap per bridged
gap (TopVia1 on every bridge) connects them; PLUS bus below, MINUS bus above the array.

3×3 array of 19.71 µm units, Magic, DRC without density rules:

| s | C PLUS–MINUS | substrate (PLUS) | bounding box | DRC |
|---|---|---|---|---|
| 0.25 µm | 4224.1 fF | 117.5 fF | 61.7 × 67.6 µm | clean |
| 0.5 µm | 4223.5 fF | 119.4 fF | 62.2 × 68.1 µm | clean |
| 1 µm | 4222.4 fF | 122.6 fF | 63.2 × 69.1 µm | clean |
| 2 µm | 4221.3 fF | 127.6 fF | 65.2 × 71.1 µm | clean |
| 4 µm | 4220.0 fF | 135.0 fF | 69.2 × 75.1 µm | clean |

Reference: 9 × single unit (Magic) = 4222.9 fF.

Layout rules found along the way:
- **Lower bound for s:** the TopVia1 enclosure needs a Metal4 bridge width of s + 0.4 µm ≥ 0.62 µm, so s ≥ 0.22 µm.
- **Connect only via the bars:** do not bridge the edge fingers between rows. That creates a wide line next to a
  0.21 µm gap and violates M4.e (0.24 µm). It is not needed either, because every unit already hangs on the straps through its bars.
- **Edge geometry depends on a:** edge finger 0.385 µm at a = 10 µm, 0.32 µm at 19.71 µm; bar end gap 0.595 / 0.53 µm;
  bar width 0.2 µm. Read it from the PCell instead of hard-coding it.
- **Magic cell names:** no dot in the name, or Magic fails to load the cell.

## Palace

gds2palace (driven, one in-plane lumped port at TopMetal1 between the buses, R = 1 kΩ), stackup
`SG13CMOS5L_200um.xml` (same heights and thicknesses as the kpex stack, εr = 4.1/6.6). C = Im(Y11)/ω at 0.5 and 1 GHz.

| mesh (refined_cellsize) | nodes | runtime (8 MPI) | memory | C |
|---|---|---|---|---|
| 0.3 µm | 14.1k | 122 s | 5.3 GB | 28.08 fF |
| 0.2 µm | 21.1k | 94 s | 8.6 GB | 27.86 fF |

Interpretation: FEM converges from above. With about 100 nodes per finger there is hardly an element in the 0.21 µm gaps,
and gmsh barely refined from 0.3 to 0.2 µm. The 27.9 fF is therefore an upper bound and not converged. Palace also measures
the series path via the substrate (about 1 fF). FasterCap is converged: at 1 % instead of 5 % tolerance and a 5× finer mesh it
changes by < 1.2 %. **A converged Palace result (adaptive mesh refinement, ≥ 20 GB) is still open → uni server.**

Practical notes:
- `settings['no_gui'] = True`, otherwise gds2palace opens the gmsh window and waits.
- In the IIC-OSIC-TOOLS container, mpirun hangs until `HWLOC_COMPONENTS=-gl` is set (hwloc probes the X display), and it needs
  `OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1` (container root = host user).
- For a single unit, the TM1 buses must span the full width, otherwise the port touches no conductor (result then 0.15 fF).

## Consequences for the filter

- Unit 0.5 pF (a = 19.71 µm): C1 = 25 units (5 × 5, about 103 × 103 µm at s = 1 µm), C2 = C3 = 1 unit each.
  For the R/2 variant: 50 / 2 / 2.
- All C are really about 6–8 % smaller → time constants smaller, **f₋₃dB about 6–8 % higher**. Either size the unit for
  about 535–545 fF (a ≈ 20.5 µm) or account for it through R. Q is not affected, because the ratios stay the same.
- Substrate capacitance at C1 (net3/net2): 25 units × 8–14 fF ≈ 0.2–0.35 pF per node, i.e. +1.6–2.8 % on C1 per half.
  C2 sits between the output and vr: its substrate share loads the OTA output and the virtual node (lowers β slightly).
- The model has no corners and no mismatch (see the comment in `cap_cmomf.lib`): the spread over process cannot be simulated.
