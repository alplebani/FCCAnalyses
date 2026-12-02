'''
Final stage on the output of analysis_stage1_tightjets.py (jets pT > 50 GeV,
b-jets pT > 50 GeV and |eta| < 2.5), WITHOUT the b-jet veto. Same cuts as
analysis_final_nobveto.py; only the input/output folders differ.

Run (from the FCCAnalyses root, same environment as analysis_final.py):
    fccanalysis final examples/FCChh/vbf_ww_lvlv/analysis_final_tightjets_nobveto.py
'''
from vbf_ww_lvlv.analysis_final_nobveto import *  # noqa: F401,F403
import vbf_ww_lvlv.analysis_config as analysis_config

inputDir = analysis_config.stage1_output.rstrip('/') + '_tightjets/'
outputDir = analysis_config.final_output.rstrip('/') + '_tightjets_nobveto/'

# m_jj from massless leading jets (see analysis_final_tightjets.py)
from vbf_ww_lvlv.analysis_final_tightjets import M_JJ_MASSLESS  # noqa: E402
defineList = dict(defineList, m_jj_massless=M_JJ_MASSLESS)
cutList = dict(cutList)
cutList['sel6_mjj'] = cutList['sel5_zeta'] + ' && (m_jj_massless > 500.)'
histoList = dict(histoList, m_jj_massless={'name': 'm_jj_massless', 'title': 'm_{jj} (massless jets) [GeV]', 'bin': 40, 'xmin': 0, 'xmax': 10000})
