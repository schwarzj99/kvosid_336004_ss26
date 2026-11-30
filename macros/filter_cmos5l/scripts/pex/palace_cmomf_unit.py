# Palace driven model of a cmomf unit cell (layout from gen_cmomf_array.py with "port": true):
# one in-plane lumped port (layer 201, TopMetal1 plane) between the PLUS and MINUS TM1 buses.
# C = Im(Y11)/omega at 0.5/1 GHz; Palace includes the series path via the substrate (~1 fF for 5 µm).
# Env: GDS, NAME, CELL (refined cell size µm), MARGIN (µm), ADAPT (adaptive mesh iterations), XML (stackup)
import os, sys
from gds2palace import *

gds_filename = os.environ.get("GDS", "u5_port.gds")
XML_filename = os.environ.get("XML", "/foss/pdks/ihp-sg13g2/libs.tech/palace/workflow/SG13CMOS5L_200um.xml")
script_path = os.path.dirname(os.path.abspath(__file__))
model_basename = os.environ.get("NAME", "palace_unit")
sim_path = utilities.create_sim_path(script_path, model_basename)
os.chdir(script_path)

settings = {}
settings['unit'] = 1e-6
settings['margin'] = float(os.environ.get("MARGIN", "10"))
settings['fstart'] = 0.5e9
settings['fstop'] = 1.0e9
settings['fstep'] = 0.5e9
settings['refined_cellsize'] = float(os.environ.get("CELL", "0.3"))
settings['cells_per_wavelength'] = 10
settings['meshsize_max'] = 40
settings['adaptive_mesh_iterations'] = int(os.environ.get("ADAPT", "0"))
settings['no_gui'] = True

ports = simulation_setup.all_simulation_ports()
ports.add_port(simulation_setup.simulation_port(portnumber=1, voltage=1, port_Z0=1000, source_layernum=201,
                                                target_layername='TopMetal1', direction='y'))
materials_list, dielectrics_list, metals_list = stackup_reader.read_substrate(XML_filename)
layernumbers = metals_list.getlayernumbers()
layernumbers.extend(ports.portlayers)
allpolygons = gds_reader.read_gds(gds_filename, layernumbers, purposelist=[0], metals_list=metals_list,
                                  preprocess=True, merge_polygon_size=0)
settings.update(simulation_ports=ports, materials_list=materials_list, dielectrics_list=dielectrics_list,
                metals_list=metals_list, layernumbers=layernumbers, allpolygons=allpolygons,
                sim_path=sim_path, model_basename=model_basename)
config_name, data_dir = simulation_setup.create_palace(ports.all_active_excitations(), settings)
utilities.create_run_script(sim_path)
print("SIMPATH", sim_path, config_name)
