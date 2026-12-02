#!/usr/bin/env python3

import argparse
import glob
import os

import awkward as ak
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import uproot


def get_args():
    '''
    Function to parse command line arguments.

    Returns:
        argparse.Namespace: Parsed command line arguments.
    '''

    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('--pu', type=str, help='Folder (or file) with the pile-up EDM4HEP output.', default='TEST')
    parser.add_argument('--nopu', type=str, help='Folder (or file) with the no-pile-up EDM4HEP output.', default='TEST_noPU')
    parser.add_argument('-c', '--collection', type=str, help='Jet collection to plot.', default='Jet')
    parser.add_argument('--pt-min', type=float, help='Jet pT threshold for the "jets above threshold" multiplicity, in GeV.', default=30.)
    parser.add_argument('-o', '--output', type=str, help='Output folder for the plots.', default='/raid/atlas/plebani/FCC/test/jet_comparison')
    args = parser.parse_args()
    return args


def read_jets(path: str, collection: str) -> dict:
    '''
    Function that reads the jet collection of all EDM4HEP files in a folder.

    Args:
        path (str): folder with .edm4hep.root files, or a single file
        collection (str): name of the jet collection (e.g. Jet)

    Returns:
        jets (dict): per-jet awkward arrays (pt, eta, phi, energy, mass, n_constituents), one entry per event
    '''
    files = sorted(glob.glob(os.path.join(path, '*.edm4hep.root'))) if os.path.isdir(path) else [path]
    if not files:
        raise FileNotFoundError(f'No .edm4hep.root files in {path}')
    branches = [f'{collection}.{b}' for b in ['momentum.x', 'momentum.y', 'momentum.z', 'energy', 'mass', 'particles_begin', 'particles_end']]
    arrays = ak.concatenate([uproot.open(f)['events'].arrays(branches) for f in files])
    px, py, pz = arrays[f'{collection}.momentum.x'], arrays[f'{collection}.momentum.y'], arrays[f'{collection}.momentum.z']
    pt = np.hypot(px, py)
    jets = {
        'pt': pt,
        'eta': np.arcsinh(pz / pt),
        'phi': np.arctan2(py, px),
        'energy': arrays[f'{collection}.energy'],
        'mass': arrays[f'{collection}.mass'],
        'n_constituents': arrays[f'{collection}.particles_end'] - arrays[f'{collection}.particles_begin'],
    }
    return jets


def make_plots(samples: dict, pt_min: float, collection: str, output: str) -> None:
    '''
    Function that overlays the jet distributions of the samples and saves them as one figure.

    Args:
        samples (dict): label -> (jets dict from read_jets, color, line style)
        pt_min (float): pT threshold for the multiplicity above threshold, in GeV
        collection (str): name of the jet collection, for the title
        output (str): output folder

    Returns:
        None
    '''
    # (title, x label, function jets -> flat values, bins)
    panels = [
        ('Jets per event', 'number of jets', lambda j: ak.num(j['pt']), np.arange(-0.5, 120.5, 4)),
        (f'Jets per event, pT > {pt_min:g} GeV', 'number of jets', lambda j: ak.sum(j['pt'] > pt_min, axis=1), np.arange(-0.5, 60.5, 1)),
        ('Jet pT', 'pT [GeV]', lambda j: ak.flatten(j['pt']), np.linspace(0, 300, 31)),
        ('Leading jet pT', 'pT [GeV]', lambda j: ak.flatten(j['pt'][ak.argmax(j['pt'], axis=1, keepdims=True)]), np.linspace(0, 600, 31)),
        ('Jet η', 'η', lambda j: ak.flatten(j['eta']), np.linspace(-6, 6, 25)),
        (f'Jet η, pT > {pt_min:g} GeV', 'η', lambda j: ak.flatten(j['eta'][j['pt'] > pt_min]), np.linspace(-6, 6, 25)),
        ('Jet φ', 'φ', lambda j: ak.flatten(j['phi']), np.linspace(-np.pi, np.pi, 17)),
        ('Jet energy', 'E [GeV]', lambda j: ak.flatten(j['energy']), np.logspace(1, 4, 31)),
        ('Jet mass', 'm [GeV]', lambda j: ak.flatten(j['mass']), np.linspace(-150, 150, 31)),
    ]

    fig, axes = plt.subplots(3, 3, figsize=(15, 12), constrained_layout=True)
    for ax, (title, xlabel, func, bins) in zip(axes.flat, panels):
        for label, (jets, color, style) in samples.items():
            values = ak.to_numpy(func(jets))
            ax.hist(values, bins=bins, histtype='step', color=color, linestyle=style, linewidth=2,
                    label=f'{label} (mean {np.mean(values):.1f})' if len(values) else label)
        ax.set_title(title, fontsize=11)
        ax.set_xlabel(xlabel)
        ax.set_ylabel('entries')
        if title == 'Jet energy':
            ax.set_xscale('log')
        ax.grid(alpha=0.25, linewidth=0.5)
        ax.spines[['top', 'right']].set_visible(False)
        ax.legend(fontsize=8, frameon=False)

    n_events = {label: len(jets['pt']) for label, (jets, _, _) in samples.items()}
    fig.suptitle(f'{collection} collection: ' + ', '.join(f'{k}: {v} events' for k, v in n_events.items()), fontsize=13)

    os.makedirs(output, exist_ok=True)
    for ext in ['png', 'pdf']:
        out_file = os.path.join(output, f'jets_{collection}_PU_vs_noPU.{ext}')
        fig.savefig(out_file, dpi=110)
        print(f'Saved {out_file}')


def print_summary(samples: dict, pt_min: float) -> None:
    '''
    Function that prints per-event jet multiplicities and the leading jets of each sample.

    Args:
        samples (dict): label -> (jets dict from read_jets, color, line style)
        pt_min (float): pT threshold in GeV

    Returns:
        None
    '''
    for label, (jets, _, _) in samples.items():
        print(f'\n=== {label}')
        for i in range(len(jets['pt'])):
            order = np.argsort(-ak.to_numpy(jets['pt'][i]))
            pts, etas = ak.to_numpy(jets['pt'][i])[order], ak.to_numpy(jets['eta'][i])[order]
            leading = ', '.join(f'({p:.0f}, {e:+.2f})' for p, e in zip(pts[:4], etas[:4]))
            print(f'event {i}: {len(pts)} jets, {np.sum(pts > pt_min)} with pT > {pt_min:g} GeV | leading (pT, eta): {leading}')


if __name__ == '__main__':

    args = get_args()

    # categorical slots 1 (blue) and 2 (orange); line style as a second encoding
    samples = {
        'no pile-up': (read_jets(args.nopu, args.collection), '#257de0', '--'),
        'pile-up': (read_jets(args.pu, args.collection), '#f47230', '-'),
    }

    print_summary(samples, args.pt_min)
    make_plots(samples, args.pt_min, args.collection, args.output)
