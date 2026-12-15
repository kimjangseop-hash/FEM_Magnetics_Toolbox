
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Repository root
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from peri_magnetics.models.peri_bh_model import PeriBHModel


BH_CSV = ROOT / "peri_magnetics/data/materials/bh_curves_detailed.csv"
PROPERTIES_CSV = ROOT / "peri_magnetics/data/materials/material_properties.csv"

H_TEST = [10, 100, 500, 1000, 1500, 3000]
H_INVERSE = [10, 100, 500, 1000]


def validate_material(manufacturer, material_name):
    errors = []
    warnings = []

    model = PeriBHModel(
        manufacturer=manufacturer,
        material_name=material_name,
        bh_csv_path=BH_CSV,
        properties_csv_path=PROPERTIES_CSV,
    )

    if not model.temperatures:
        raise ValueError("No temperature curves loaded")

    for temp in model.temperatures:
        curve = model.curves[temp]
        loop = model.loop_curves[temp]

        for label, data in [("loop", loop), ("final", curve)]:
            h = np.asarray(data["H"], dtype=float)
            b = np.asarray(data["B"], dtype=float)

            if len(h) < 3 or len(b) < 3:
                errors.append(f"{temp}C {label}: fewer than 3 points")

            if not np.all(np.isfinite(h)) or not np.all(np.isfinite(b)):
                errors.append(f"{temp}C {label}: NaN or Inf")

            if np.any(np.diff(h) <= 0):
                errors.append(f"{temp}C {label}: H is not strictly increasing")

            if np.any(np.diff(b) <= 0):
                errors.append(f"{temp}C {label}: B is not strictly increasing")

        # B-H and differential permeability checks
        h_max = float(curve["H"][-1])
        test_points = [h for h in H_TEST if h < h_max]
        test_points.extend([h_max + 100, h_max + 1000])

        b_values = []

        for h in test_points:
            b = model.get_B(h, temp)
            mu = model.get_dBdH(h, temp)

            if not np.isfinite(b):
                errors.append(f"{temp}C H={h}: invalid B")

            if not np.isfinite(mu):
                errors.append(f"{temp}C H={h}: invalid dBdH")
            elif mu < -1e-8:
                errors.append(f"{temp}C H={h}: negative dBdH={mu}")

            b_values.append(b)

        if np.any(np.diff(b_values) < -1e-10):
            errors.append(f"{temp}C: B(H) is not monotonic")

        # Inverse calculation check
        for h in H_INVERSE:
            if h >= h_max:
                continue

            b = model.get_B(h, temp)
            recovered_h = model.get_H(b, temp)

            error = abs(recovered_h - h)

            if error > 0.01:
                errors.append(
                    f"{temp}C inverse H={h}: error={error:.6g} A/m"
                )

        # Saturation value check
        bsat = model.get_Bsat(temp)

        if not np.isfinite(bsat) or bsat <= 0:
            errors.append(f"{temp}C: invalid Bsat={bsat}")

    # Intermediate-temperature check
    if len(model.temperatures) >= 2:
        low = model.temperatures[0]
        high = model.temperatures[-1]
        mid = (low + high) / 2

        for h in [100, 500, 1000]:
            b = model.get_B(h, mid)
            mu = model.get_dBdH(h, mid)

            if not np.isfinite(b):
                errors.append(f"{mid}C interpolation H={h}: invalid B")

            if not np.isfinite(mu) or mu < -1e-8:
                errors.append(f"{mid}C interpolation H={h}: invalid dBdH")

    return errors, warnings, model.temperatures


def main():
    df = pd.read_csv(BH_CSV, encoding="utf-8-sig")

    # Column positions: material name=0, manufacturer=1
    materials = (
        df.iloc[:, [1, 0]]
        .drop_duplicates()
        .sort_values([df.columns[1], df.columns[0]])
    )

    passed = 0
    failed = 0

    print("=" * 65)
    print("PERI B-H MODEL - ALL MATERIAL VALIDATION")
    print("=" * 65)
    print(f"Total materials: {len(materials)}")

    for _, row in materials.iterrows():
        manufacturer = str(row.iloc[0])
        material_name = str(row.iloc[1])

        label = f"{manufacturer} / {material_name}"

        try:
            errors, warnings, temperatures = validate_material(
                manufacturer, material_name
            )

            if errors:
                failed += 1
                print(f"\n[FAIL] {label}")
                for error in errors:
                    print(f"  - {error}")
            else:
                passed += 1
                print(f"\n[PASS] {label} | Temperatures: {temperatures}")

        except Exception as exc:
            failed += 1
            print(f"\n[ERROR] {label}")
            print(f"  - {type(exc).__name__}: {exc}")

    print("\n" + "=" * 65)
    print(f"RESULT: PASS={passed}, FAIL={failed}, TOTAL={len(materials)}")
    print("=" * 65)


if __name__ == "__main__":
    main()
