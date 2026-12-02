# VBF W+W- → eμνν with pile-up (`FCChh_II_PileUp_CMSchain.tcl`)

How to produce `mg_pp_vbf_ww_lvlv_5f_84TeV` with pile-up (⟨μ⟩ = 1000, the FCC-hh
baseline) on top of the FCC-hh scenario II Delphes card, plus a ⟨μ⟩ = 0 reference
made with the same card. Both samples are produced (1M events each) and used for
the plots:

| Sample | Card | ⟨μ⟩ | Condor folder |
|---|---|---|---|
| `mg_pp_vbf_ww_lvlv_5f_84TeV_PU1000_FCChh` | `FCChh_II_PileUp_CMSchain.tcl` | 1000 | `condor/pileUp_1000_FCChh` |
| `mg_pp_vbf_ww_lvlv_5f_84TeV_PU0_FCChh` | `FCChh_II_PileUp_CMSchain_noPU.tcl` | 0 | `condor/pileUp_0_FCChh` |

The setup runs on the Cambridge HEP cluster (`condor.hep.phy.cam.ac.uk`,
AlmaLinux 9). See [Cambridge setup](#cambridge-setup) for the paths.

## Files

All in `gen/`:

| File | What it is |
|---|---|
| `minbias_84TeV.cmd` | Pythia8 card: min-bias pp at 84 TeV (`SoftQCD:all = on`, default tune) |
| `run_minbias.sh` | Generates min-bias events and converts them to Delphes' `.pileup` format |
| `FCChh_II_PileUp_CMSchain.tcl` | `FCChh_II.tcl` with the pile-up chain of `cards/delphes_card_CMS_PileUp.tcl`, ⟨μ⟩ = 1000 |
| `FCChh_II_PileUp_CMSchain_noPU.tcl` | The same card with `MeanPileUp 0` (the only difference) |
| `track/electron/muonMomentumResolution_II.tcl`, `dzResolutionVsP.tcl` | Files `source`d by the cards - must stay next to them |
| `run_fragment.sh` | Pythia8 + Delphes on one LHE fragment, optionally only part of it |
| `old/` | Cards from earlier attempts, not used (see `gen/old/README.md`) |

`condor_submit.py` (one level up) submits `run_fragment.sh` to Condor.

**Gotcha:** Delphes resolves `source` paths relative to the card's directory,
even absolute ones. That's why the resolution files are copied next to the card.
Move them together.

## Environment

Both scripts source key4hep themselves, so run them from a fresh shell.
Default: `/cvmfs/sw-nightlies.hsf.org/key4hep/setup.sh --spack -r 2026-10-20`.
Override with `export KEY4HEP_SETUP="<setup.sh path + options>"`.

The nightly is needed because the Delphes in the stable 2026-04-08 release
crashes with the TrackCov card (the `run_fragment.sh` default). The pile-up cards
are based on plain `FCChh_II`. The nightly may eventually be removed from CVMFS
(Spack nightlies are being retired). If so, set `KEY4HEP_SETUP` to a newer release.

## 1. Min-bias file

`PileUpMerger` adds Poisson(⟨μ⟩) events drawn at random from a pre-generated
file of min-bias collisions. Delphes doesn't ship one at 84 TeV (docs:
<https://delphes.github.io/workbook/pile-up>).

```bash
./gen/run_minbias.sh <seed> [n_events=10000] [output_dir=.]
# -> <output_dir>/MinBias_<seed>.pileup
```

This runs `DelphesPythia8` with `cards/converter_card.tcl` (no detector), then
`root2pileup`. Notes:

- ~7.7 kB per event. The existing file `/usera/plebani/FCC/Samples/MinBias_1.pileup`
  (copied from lxplus) is 967 MB, i.e. ~125k events.
- `PileUpMerger` reads **one** file, and `.pileup` files can't be merged with `cat`.
  For a bigger pool, `hadd` the intermediate ROOT files and run `root2pileup` once
  (the script currently deletes the ROOT file - remove that line).
- At ⟨μ⟩ = 1000 each signal event uses ~1000 min-bias events, so the ~125k-event
  pool is reused many times.

## 2. Pile-up card

`FCChh_II_PileUp_CMSchain.tcl` keeps the FCC-hh scenario II detector of
`FCChh_II.tcl` (|η| < 6, dual-readout calorimeter, FCC-hh tracking and b/c/τ
tagging) and takes the pile-up handling from `cards/delphes_card_CMS_PileUp.tcl`.
The changes relative to `FCChh_II.tcl`:

1. **`PileUpMerger`** first in the `ExecutionPath`:
   - `PileUpFile` - **full path** to the `.pileup` file (line ~148), now
     `/usera/plebani/FCC/Samples/MinBias_1.pileup`. **Change this on a new machine.**
   - `MeanPileUp 1000` (0 in the `_noPU` card)
   - `ZVertexSpread 0.25` m, `TVertexSpread 800 ps`, and a Gaussian luminous region
     with σz = 53 mm, σt = 160 ps (`VertexDistributionFormula`).

   `ParticlePropagator` reads `PileUpMerger/stableParticles`. `NeutrinoFilter`
   stays on `Delphes/stableParticles`, so the generator-level MET and gen jets come
   from the hard event only.

2. **Charged pile-up subtraction (CHS)**, as in the CMS card: the calorimeter
   sees *all* tracks, and `TrackPileUpSubtractor` runs afterwards on the final
   particle-flow tracks (`EFlowTrackMerger/eflowTracks`), electrons and muons.
   A charged candidate is dropped if

   IsPU ∧ |z_track − z_PV| > σz0(η, E)

   - Truth-assisted: it uses the true pile-up flag and true vertex positions, and
     removes a pile-up track only if the tracker could separate it from the
     primary vertex.
   - σz0 comes from `dzResolutionVsP.tcl` (FCC-hh tracker, Z. Drasal 2017): a table
     in |η| bins of 0.1 and energy bins at 1/5/10/100/1000/10000 GeV, linear inside
     each bin. Central tracks: ~34 µm at 1 GeV, ~15 µm at 5 GeV, ~10 µm above
     ~100 GeV. (The CMS card uses a constant 0.1 mm, left commented out in the card.)
   - Dropped tracks are flagged `IsRecoPU = 1` and left out of the output arrays.
   - Neutral particles are not touched.

3. **Two particle-flow collections:**
   - `EFlowMerger` (CHS tracks + photons + neutral hadrons) → jets, `Rho`,
     `ScalarHT` and the written `EFlowTrack`.
   - `EFlowMergerAllTracks` (all tracks, pile-up flagged `IsRecoPU`) → lepton and
     photon isolation (via `EFlowFilter`) and `MissingET`.

4. **Neutral pile-up: ρ correction.**
   - `Rho` (`FastJetGridMedianEstimator` on the CHS eflow), grid in |η| ranges
     0-2.5, 2.5-4, 4-6.
   - `RhoInputArray Rho/rho` in `PhotonIsolation`, `ElectronIsolation`,
     `MuonIsolation`: ρ·πR² is subtracted from the neutral isolation sum.
   - `FastJetFinder04` computes jet areas (`AreaAlgorithm 5`, ghosts up to
     |η| = 6), and `JetPileUpSubtractor` (ρ × area, `JetPTMin 25`) sits between it
     and `JetEnergyScale`, so the `Jet` collection is corrected.

5. **Other changes:**
   - Photons need pT > 10 GeV: soft pile-up photons pass the ρ-corrected isolation
     and swamp `UniqueObjectFinder`.
   - Of the reco jet finders only `FastJetFinder04` (→ `Jet`) runs. The R = 0.2/0.8/1.5,
     calo and track jets are not written to EDM4HEP and made the job ~6x slower
     at ⟨μ⟩ = 1000.
   - `ForwardLooperTracks`: `UseMomentumVector false` (lowercase - newer Delphes
     rejects `False`).
   - Output: `Particle` = hard process only (status 22 + 23); the full CHS
     particle flow (tracks, photons, neutral hadrons = all jet constituents);
     `Electron`, `Muon`, `Jet` (+ b/c/τ tags), `MissingET`, `ScalarHT`. No photons.

## 3. Single-fragment test

```bash
export DELPHES_CARD=$PWD/gen/FCChh_II_PileUp_CMSchain.tcl
./gen/run_fragment.sh /raid/atlas/plebani/FCC/lhe/mg_pp_vbf_ww_lvlv_5f_84TeV/events_001453574.lhe.gz <test_dir> 2 0     # 2 events, skip 0
```

Arguments are `<lhe_file> [output_dir] [n_events] [skip_events]`:

- With `n_events`, only that many events are processed, after skipping
  `skip_events` (Pythia's `Beams:nSkipLHEFatInit`), and the output is called
  `<fragment>_s<skip>.edm4hep.root`.
- The output is written as a hidden `.<name>.edm4hep.root` and renamed on success.
  A killed job therefore leaves no file that a rerun would skip, and the analysis
  `*.root` globs ignore it. (podio needs the `.root` extension, so a `.part`
  suffix doesn't work.)
- Existing outputs are skipped. Delete them to rerun.
- The thousands of k4SimDelphes "No matching ReconstructedParticle was found for a
  Jet constituent" warnings are counted and suppressed by `run_fragment.sh`.

## 4. Condor production

```bash
python3 condor_submit.py -f pileUp_1000_FCChh \
    -o /raid/atlas/plebani/FCC/samples/mg_pp_vbf_ww_lvlv_5f_84TeV_PU1000_FCChh \
    --delphes-card $PWD/gen/FCChh_II_PileUp_CMSchain.tcl \
    --events-per-job 2000 \
    [-i <list_of_lhe_files>]
```

For the ⟨μ⟩ = 0 reference: `-f pileUp_0_FCChh`, `-o .../mg_pp_vbf_ww_lvlv_5f_84TeV_PU0_FCChh`,
`--delphes-card $PWD/gen/FCChh_II_PileUp_CMSchain_noPU.tcl`.

- `--events-per-job 2000` splits each 10k-event fragment into 5 jobs
  (`--events-per-fragment`, default 10000, sets the fragment size).
- `-i` defaults to `condor/fragments.txt`, which lists the local copies
  in `/raid/atlas/plebani/FCC/lhe/mg_pp_vbf_ww_lvlv_5f_84TeV/`.
- `--retry` (with the same options) resubmits every job whose stdout lacks
  "Job FINISHED", including jobs Condor killed or evicted.
- The Cambridge pool has no `+JobFlavour` or wall-time limit. All worker nodes are
  AlmaLinux 9. Plain `condor_q` shows the jobs.
- The jobs read the repo, the min-bias file and the LHE files, and write straight into
  `-o`. All of this must be on a filesystem the worker nodes can see
  (`/usera` and `/raid/atlas` are NFS mounts).

## Size and time

Measured on the Cambridge cluster, 2000-event jobs, 500 jobs = 1M events per sample:

| | ⟨μ⟩ = 0 (`_noPU`) | ⟨μ⟩ = 1000 |
|---|---|---|
| Time per 2000-event job | ~6 min | ~4.5 h (~8 s per event) |
| Size per event | ~42 kB | ~5.6 MB |
| Full sample (1M events) | 39 GB | **5.1 TB** |

- The size comes mostly from the particle-flow collections, which stage 1 needs.
  The hit collections are written by k4SimDelphes and can't be dropped from the
  output config.
- Disk: `/usera` is nearly full, so all samples and outputs go to `/raid/atlas`.
  That's why `analysis_config.input_dir` and the `condor_submit.py -o` default
  point to `/raid/atlas/plebani/FCC/samples`.

Ways to save disk space:

1. Run stage 1 in the same job and delete the EDM4HEP file afterwards (not implemented yet).
2. Fewer fragments via `-i`.
3. Lower `MeanPileUp` (size scales roughly linearly).

## 5. Analysis

1. The samples are in `process_list` in `analysis_config.py`, with their cross
   sections in `procDictAdd` in `analysis_final.py`.
2. `plots` / `colors` / `legend` entries are in `analysis_plots.py`
   (the plot style comes from `python/do_plots.py`).
3. Run stage 1 → final → plots as for the other samples.

## Cambridge setup

### Paths

| What | Where |
|---|---|
| Repo | `/usera/plebani/FCC/FCCAnalyses` (branch `pileup_cambridge`) |
| Min-bias file | `/usera/plebani/FCC/Samples/MinBias_1.pileup` |
| LHE fragments (100 files, 364 MB) | `/raid/atlas/plebani/FCC/lhe/mg_pp_vbf_ww_lvlv_5f_84TeV/` |
| Delphes samples (`analysis_config.input_dir`) | `/raid/atlas/plebani/FCC/samples/<process>/` |
| Stage 1 / final / plots | `/raid/atlas/plebani/FCC/outputs/{stage1,final,plots}/` |
| `procDict` (`analysis_final.py`) | `/cvmfs/fcc.cern.ch/FCCDicts/FCChh_procDict_fcc_v06_II.json` |

`procDict` was `.../FCChh_procDict_fcc_v07_II.json` on `/eos`, which isn't on
CVMFS. Any readable file works, because all our processes are in `procDictAdd`.

### What changed from lxplus

- The cards' `PileUpFile` → local min-bias file.
- `condor/fragments.txt` and `Beams:LHEF` in `gen/mg_pp_vbf_ww_lvlv_5f_84TeV.cmd`:
  `/eos/experiment/fcc/hh/generation/lhe/...` → `/raid/atlas/plebani/FCC/lhe/...`.
- `analysis_config.py`, the `condor_submit.py -o` default, and `test_file` in
  `analysis_stage1.py`: `/eos/...` → the paths above.
- `condor_submit.py`, `condor_stage1.py`: removed the EOS-submit schedd
  environment, `+JobFlavour` / `--flavour` and `MY.WantOS`.

### Notes

- **FCCAnalyses** is built (`install/`, key4hep `-r 2024-10-03`). Build from a shell
  **without conda** (`conda deactivate`): the miniconda on `PATH` makes CMake pick up
  Python 3.13 and the configure step fails.
- `NEXT_SESSION.md`, `README.md` and `README_TrackCov.md` still describe the lxplus workflow.
