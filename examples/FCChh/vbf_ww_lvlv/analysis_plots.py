'''
Plotting stage for FCC-hh VBF WW -> lvlv.
Adapted from examples/FCChh/vbf_hww/analysis_plots.py. Only one process/
sample exists so far (no backgrounds produced yet), so this is a simple
single-process plot rather than a signal/background stack - extend the
`procs`/`colors`/`legend` dicts below once more samples (ttbar, Z+jets, ...)
are produced through the same Delphes/Condor pipeline and added to
analysis_config.process_list.
'''
import ROOT
from analysis_final import histoList
import vbf_ww_lvlv.analysis_config as analysis_config

# global parameters
intLumi = 30e+06  # in pb-1
ana_tex = 'VBF W^{+}W^{-}#rightarrow e#mu#nu#nu'
delphesVersion = '3.5.1'
energy = 84
collider = 'FCC-hh'
inputDir = analysis_config.final_output
formats = ['pdf']
yaxis = ['log']
stacksig = ['nostack']
outdir = analysis_config.plots_output
plotStatUnc = True
legendCoord = [0.40, 0.74, 0.90, 0.88]  # x1, y1, x2, y2 (NDC), keeps legend inside the frame
legendTextSize = 0.03

variables = histoList.keys()

# Selections to plot, named the same as in analysis_final.py's cutList
extralabel = {}
extralabel['sel0_all'] = 'Preselection events'
extralabel['sel1_lep'] = 'OS e#mu, p_{T}^{l} > 27 GeV'
extralabel['sel2_mll'] = '+ m_{e#mu} > 80 GeV'
extralabel['sel3_met'] = '+ E_{T}^{miss} > 15 GeV'
extralabel['sel4_bveto'] = '+ b-jet veto'
extralabel['sel5_njets'] = '+ #geq 2 jets'
extralabel['sel6_zeta'] = '+ #zeta > 0.5 (ATLAS SR)'
extralabel['sel7_mjj'] = 'Final selection'

selections = {}
selections['vbf_ww_lvlv'] = ['sel7_mjj']  # final selection only; use extralabel.keys() for all

colors = {}
colors['vbf_ww_lvlv'] = ROOT.kRed
colors['vbf_ww_lvlv_trackcov'] = ROOT.kBlue
colors['vbf_ww_lvlv_pu200'] = ROOT.kOrange + 7
colors['vbf_ww_lvlv_pu1000'] = ROOT.kRed
colors['vbf_ww_lvlv_pu0'] = ROOT.kBlue

# this is selection : signal/backgrounds category : {final histo label : [set of input procs]}
plots = {}
plots['vbf_ww_lvlv'] = {}
plots['vbf_ww_lvlv']['signal'] = {}
# plots['vbf_ww_lvlv']['signal']['vbf_ww_lvlv'] = ['mg_pp_vbf_ww_lvlv_5f_84TeV']
# plots['vbf_ww_lvlv']['signal']['vbf_ww_lvlv_trackcov'] = ['mg_pp_vbf_ww_lvlv_5f_84TeV_TrackCov']
plots['vbf_ww_lvlv']['signal']['vbf_ww_lvlv_pu0'] = ['mg_pp_vbf_ww_lvlv_5f_84TeV_PU0_FCChh']
# plots['vbf_ww_lvlv']['signal']['vbf_ww_lvlv_pu200'] = ['mg_pp_vbf_ww_lvlv_5f_84TeV_PU200']
plots['vbf_ww_lvlv']['signal']['vbf_ww_lvlv_pu1000'] = ['mg_pp_vbf_ww_lvlv_5f_84TeV_PU1000_FCChh']
plots['vbf_ww_lvlv']['backgrounds'] = {}

legend = {}
legend['vbf_ww_lvlv'] = 'VBF W^{+}W^{-}#rightarrow e#mu#nu#nu (FCChh_II, no PU)'
legend['vbf_ww_lvlv_trackcov'] = 'No PU (TrackCov)'
legend['vbf_ww_lvlv_pu200'] = 'VBF W^{+}W^{-}#rightarrow e#mu#nu#nu (FCChh_II, #LT#mu#GT = 200)'
legend['vbf_ww_lvlv_pu1000'] = '#LT#mu#GT = 1000 (FCChh_II)'
legend['vbf_ww_lvlv_pu0'] = '#LT#mu#GT = 0 (FCChh_II)'
