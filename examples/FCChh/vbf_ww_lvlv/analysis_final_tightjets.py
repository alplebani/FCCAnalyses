'''
Final stage on the output of analysis_stage1_tightjets.py (jets pT > 50 GeV,
b-jets pT > 50 GeV and |eta| < 2.5), WITH the b-jet veto. Same cuts, defines and
histograms as analysis_final.py; only the input/output folders differ.

Run (from the FCCAnalyses root, same environment as analysis_final.py):
    fccanalysis final examples/FCChh/vbf_ww_lvlv/analysis_final_tightjets.py
'''
from vbf_ww_lvlv.analysis_final import *  # noqa: F401,F403
import vbf_ww_lvlv.analysis_config as analysis_config

inputDir = analysis_config.stage1_output.rstrip('/') + '_tightjets/'
outputDir = analysis_config.final_output.rstrip('/') + '_tightjets/'

# m_jj from the two leading jets treated as massless: at <mu> = 1000 the Delphes
# jet 4-vectors carry a large pile-up mass (not removed by the rho*A subtraction),
# which inflates m_jj (median 5.6 TeV vs 0.43 TeV at <mu> = 0) and makes the
# m_jj > 500 GeV cut 100% efficient. The massless version only uses pT, eta, phi.
M_JJ_MASSLESS = ('std::sqrt(2.*j1_pt*j2_pt*(std::cosh(j1_eta - j2_eta)'
                 ' - std::cos(j1_phi - j2_phi)))')
defineList = dict(defineList, m_jj_massless=M_JJ_MASSLESS)
cutList = dict(cutList)
cutList['sel7_mjj'] = cutList['sel6_zeta'] + ' && (m_jj_massless > 500.)'
histoList = dict(histoList, m_jj_massless={'name': 'm_jj_massless', 'title': 'm_{jj} (massless jets) [GeV]', 'bin': 40, 'xmin': 0, 'xmax': 10000})
