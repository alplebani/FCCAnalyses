'''
Plotting stage for FCC-hh VBF WW -> lvlv WITHOUT the b-jet veto.
Same as analysis_plots.py (samples, colours, legends, variables), reading the
output of analysis_final_nobveto.py and writing to a separate folder.

Run (from examples/FCChh/vbf_ww_lvlv, same environment as analysis_plots.py):
    fccanalysis plots analysis_plots_nobveto.py
'''
from analysis_plots import *  # noqa: F401,F403 (plots, colors, legend, variables, ...)
import vbf_ww_lvlv.analysis_config as analysis_config

inputDir = analysis_config.final_output.rstrip('/') + '_nobveto/'
outdir = analysis_config.plots_output.rstrip('/') + '_nobveto/'

# Selections named as in analysis_final_nobveto.py's cutList
extralabel = {}
extralabel['sel0_all'] = 'Preselection events'
extralabel['sel1_lep'] = 'OS e#mu, p_{T}^{l} > 27 GeV'
extralabel['sel2_mll'] = '+ m_{e#mu} > 80 GeV'
extralabel['sel3_met'] = '+ E_{T}^{miss} > 15 GeV'
extralabel['sel4_njets'] = '+ #geq 2 jets (no b-jet veto)'
extralabel['sel5_zeta'] = '+ #zeta > 0.5'
extralabel['sel6_mjj'] = 'Final selection, no b-jet veto'

selections = {}
selections['vbf_ww_lvlv'] = ['sel6_mjj']  # final selection only; use list(extralabel.keys()) for all
