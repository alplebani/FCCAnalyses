'''
Plots for analysis_final_tightjets.py (jets pT > 50 GeV, central b-veto, WITH the
b-jet veto). Same samples/variables as analysis_plots.py.

Run (from examples/FCChh/vbf_ww_lvlv, same environment as analysis_plots.py):
    fccanalysis plots analysis_plots_tightjets.py
'''
from analysis_plots import *  # noqa: F401,F403
import vbf_ww_lvlv.analysis_config as analysis_config

inputDir = analysis_config.final_output.rstrip('/') + '_tightjets/'
outdir = analysis_config.plots_output.rstrip('/') + '_tightjets/'

extralabel['sel4_bveto'] = '+ b-jet veto (p_{T} > 50 GeV, |#eta| < 2.5)'
extralabel['sel5_njets'] = '+ #geq 2 jets (p_{T} > 50 GeV)'
extralabel['sel7_mjj'] = 'Final selection, jets p_{T} > 50 GeV, massless m_{jj}'

# m_jj from massless leading jets, used for the m_jj > 500 GeV cut in this variant
variables = list(variables) + ['m_jj_massless']
