"""Inspect polarimetric QC on the first ZG170 sweep."""

import numpy as np
from pycwr import qc, read_auto

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
s = radar.fields[0]
dr = np.median(np.diff(s.range.values)) / 1000
fields = dict(ref=s.dBZ.values, zdr=s.ZDR.values, rhohv=s.CC.values,
              phidp=s.PhiDP.values, kdp=s.KDP.values)
result = qc.run_dualpol_qc(**fields, dr=dr, band="X")
checked = qc.apply_dualpol_qc(radar, sweeps=[0], band="X")
print(int(result["qc_mask"].sum()), int(checked.fields[0].Zc.count()))
print(sorted(qc.QC_REFERENCE_NOTES))

# Inspect a continuous segment on one radial, at about 344 degrees.
phase = s.PhiDP.values[269, 96:501]
smooth = qc.smooth_phidp(phase)
estimate = qc.kdp_from_phidp(smooth, dr)
texture = qc.phidp_texture(smooth)
print(estimate.size, round(float(np.nanpercentile(texture, 95)), 3))

# Compare two policies for likely clear-air echoes.
quality = dict(rhohv=s.CC.values, phidp_texture=result["phidp_texture"])
meteo = qc.build_meteo_mask(s.dBZ.values, **quality)
clear = qc.build_clear_air_mask(s.dBZ.values, **quality)
keep = qc.despeckle_mask(meteo & ~clear)
print(int(meteo.sum()), int(clear.sum()), int(keep.sum()))

# Compare a direct integral with the attenuation correction.
gamma, beta = qc.resolve_kdp_coefficients(band="X")
kdp = result["kdp_used"]
pia = qc.pia_from_kdp(kdp, dr, gamma=gamma)
zc, path, zdrc, delta = qc.correct_attenuation_kdp(
    s.dBZ.values, kdp, dr, zdr=s.ZDR.values, gamma=gamma, beta=beta
)
print(np.allclose(pia, path, equal_nan=True), np.isfinite(delta).sum())

# Exercise the single-polarization algorithms on the same input.
legacy, quality_index = qc.correct_attenuation(s.dBZ.values, "X", dr)
hb, loss = qc.correct_attenuation_HB(s.dBZ.values, gate_length=dr)
print(np.isfinite(legacy).sum(), np.isfinite(hb).sum())
