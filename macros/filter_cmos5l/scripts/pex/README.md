# cmomf unit-cap PEX

Report with all numbers: [doc/cmomf_unit_cap_pex.md](../../doc/cmomf_unit_cap_pex.md). Raw results: [results/](results/).

## Layout (KLayout PCell, inside the IIC-OSIC-TOOLS container)

```bash
export KLAYOUT_PATH=$PDK_ROOT/$PDK/libs.tech/klayout
# a [µm] unit side, nx x ny units, s [µm] spacing; recog=true keeps Recog.momf (for DRC/LVS),
# without it the fingers are extracted as plain wires; port=true adds the Palace port sheet (layer 201)
CFG='{"a":19.71,"nx":3,"ny":3,"s":0.5,"name":"a33_s0p5","out":"a33_s0p5.gds"}' klayout -zz -r gen_cmomf_array.py
```
No dot in `name` (Magic cannot load it).

## Extraction

```bash
kpex extract --pdk ihp-sg13cmos5l --gds a33_s0p5.gds --cell a33_s0p5 --out_dir out_a33 --magic          # seconds
kpex extract --pdk ihp-sg13cmos5l --gds u5p.gds --cell u5p --out_dir outfc --fastercap --threads 12   # 5 µm: 10 s, 19.71 µm: 7 min
#   converged check: --tolerance 0.01 --mesh 0.1
python3 $PDK_ROOT/$PDK/libs.tech/klayout/tech/drc/run_drc.py --path a33.gds --topcell a33_s0p5 --no_density --mp 4
```
Avoid `--2.5D` on large arrays: on 5×5 it went past 22 GB.

## Palace (e.g. on the uni server)

```bash
CFG='{"a":5,"nx":1,"ny":1,"s":1,"name":"u5p","port":true,"out":"u5p.gds"}' klayout -zz -r gen_cmomf_array.py
GDS=u5p.gds NAME=palace_u5p CELL=0.2 ADAPT=0 XML=/path/to/SG13CMOS5L_200um.xml python3 palace_cmomf_unit.py
cd palace_model/palace_u5p_data && palace -np <N> config.json
# C = Im(Y11)/omega from output/<NAME>/port-S.csv, Z0 = 1000 Ω:
#   S = 10^(dB/20) * exp(j*deg), Y = (1-S)/(1+S)/1000, C = Im(Y)/(2*pi*f)
```
- Needs gds2palace (pip), gmsh, and Palace; the stackup XML is in the ihp-sg13g2 PDK under `libs.tech/palace/workflow/`.
- Not converged so far (0.3 µm: 28.08 fF, 0.2 µm: 27.86 fF; FasterCap 24.16 fF). Next: `ADAPT=3`, or `CELL=0.1`/`0.07`
  (≥ 2–3 elements per 0.21 µm gap), memory ≥ 20 GB. Then the 10 µm unit (u10p.gds).
- In the IIC-OSIC-TOOLS container: `HWLOC_COMPONENTS=-gl` (otherwise mpirun hangs on the X display) and
  `OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1`.
