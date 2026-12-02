#!/usr/bin/env python3
"""Identifiability map, stage 1: sufficient statistics (docs/IDENTIFIABILITY_PLAN.md).

Part A (--part stimuli): for a pool of real stimulus-feature vectors (up to 30 per tempo, all four
subgroups), build the regressor matrices of the four compared models with the committed
configurations and store, per stimulus, in float32 memmaps:
    A_a  = Xa'Xa   (949x949)  Xa  = [Hopf-bank lags (60 outputs x 14 lags = 840) | 4-feature TRF 0-400 ms, 27 lags, with bias (109)]
    A_al = Xal'Xal (949x949)  Xal = [linear-bank lags (840) | same TRF block (109)]
    A_l  = Xl'Xl   (261x261)  Xl  = 4-feature TRF 0-1000 ms with bias (65 lags)
    C_la = Xl'Xa   (261x949),  C_alh = Xlin'Xh (840x840)
    noise bank: Xm' n_k for K unit-variance noise realisations per stimulus (pooled 1/f-like
    spectrum, no spectral lines), plus sum(n_k), sum(n_k^2), and T.
Bias columns are last, so column sums and T are read off A directly. Hopf/linear outputs are
standardised over the whole pool (a stimulus-only, label-free scaling).

Part B (--part kernels): for each of the 34 real participants, fit on all one-to-one trials, target =
fronto-central channel mean of the z-scored 32-channel EEG at 64 Hz:
    W_trf (109; lambda 1.0)   evoked kernel          W_osc (841; lambda 10.0)  Hopf-only kernel
and record the pooled residual spectrum shape used for the noise bank.

Noise shape (corrected 2026-12-01; docs/REPRODUCIBILITY.md, section 7). As the committed runs used it, noise_shape()
raised when a residual trial was shorter than 512 samples (8 s at 64 Hz), because the Welch spectra then have unequal
lengths. Both committed kernel logs (results/identifiability/kernels_part{1,2}.log) end in that error, after the
kernels were written, and the stimuli part read a file noise_shape.npz whose origin is not recorded. The committed
noise bank therefore cannot be rebuilt. The procedure now runs end to end: residual trials shorter than 512 samples
are left out of the pooled spectrum, each kernels run writes its pooled log-spectrum with its trial count
(noise_shape_<first subject>.npz), and the stimuli part combines all such files into noise_shape.npz when that file
does not exist yet. A noise bank built this way is well defined and reproducible, but it is not the one behind the
committed cells, so a map computed from it is a new map. The kernels are unaffected by this change.
"""
import argparse, glob, json, os, sys, time
import numpy as np
from scipy.signal import butter, resample_poly, welch
from scipy.ndimage import median_filter
from weineck_loader import load_features, TEMPI
from underfit_check import load_participant_arrays, solve, SUBJECTS_ALL
from oscillator_heldout import lagmat, LAG_OSC, LAG_SHORT, LAG_LONG
import oscillator_bank as ob
from paths import RESULTS, WEINECK_DATA

FS = 64.0; OUT = f'{RESULTS}/identifiability'
HOPF = ob.HOPF_GRID[0]; LIN = ob.LIN_GRID[2]; LAM_TRF = 1.0; LAM_OSC = 10.0; K_NOISE = 6; PER_TEMPO = 30
NH = 60 * 14; NS = 4 * 27 + 1; NL = 4 * 65 + 1; NA = NH + NS   # 840, 109, 261, 949 (lag counts from lag_matrix at 64 Hz)


def feat64(feats, i, j, k):
    F = np.stack([feats[f][i][j][k] for f in ('stim_spec_z', 'stim_beat_z', 'stim_env_z', 'stim_der_z')]); return resample_poly(F, 1, 2, axis=1).T


def pool_list(table):
    by_t = {}
    for (i, j, k, L) in table:
        by_t.setdefault(i, []).append((i, j, k))
    rng = np.random.RandomState(0); pool = []
    for i in sorted(by_t):
        lst = by_t[i]; idx = rng.permutation(len(lst))[:PER_TEMPO]; pool += [lst[q] for q in sorted(idx)]
    return pool


def bank_outputs(F64_list):
    H = [ob.hopf_bank(F[:, :2], **HOPF) for F in F64_list]; L = [ob.linear_bank(F[:, :2], **LIN) for F in F64_list]
    return H, L


NPERSEG = 512


def noise_logspectrum(resid_list):
    """mean log Welch spectrum (0-32 Hz grid) over the residual trials long enough for one 512-sample segment, and the
    number of trials used. Shorter trials are left out: they yield a coarser frequency grid that cannot be averaged."""
    fr = np.fft.rfftfreq(NPERSEG, 1 / FS); acc = [np.log(welch(r, fs=FS, nperseg=NPERSEG, noverlap=NPERSEG // 2)[1] + 1e-30) for r in resid_list if len(r) >= NPERSEG]
    if not acc: raise ValueError(f'no residual trial has {NPERSEG} samples or more')
    return fr, np.mean(acc, 0), len(acc)


def shape_from_logspectrum(logmean):
    """smoothed relative amplitude shape from a mean log power spectrum (median filter over 9 bins, unit mean power)."""
    m = median_filter(np.exp(logmean), size=9, mode='nearest'); return np.sqrt(m / m.mean())


def noise_shape(resid_list):
    """pooled smoothed amplitude spectrum shape on a 0-32 Hz grid (relative), from residual trials."""
    fr, logmean, _ = noise_logspectrum(resid_list); return fr, shape_from_logspectrum(logmean)


def combine_noise_parts(paths):
    """noise shape from several kernels runs: their mean log spectra weighted by trial count, then smoothed."""
    zs = [np.load(p) for p in sorted(paths)]; n = np.array([float(z['n']) for z in zs])
    logmean = sum(w * z['logmean'] for w, z in zip(n, zs)) / n.sum(); return zs[0]['fr'], shape_from_logspectrum(logmean), int(n.sum())


def make_noise(T, fr, shape, rng):
    f = np.fft.rfftfreq(T, 1 / FS); amp = np.interp(f, fr, shape); ph = rng.uniform(0, 2 * np.pi, len(f)); ph[0] = 0
    if T % 2 == 0: ph[-1] = 0
    n = np.fft.irfft(amp * np.exp(1j * ph), n=T); return (n - n.mean()) / (n.std() + 1e-12)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--feats', required=True); ap.add_argument('--part', required=True, choices=['stimuli', 'kernels'])
    ap.add_argument('--subjects', default=','.join(SUBJECTS_ALL)); ap.add_argument('--data', default=WEINECK_DATA); a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True); feats, table = load_features(a.feats); pool = pool_list(table)
    F64 = [feat64(feats, i, j, k) for (i, j, k) in pool]
    t0 = time.time(); H, L = bank_outputs(F64)
    Hc = np.concatenate(H); Lc = np.concatenate(L); hmu, hsd = Hc.mean(0), Hc.std(0) + 1e-9; lmu, lsd = Lc.mean(0), Lc.std(0) + 1e-9
    np.savez(f'{OUT}/standardisation.npz', hmu=hmu, hsd=hsd, lmu=lmu, lsd=lsd)
    print(f"pool: {len(pool)} stimuli over {len(set(p[0] for p in pool))} tempi; bank outputs in {time.time()-t0:.0f}s", flush=True)
    if a.part == 'stimuli':
        # noise spectrum shape: an existing noise_shape.npz is used as it is; otherwise the pooled residual spectra written
        # by the kernels runs are combined into it; failing both, a 1/f shape (with a warning)
        parts = [p for p in glob.glob(f'{OUT}/noise_shape_*.npz') if 'logmean' in np.load(p).files]
        if os.path.exists(f'{OUT}/noise_shape.npz'):
            z = np.load(f'{OUT}/noise_shape.npz'); fr, shape = z['fr'], z['shape']
        elif parts:
            fr, shape, ntr = combine_noise_parts(parts); np.savez(f'{OUT}/noise_shape.npz', fr=fr, shape=shape, n=ntr)
            print(f"noise shape combined from {len(parts)} kernels runs ({ntr} residual trials) and written to noise_shape.npz")
        else:
            fr = np.linspace(0, 32, 257); shape = 1 / np.sqrt(np.maximum(fr, 0.25)); shape /= shape.mean(); print("WARNING: using 1/f noise shape (kernels part not run yet)")
        n = len(pool); A_a = np.lib.format.open_memmap(f'{OUT}/A_a.npy', 'w+', np.float32, (n, NA, NA)); A_al = np.lib.format.open_memmap(f'{OUT}/A_al.npy', 'w+', np.float32, (n, NA, NA))
        A_l = np.lib.format.open_memmap(f'{OUT}/A_l.npy', 'w+', np.float32, (n, NL, NL)); C_la = np.lib.format.open_memmap(f'{OUT}/C_la.npy', 'w+', np.float32, (n, NL, NA)); C_alh = np.lib.format.open_memmap(f'{OUT}/C_alh.npy', 'w+', np.float32, (n, NH, NH))
        Bn_a = np.zeros((n, K_NOISE, NA), np.float32); Bn_al = np.zeros((n, K_NOISE, NA), np.float32); Bn_l = np.zeros((n, K_NOISE, NL), np.float32); nsum = np.zeros((n, K_NOISE)); nsq = np.zeros((n, K_NOISE)); Tn = np.zeros(n, int); tempo = np.zeros(n)
        rng = np.random.RandomState(123)
        for q, ((i, j, k), F) in enumerate(zip(pool, F64)):
            Xs = lagmat(F, LAG_SHORT); Xl = lagmat(F, LAG_LONG); Xh = lagmat((H[q] - hmu) / hsd, LAG_OSC)[:, :-1]; Xlin = lagmat((L[q] - lmu) / lsd, LAG_OSC)[:, :-1]
            Xa = np.hstack([Xh, Xs]); Xal = np.hstack([Xlin, Xs]); T = len(F); assert Xa.shape[1] == NA and Xl.shape[1] == NL and Xh.shape[1] == NH, (Xa.shape, Xl.shape, Xh.shape)
            A_a[q] = Xa.T @ Xa; A_al[q] = Xal.T @ Xal; A_l[q] = Xl.T @ Xl; C_la[q] = Xl.T @ Xa; C_alh[q] = Xlin.T @ Xh
            for kk in range(K_NOISE):
                nz = make_noise(T, fr, shape, rng); Bn_a[q, kk] = Xa.T @ nz; Bn_al[q, kk] = Xal.T @ nz; Bn_l[q, kk] = Xl.T @ nz; nsum[q, kk] = nz.sum(); nsq[q, kk] = (nz ** 2).sum()
            Tn[q] = T; tempo[q] = TEMPI[i]
            if q % 50 == 0: print(f"  stimulus {q}/{n} ({time.time()-t0:.0f}s)", flush=True)
        for M in (A_a, A_al, A_l, C_la, C_alh): M.flush()
        np.savez(f'{OUT}/stimuli_meta.npz', Bn_a=Bn_a, Bn_al=Bn_al, Bn_l=Bn_l, nsum=nsum, nsq=nsq, T=Tn, tempo=tempo, pool=np.array(pool))
        print(f"stimuli part done in {time.time()-t0:.0f}s", flush=True)
    else:
        sos = butter(4, [0.5, 30.0], btype='band', fs=1000.0, output='sos'); kern = {}; resid_all = []
        for s in a.subjects.split(','):
            X64, F64p, _, fbeat, fcidx, _, j = load_participant_arrays(a.data, s, feats, table, sos)
            Hp, Lp = bank_outputs(F64p)
            Xs = [lagmat(F, LAG_SHORT) for F in F64p]; Xh = [np.hstack([lagmat((h - hmu) / hsd, LAG_OSC)[:, :-1], np.ones((len(h), 1))]) for h in Hp]
            y = [X[:, fcidx].mean(1) for X in X64]
            A = sum(x.T @ x for x in Xs); B = sum(x.T @ yy for x, yy in zip(Xs, y)); W_trf = solve(A, B, LAM_TRF)
            A2 = sum(x.T @ x for x in Xh); B2 = sum(x.T @ yy for x, yy in zip(Xh, y)); W_osc = solve(A2, B2, LAM_OSC)
            Pe = [x @ W_trf for x in Xs]; Po = [x @ W_osc for x in Xh]; res = [yy - pe for yy, pe in zip(y, Pe)]
            kern[s] = {'W_trf': W_trf.tolist(), 'W_osc': W_osc.tolist(), 'sd_e': float(np.concatenate(Pe).std()), 'sd_o': float(np.concatenate(Po).std()), 'sd_y': float(np.concatenate(y).std()), 'sd_res': float(np.concatenate(res).std()), 'N': len(y)}
            resid_all += res[:20]
            print(f"  kernels {s}: sd_e {kern[s]['sd_e']:.3f} sd_o {kern[s]['sd_o']:.3f} sd_res {kern[s]['sd_res']:.3f} ({time.time()-t0:.0f}s)", flush=True)
        json.dump(kern, open(f'{OUT}/kernels_{a.subjects.replace(",", "_")[:40]}.json', 'w'))
        fr, logmean, ntr = noise_logspectrum(resid_all)
        np.savez(f'{OUT}/noise_shape_{a.subjects.split(",")[0]}.npz', fr=fr, shape=shape_from_logspectrum(logmean), logmean=logmean, n=ntr)
        print(f"noise spectrum from {ntr} of {len(resid_all)} residual trials (trials shorter than {NPERSEG} samples left out)", flush=True)
        print(f"kernels part done in {time.time()-t0:.0f}s", flush=True)


if __name__ == '__main__':
    main()
