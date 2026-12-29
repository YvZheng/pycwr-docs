"""Classify one ZG170 sweep without a collocated temperature sounding."""

import numpy as np
from pycwr import read_auto, retrieve

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
s = radar.fields[0]
fields = dict(dBZ=s.dBZ.values, ZDR=s.ZDR.values, KDP=s.KDP.values,
              CC=s.CC.values, band="X")
ids, scores, best = retrieve.classify_hydrometeors(
    **fields, return_scores=True, return_confidence=True
)
print(ids.shape, scores.shape, np.isfinite(best).sum())

# Inspect the classifier dictionary before interpreting class codes.
names = retrieve.available_hydrometeor_classes()
print(len(names), retrieve.hydrometeor_class_name(2))
print(retrieve.HYDROMETEOR_CLASS_IDS["Rain"], retrieve.HYDROMETEOR_CLASSES[1])
print(len(retrieve.HID_REFERENCE_NOTES))

# Compare the array, sweep and volume interfaces.
sweep = retrieve.classify_sweep_hydrometeors(s, band="X")
product = retrieve.apply_hydrometeor_classification(
    radar, sweeps=[0], band="X", confidence_field="HCL_CONF"
)
print(np.allclose(sweep["hcl"], ids, equal_nan=True))
print(int(product.fields[0].HCL.count()))

# Demonstrate the temperature interpolator with a reference lapse rate only.
height = np.array([0, 11000])
temperature = 15 - 0.0065 * height
gate_temp = retrieve.interpolate_temperature_profile(
    s.z.values, height, temperature
)
print(gate_temp.shape)

# Evaluate one illustrative membership curve and compare legacy names.
membership = retrieve.hid_beta_function(s.dBZ.values, [30], [10], [2])
print(membership.shape)
print(np.allclose(retrieve.fhc_HCL(**fields), ids, equal_nan=True))
print(np.allclose(retrieve.fhc_hcl(**fields), ids, equal_nan=True))
