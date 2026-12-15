
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator


MU0 = 4.0 * np.pi * 1e-7


class PeriBHModel:
    """
    OpenMagnetics InitialPermeability.cpp의 주요 처리 개념을 반영한
    PERI용 B-H 모델.

    - Ferrite hysteresis loop -> centered midline
    - Temperature interpolation
    - Bsat-based temperature extrapolation
    - Vacuum permeability tail
    """

    def __init__(
        self,
        manufacturer,
        material_name,
        bh_csv_path=None,
        properties_csv_path=None,
    ):
        self.manufacturer = str(manufacturer).strip()
        self.material_name = str(material_name).strip()

        if not self.manufacturer or not self.material_name:
            raise ValueError("Manufacturer and material name are required.")

        base_dir = Path(__file__).resolve().parents[1] / "data" / "materials"

        self.bh_csv_path = Path(
            bh_csv_path
            or base_dir / "bh_curves_detailed.csv"
        )
        self.properties_csv_path = Path(
            properties_csv_path
            or base_dir / "material_properties.csv"
        )

        self.raw_data = self._load_bh_data()
        self.material_properties = self._load_material_properties()

        self.curves = {}
        self.loop_curves = {}
        self.temperatures = []

        self._build_all_curves()

    # ---------------------------------------------------------
    # Data loading
    # ---------------------------------------------------------

    def _load_bh_data(self):
        if not self.bh_csv_path.exists():
            raise FileNotFoundError(
                f"B-H data file not found: {self.bh_csv_path}"
            )

        data = pd.read_csv(
            self.bh_csv_path,
            encoding="utf-8-sig",
        )

        required = [
            "재질명",
            "제조사",
            "온도(℃)",
            "점번호",
            "분기",
            "H(A/m)",
            "B(T)",
        ]

        missing = [col for col in required if col not in data.columns]
        if missing:
            raise ValueError(f"Missing B-H columns: {missing}")

        data = data[
            (data["제조사"].astype(str).str.strip().str.casefold()
             == self.manufacturer.casefold())
            &
            (data["재질명"].astype(str).str.strip().str.casefold()
             == self.material_name.casefold())
        ].copy()

        if data.empty:
            raise ValueError(
                f"No B-H data found: {self.manufacturer} / "
                f"{self.material_name}"
            )

        for col in ["온도(℃)", "점번호", "H(A/m)", "B(T)"]:
            data[col] = pd.to_numeric(data[col], errors="coerce")

        data = data.dropna(
            subset=["온도(℃)", "점번호", "H(A/m)", "B(T)"]
        )

        if data.empty:
            raise ValueError("No valid numeric B-H data.")

        return data

    def _load_material_properties(self):
        if not self.properties_csv_path.exists():
            raise FileNotFoundError(
                f"Material properties file not found: "
                f"{self.properties_csv_path}"
            )

        data = pd.read_csv(
            self.properties_csv_path,
            encoding="utf-8-sig",
        )

        required = [
            "manufacturer",
            "material_name",
            "saturation_flux_density_25C_mT",
            "saturation_flux_density_100C_mT",
        ]

        missing = [col for col in required if col not in data.columns]
        if missing:
            raise ValueError(
                f"Missing material property columns: {missing}"
            )

        matched = data[
            (data["manufacturer"].astype(str).str.strip().str.casefold()
             == self.manufacturer.casefold())
            &
            (data["material_name"].astype(str).str.strip().str.casefold()
             == self.material_name.casefold())
        ]

        if len(matched) != 1:
            raise ValueError(
                f"Expected one material property row, found {len(matched)}."
            )

        return matched.iloc[0].to_dict()

    # ---------------------------------------------------------
    # Material saturation properties
    # ---------------------------------------------------------

    def _number(self, key):
        value = self.material_properties.get(key)

        if value is None or pd.isna(value) or str(value).strip() == "":
            return None

        return float(value)

    
    def get_Bsat(self, temperature):
        temperature = float(temperature)

        b25 = self._number("saturation_flux_density_25C_mT")
        b100 = self._number("saturation_flux_density_100C_mT")
        curie = self._number("curie_temperature_C")

        if b25 is None and b100 is None:
            raise ValueError("No Bsat data available.")

        if b25 is not None:
            b25 /= 1000.0

        if b100 is not None:
            b100 /= 1000.0

        # Both manufacturer values are available
        if b25 is not None and b100 is not None:
            if temperature <= 100.0:
                return b25 + (b100 - b25) * (
                    (temperature - 25.0) / 75.0
                )

            if curie is None:
                return b100 + (b100 - b25) * (
                    (temperature - 100.0) / 75.0
                )

            if temperature >= curie:
                raise ValueError(
                    f"Temperature {temperature}°C reaches or exceeds "
                    f"Curie temperature {curie}°C."
                )

            return b100 * np.sqrt(
                (curie - temperature) / (curie - 100.0)
            )

        # Only 25°C manufacturer value is available
        if b25 is not None:
            if temperature < 25.0:
                raise ValueError(
                    "Cannot extrapolate Bsat below 25°C "
                    "with only one manufacturer data point."
                )

            if temperature == 25.0:
                return b25

            if curie is None:
                raise ValueError(
                    "Curie temperature is required for Bsat estimation."
                )

            if temperature >= curie:
                raise ValueError(
                    f"Temperature {temperature}°C reaches or exceeds "
                    f"Curie temperature {curie}°C."
                )

            return b25 * np.sqrt(
                (curie - temperature) / (curie - 25.0)
            )

        # Only 100°C manufacturer value is available
        if temperature < 100.0:
            raise ValueError(
                "Cannot extrapolate Bsat below 100°C "
                "with only one manufacturer data point."
            )

        if temperature == 100.0:
            return b100

        if curie is None:
            raise ValueError(
                "Curie temperature is required for Bsat estimation."
            )

        if temperature >= curie:
            raise ValueError(
                f"Temperature {temperature}°C reaches or exceeds "
                f"Curie temperature {curie}°C."
            )

        return b100 * np.sqrt(
            (curie - temperature) / (curie - 100.0)
        )


    # ---------------------------------------------------------
    # Hysteresis loop -> centered midline
    # ---------------------------------------------------------

    @staticmethod
    def _midline_curve(data):
        data = data.sort_values("점번호")

        traversal = data[["H(A/m)", "B(T)"]].to_numpy(dtype=float)

        if len(traversal) < 3:
            raise ValueError("Insufficient hysteresis loop points.")

        tip_index = int(np.argmax(traversal[:, 0]))

        rising = traversal[:tip_index + 1]
        falling = traversal[tip_index:][::-1]

        if len(rising) < 2 or len(falling) < 2:
            raise ValueError("Invalid rising/falling branches.")

        # Both branches must have increasing B for interpolation.
        rising = rising[np.argsort(rising[:, 1])]
        falling = falling[np.argsort(falling[:, 1])]

        br = rising[:, 1]
        hr = rising[:, 0]
        bf = falling[:, 1]
        hf = falling[:, 0]

        # Remove duplicate B values before interpolation.
        def remove_duplicate_b(b, h):
            unique_b, indices = np.unique(b, return_index=True)
            return unique_b, h[indices]

        br, hr = remove_duplicate_b(br, hr)
        bf, hf = remove_duplicate_b(bf, hf)

        if len(br) < 2 or len(bf) < 2:
            raise ValueError("Insufficient unique B values.")

        if np.any(np.diff(br) <= 0) or np.any(np.diff(bf) <= 0):
            raise ValueError("Branch B values are not strictly increasing.")

        lowest_b = max(br[0], bf[0])
        highest_b = min(br[-1], bf[-1])

        if highest_b - lowest_b < 0.05:
            raise ValueError("Hysteresis loop overlap is less than 50 mT.")

        def midline_h(b_value):
            h_rising = np.interp(b_value, br, hr)
            h_falling = np.interp(b_value, bf, hf)
            return 0.5 * (h_rising + h_falling)

        slope = (
            midline_h(lowest_b + 0.05) - midline_h(lowest_b)
        ) / 0.05

        center = midline_h(lowest_b) - slope * lowest_b

        # Preserve original branch B sample levels.
        levels = np.unique(
            np.concatenate((
                np.array([lowest_b]),
                br[br > lowest_b],
                bf[bf > lowest_b],
            ))
        )

        h_values = np.array([
            midline_h(b_value) - center
            for b_value in levels
        ])

        curve_h = np.concatenate(([0.0], h_values))
        curve_b = np.concatenate(([0.0], levels))

        # Keep only strictly increasing H and B.
        valid_h = [curve_h[0]]
        valid_b = [curve_b[0]]

        for h_value, b_value in zip(curve_h[1:], curve_b[1:]):
            if (
                h_value > valid_h[-1]
                and b_value > valid_b[-1]
            ):
                valid_h.append(h_value)
                valid_b.append(b_value)

        curve_h = np.asarray(valid_h, dtype=float)
        curve_b = np.asarray(valid_b, dtype=float)

        if len(curve_h) < 3:
            raise ValueError("Centered curve has insufficient points.")

        if not np.all(np.diff(curve_h) > 0):
            raise ValueError("Centered H values are not increasing.")

        if not np.all(np.diff(curve_b) > 0):
            raise ValueError("Centered B values are not increasing.")

        return {
            "H": curve_h,
            "B": curve_b,
            "slope": float(slope),
            "center": float(center),
            "tip_H": float(traversal[tip_index, 0]),
            "tip_B": float(traversal[tip_index, 1]),
            "lowest_B": float(lowest_b),
        }

    # ---------------------------------------------------------
    # Saturation point connection
    # ---------------------------------------------------------

    def _join_saturation_point(self, temperature, curve):
        hsat = self._number("saturation_field_strength_Apm")

        if hsat is None:
            return curve

        bsat = self.get_Bsat(temperature)

        h_end = float(curve["H"][-1])
        b_end = float(curve["B"][-1])

        b_at_hsat = b_end + MU0 * (hsat - h_end)

        if hsat <= h_end:
            return curve

        if bsat <= b_at_hsat:
            return curve

        return {
            **curve,
            "H": np.append(curve["H"], hsat),
            "B": np.append(curve["B"], bsat),
            "saturation_point_joined": True,
        }

    # ---------------------------------------------------------
    # Build curves
    # ---------------------------------------------------------

    def _build_all_curves(self):
        for temperature, group in self.raw_data.groupby("온도(℃)"):
            temperature = float(temperature)

            curve = self._midline_curve(group)

            # Preserve the original centered midline curve.
            self.loop_curves[temperature] = curve

            curve["saturation_point_joined"] = False

            curve = self._join_saturation_point(
                temperature,
                curve,
            )

            self.curves[temperature] = curve

        self.temperatures = sorted(self.curves)

        if not self.temperatures:
            raise ValueError("No valid B-H curves were generated.")

    # ---------------------------------------------------------
    # Curve evaluation
    # ---------------------------------------------------------

    @staticmethod
    def _read_curve(curve, h_value):
        h_value = float(h_value)

        h_data = curve["H"]
        b_data = curve["B"]

        if h_value < 0:
            raise ValueError("H must be zero or positive.")

        if h_value <= h_data[-1]:
            interpolator = PchipInterpolator(
                h_data,
                b_data,
                extrapolate=False,
            )
            return float(interpolator(h_value))

        return float(
            b_data[-1] + MU0 * (h_value - h_data[-1])
        )

    @staticmethod
    def _read_scaled_curve(curve, h_value, scale):
        h_value = float(h_value)

        h_data = curve["H"]
        b_data = curve["B"]

        if h_value < 0:
            raise ValueError("H must be zero or positive.")

        if h_value <= h_data[-1]:
            interpolator = PchipInterpolator(
                h_data,
                b_data,
                extrapolate=False,
            )
            return float(scale * interpolator(h_value))

        # Scale the endpoint B only.
        # The post-endpoint slope remains MU0.
        return float(
            scale * b_data[-1]
            + MU0 * (h_value - h_data[-1])
        )

    def _temperature_pair(self, temperature):
        temperature = float(temperature)

        if temperature <= self.temperatures[0]:
            return (
                self.temperatures[0],
                self.temperatures[0],
                0.0,
                "low",
            )

        if temperature >= self.temperatures[-1]:
            return (
                self.temperatures[-1],
                self.temperatures[-1],
                0.0,
                "high",
            )

        for lower, upper in zip(
            self.temperatures[:-1],
            self.temperatures[1:],
        ):
            if lower <= temperature <= upper:
                alpha = (temperature - lower) / (upper - lower)
                return lower, upper, alpha, "between"

        raise ValueError("Unable to determine temperature range.")

    def get_B(self, H, temperature=25):
        h_value = float(H)
        temperature = float(temperature)

        lower, upper, alpha, mode = self._temperature_pair(
            temperature
        )

        if mode == "low" or mode == "high":
            source_curve = self.loop_curves[lower]

            scale = (
                self.get_Bsat(temperature)
                / self.get_Bsat(lower)
            )

            return self._read_scaled_curve(
                source_curve,
                h_value,
                scale,
            )

        b_lower = self._read_curve(
            self.curves[lower],
            h_value,
        )

        b_upper = self._read_curve(
            self.curves[upper],
            h_value,
        )

        return float(
            b_lower + alpha * (b_upper - b_lower)
        )

    def get_dBdH(self, H, temperature=25):
        h_value = float(H)
        temperature = float(temperature)

        lower, upper, alpha, mode = self._temperature_pair(
            temperature
        )

        def derivative(curve, h):
            h_data = curve["H"]
            b_data = curve["B"]

            if h >= h_data[-1]:
                return MU0

            interpolator = PchipInterpolator(
                h_data,
                b_data,
                extrapolate=False,
            )

            return float(interpolator.derivative()(h))

        if mode == "low" or mode == "high":
            source_curve = self.loop_curves[lower]

            if h_value >= source_curve["H"][-1]:
                return MU0

            scale = (
                self.get_Bsat(temperature)
                / self.get_Bsat(lower)
            )

            return float(
                scale * derivative(source_curve, h_value)
            )

        d_lower = derivative(self.curves[lower], h_value)
        d_upper = derivative(self.curves[upper], h_value)

        return float(
            d_lower + alpha * (d_upper - d_lower)
        )

    def get_mu_diff(self, H, temperature=25):
        return self.get_dBdH(H, temperature) / MU0

    def get_mu_secant(self, H, temperature=25):
        h_value = float(H)

        if h_value <= 0:
            raise ValueError("H must be greater than zero.")

        return self.get_B(h_value, temperature) / (MU0 * h_value)

    def get_H(self, B, temperature=25, tolerance=1e-8):
        b_target = float(B)

        if b_target < 0:
            raise ValueError("B must be zero or positive.")

        if b_target == 0:
            return 0.0

        h_low = 0.0
        h_high = max(
            curve["H"][-1]
            for curve in self.curves.values()
        )

        while self.get_B(h_high, temperature) < b_target:
            h_high *= 2.0

            if h_high > 1e9:
                raise ValueError("Unable to find H for requested B.")

        for _ in range(200):
            h_mid = 0.5 * (h_low + h_high)
            b_mid = self.get_B(h_mid, temperature)

            if abs(b_mid - b_target) <= tolerance:
                return float(h_mid)

            if b_mid < b_target:
                h_low = h_mid
            else:
                h_high = h_mid

        return float(0.5 * (h_low + h_high))

    def check_flat_regions(self, temperature=25):
        curve = self.curves[
            min(
                self.temperatures,
                key=lambda value: abs(value - temperature),
            )
        ]

        flat_regions = []

        for index in range(1, len(curve["B"])):
            if np.isclose(
                curve["B"][index],
                curve["B"][index - 1],
                atol=1e-12,
            ):
                flat_regions.append({
                    "H_start": float(curve["H"][index - 1]),
                    "H_end": float(curve["H"][index]),
                    "B": float(curve["B"][index]),
                })

        return flat_regions
