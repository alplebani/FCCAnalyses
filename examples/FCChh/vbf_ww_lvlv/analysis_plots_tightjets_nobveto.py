'''
Plots for analysis_final_tightjets_nobveto.py (jets pT > 50 GeV, NO b-jet veto).
Same samples/variables as analysis_plots.py.

Run (from examples/FCChh/vbf_ww_lvlv, same environment as analysis_plots.py):
    fccanalysis plots analysis_plots_tightjets_nobveto.py
'''
from analysis_plots_nobveto import *  # noqa: F401,F403
import vbf_ww_lvlv.analysis_config as analysis_config

inputDir = analysis_config.final_output.rstrip('/') + '_tightjets_nobveto/'
outdir = analysis_config.plots_output.rstrip('/') + '_tightjets_nobveto/'

extralabel['sel4_njets'] = '+ #geq 2 jets (p_{T} > 50 GeV), no b-jet veto'
extralabel['sel6_mjj'] = 'Final selection, jets p_{T} > 50 GeV, massless m_{jj}, no b-veto'

# m_jj from massless leading jets, used for the m_jj > 500 GeV cut in this variant
variables = list(variables) + ['m_jj_massless']
