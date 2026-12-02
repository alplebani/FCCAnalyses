# This propagates config from one stage to the next.
# Modeled on examples/FCChh/vbf_hww/analysis_config.py.

# Mandatory: list of processes to run over. Key = process name, which must
# match either <input_dir>/<name>.root (single file) or <input_dir>/<name>/
# (directory of .root files - used here, since the Delphes production on
# Condor writes one file per LHE fragment into this directory).
fraction = 1.0

process_list = {
    # 'mg_pp_vbf_ww_lvlv_5f_84TeV': {'fraction': fraction},           # FCChh_II.tcl (stage 1 copied from lxplus)
    # 'mg_pp_vbf_ww_lvlv_5f_84TeV_TrackCov': {'fraction': fraction},  # FCChhTrackCov_II.tcl, no pile-up (different tracking model)
    'mg_pp_vbf_ww_lvlv_5f_84TeV_PU0_FCChh': {'fraction': fraction},     # FCChh_II_PileUp_CMSchain_noPU.tcl, <mu> = 0 (same card as PU1000)
    # 'mg_pp_vbf_ww_lvlv_5f_84TeV_PU200': {'fraction': fraction},     # FCChh_II_PileUp.tcl, <mu> = 200
    'mg_pp_vbf_ww_lvlv_5f_84TeV_PU1000_FCChh': {'fraction': fraction},  # FCChh_II_PileUp_CMSchain.tcl, <mu> = 1000
}

# Directory containing one subdirectory per process (see above). Condor jobs
# in ../../condor/ write their output here.
input_dir = '/raid/atlas/plebani/FCC/samples'

# NOTE: trailing slashes are required - do_plots.py builds paths with plain
# string concatenation (inputDir + filename), not os.path.join.
stage1_output = '/raid/atlas/plebani/FCC/outputs/stage1/'
final_output = '/raid/atlas/plebani/FCC/outputs/final/'
plots_output = '/raid/atlas/plebani/FCC/outputs/plots/'
