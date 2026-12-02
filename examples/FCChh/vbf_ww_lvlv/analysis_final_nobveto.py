'''
Final-selection stage for FCC-hh VBF WW -> lvlv WITHOUT the b-jet veto.
Same as analysis_final.py (processes, cross sections, defines, histograms),
only the cut chain and the output folder differ.

Run (from the FCCAnalyses root, same environment as analysis_final.py):
    fccanalysis final examples/FCChh/vbf_ww_lvlv/analysis_final_nobveto.py
'''
from vbf_ww_lvlv.analysis_final import *  # noqa: F401,F403 (processList, procDict*, intLumi, defineList, histoList, ...)
import vbf_ww_lvlv.analysis_config as analysis_config

outputDir = analysis_config.final_output.rstrip('/') + '_nobveto/'

# Same cumulative selection as analysis_final.py, minus "n_bjets_loose == 0"
cutList = {}
cutList['sel0_all'] = '1.0'
cutList['sel1_lep'] = '(m_ll > 0) && (el1_pt > 27.) && (mu1_pt > 27.)'
cutList['sel2_mll'] = cutList['sel1_lep'] + ' && (m_ll > 80.)'
cutList['sel3_met'] = cutList['sel2_mll'] + ' && (MET[0] > 15.)'
cutList['sel4_njets'] = cutList['sel3_met'] + ' && (n_jets >= 2)'
cutList['sel5_zeta'] = cutList['sel4_njets'] + ' && (zeta > 0.5)'
cutList['sel6_mjj'] = cutList['sel5_zeta'] + ' && (m_jj[0] > 500.)'
