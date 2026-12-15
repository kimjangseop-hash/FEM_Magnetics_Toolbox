import csv
import re
from pathlib import Path

from peri_magnetics.models.bh_interpolation import BHInterpolator


class MaterialDatabase:

    def __init__(self):
        self.data_dir = Path(__file__).resolve().parents[1] / "data"

        self.database_file = (
            self.data_dir / "materials" / "material_database.csv"
        )

        self.properties_file = (
            self.data_dir / "materials" / "material_properties.csv"
        )

        self.bh_curves_file = (
            self.data_dir / "materials" / "bh_curves_detailed.csv"
        )

    
    def load_materials(self):
        """
        기존 재질 목록과 통합 B-H CSV의 재질 목록을 결합한다.
        기존 개별 B-H 파일 등록 정보는 유지한다.
        """

        if not self.database_file.exists():
            raise FileNotFoundError(
                f"재료 목록 파일을 찾을 수 없습니다: {self.database_file}"
            )

        with open(
            self.database_file,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            reader = csv.DictReader(file)
            materials = list(reader)

        if not self.bh_curves_file.exists():
            raise FileNotFoundError(
                f"통합 B-H 데이터 파일을 찾을 수 없습니다: "
                f"{self.bh_curves_file}"
            )

        existing_pairs = {
            (
                item["manufacturer"].strip().casefold(),
                item["material_name"].strip().casefold()
            )
            for item in materials
        }

        detailed_materials = {}

        with open(
            self.bh_curves_file,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            reader = csv.reader(file)
            next(reader, None)

            for row in reader:
                if len(row) < 4:
                    continue

                material_name = row[0].strip()
                manufacturer = row[1].strip()

                if not manufacturer or not material_name:
                    continue

                pair = (
                    manufacturer.casefold(),
                    material_name.casefold()
                )

                temperature = float(row[3])

                if pair not in detailed_materials:
                    detailed_materials[pair] = {
                        "manufacturer": manufacturer,
                        "material_name": material_name,
                        "temperatures": set()
                    }

                detailed_materials[pair]["temperatures"].add(
                    temperature
                )

        for pair, data in detailed_materials.items():

            if pair in existing_pairs:
                continue

            manufacturer = data["manufacturer"]
            material_name = data["material_name"]

            material_id = (
                "BH_"
                + re.sub(
                    r"[^A-Za-z0-9]+",
                    "_",
                    f"{manufacturer}_{material_name}"
                ).strip("_").upper()
            )

            available_temperatures = ";".join(
                f"{temp:g}"
                for temp in sorted(data["temperatures"])
            )

            materials.append({
                "material_id": material_id,
                "manufacturer": manufacturer,
                "material_name": material_name,
                "bh_data_file": "",
                "available_temperatures_C": available_temperatures,
                "data_source": "consolidated_bh_csv",
                "notes": "B-H data from bh_curves_detailed.csv"
            })

        return materials


    def load_material_properties(self):
        """
        제조사별 재료 물성 데이터 파일을 읽어 반환한다.
        """

        if not self.properties_file.exists():
            raise FileNotFoundError(
                f"재료 물성 파일을 찾을 수 없습니다: {self.properties_file}"
            )

        with open(
            self.properties_file,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)
            properties = list(reader)

        return properties

    def get_material_property(self, manufacturer, material_name):
        """
        제조사와 재질명으로 물성 정보를 검색한다.
        """

        properties = self.load_material_properties()

        for item in properties:
            if (
                item["manufacturer"].strip().casefold()
                == manufacturer.strip().casefold()
                and
                item["material_name"].strip().casefold()
                == material_name.strip().casefold()
            ):
                return item

        return None

    
    def get_material(self, material_id):
        """
        재료 ID로 재료 정보를 검색한다.
        기존 개별 CSV와 통합 B-H CSV를 구분한다.
        """

        materials = self.load_materials()

        for material in materials:
            if material["material_id"] != material_id:
                continue

            bh_data_file = material.get("bh_data_file", "").strip()

            # 기존 개별 B-H CSV 방식
            if bh_data_file:
                bh_path = self.data_dir / "materials" / bh_data_file

                if not bh_path.exists():
                    raise FileNotFoundError(
                        f"B-H 데이터 파일을 찾을 수 없습니다: {bh_path}"
                    )

                material["bh_data_path"] = bh_path
                material["bh_source"] = "legacy"

            # 신규 통합 B-H CSV 방식
            else:
                bh_path = self.bh_curves_file

                if not bh_path.exists():
                    raise FileNotFoundError(
                        f"통합 B-H 데이터 파일을 찾을 수 없습니다: {bh_path}"
                    )

                material["bh_data_path"] = bh_path
                material["bh_source"] = "consolidated"

            return material

        raise ValueError(
            f"등록되지 않은 재료입니다: {material_id}"
        )


    def search_by_manufacturer(self, manufacturer):
        """
        제조사 이름으로 등록된 재료를 검색한다.
        대소문자를 구분하지 않는다.
        """

        materials = self.load_materials()

        results = [
            material
            for material in materials
            if material["manufacturer"].strip().casefold()
            == manufacturer.strip().casefold()
        ]

        return results

    def search_by_name(self, material_name):
        """
        재료명으로 등록된 재료를 검색한다.
        대소문자를 구분하지 않는다.
        """

        materials = self.load_materials()

        results = [
            material
            for material in materials
            if material["material_name"].strip().casefold()
            == material_name.strip().casefold()
        ]

        return results

    def search_by_id(self, material_id):
        """
        재료 ID로 등록된 재료를 검색한다.
        """

        materials = self.load_materials()

        results = [
            material
            for material in materials
            if material["material_id"].strip().casefold()
            == material_id.strip().casefold()
        ]

        return results

    def print_materials(self, materials):
        """
        검색된 재료 목록을 표 형태로 출력한다.
        """

        if not materials:
            print("검색된 재료가 없습니다.")
            return

        print("-" * 65)
        print(
            f"{'재료 ID':<18}"
            f"{'제조사':<15}"
            f"{'재료명':<15}"
            f"{'지원 온도':<15}"
        )
        print("-" * 65)

        for material in materials:
            print(
                f"{material['material_id']:<18}"
                f"{material['manufacturer']:<15}"
                f"{material['material_name']:<15}"
                f"{material['available_temperatures_C']:<15}"
            )

        print("-" * 65)

    def select_material(self, material_id):
        """
        재료 ID를 입력받아 해당 재료의 B-H 계산기를 생성한다.
        """

        material = self.get_material(material_id)

        bh_model = self.create_bh_interpolator(material_id)

        return bh_model

    
    def create_bh_interpolator(self, material_id):
        """
        재질 데이터 출처에 따라 적절한 B-H 모델을 생성한다.

        legacy       : BHInterpolator
        consolidated : PeriBHModel
        """

        material = self.get_material(material_id)

        if material["bh_source"] == "legacy":
            return BHInterpolator(
                csv_path=material["bh_data_path"]
            )

        elif material["bh_source"] == "consolidated":
            from peri_magnetics.models.peri_bh_model import PeriBHModel

            return PeriBHModel(
                manufacturer=material["manufacturer"],
                material_name=material["material_name"],
                bh_csv_path=self.bh_curves_file,
                properties_csv_path=self.properties_file
            )

        raise ValueError(
            f"지원하지 않는 B-H 데이터 형식입니다: "
            f"{material['bh_source']}"
        )


    def get_available_temperatures(self, material_id):
        """
        실제 B-H 데이터 파일에 존재하는 온도 목록을 반환한다.
        """
        bh_model = self.create_bh_interpolator(material_id)

        return bh_model.temperatures.copy()

    def get_initial_permeability(self, material_id, temperature):
        """
        B-H 데이터의 첫 번째 구간 기울기를 이용해
        초기 상대 투자율을 계산한다.

        단위: 무차원
        """

        import numpy as np

        bh_model = self.create_bh_interpolator(material_id)

        temperature = float(temperature)

        if temperature not in bh_model.temperatures:
            raise ValueError(
                f"지원하지 않는 온도입니다: {temperature}℃"
            )

        curve = bh_model.curves[temperature]

        H = curve["H"]
        B = curve["B"]

        if len(H) < 2 or H[1] <= H[0]:
            raise ValueError("초기 투자율을 계산할 데이터가 부족합니다.")

        mu0 = 4 * np.pi * 1e-7

        initial_slope = (
            (B[1] - B[0]) / (H[1] - H[0])
        )

        return float(initial_slope / mu0)
        

    def validate_material(self, material_id):
        """
        등록된 재료의 B-H 데이터를 검증한다.

        legacy:
            기존 개별 CSV 검증

        consolidated:
            통합 CSV 원본 데이터 및 PeriBHModel 검증
        """

        import pandas as pd
        import numpy as np

        material = self.get_material(material_id)
        bh_path = material["bh_data_path"]

        # ==================================================
        # 1. 기존 개별 CSV 검증: PC40 등
        # ==================================================
        if material["bh_source"] == "legacy":

            df = pd.read_csv(
                bh_path,
                encoding="cp949"
            )

            temperatures = sorted({
                float(match.group(1))
                for column in df.columns
                if (match := re.match(
                    r"^H\s*(-?\d+(?:\.\d+)?)℃\s*\(A/m\)$",
                    column
                ))
            })

            if not temperatures:
                raise ValueError(
                    "B-H 데이터 파일에서 온도별 H 데이터 열을 찾을 수 없습니다."
                )

            required_columns = []

            for temp in temperatures:
                temp_label = f"{temp:g}"

                required_columns.extend([
                    f"H {temp_label}℃ (A/m)",
                    f"B {temp_label}℃ (T)"
                ])

            missing_columns = [
                column for column in required_columns
                if column not in df.columns
            ]

            if missing_columns:
                raise ValueError(
                    f"필수 컬럼이 없습니다: {missing_columns}"
                )

            if df[required_columns].isnull().any().any():
                raise ValueError("B-H 데이터에 결측값이 있습니다.")

            for column in required_columns:
                values = df[column].to_numpy(dtype=float)

                if not np.all(np.isfinite(values)):
                    raise ValueError(
                        f"{column}에 유효하지 않은 숫자가 있습니다."
                    )

                if np.any(np.diff(values) < 0):
                    raise ValueError(
                        f"{column} 데이터가 단조 증가하지 않습니다."
                    )

                if np.any(values < 0):
                    raise ValueError(
                        f"{column}에 음수 데이터가 있습니다."
                    )

            temperature_ranges = {}

            for temp in temperatures:
                temp_label = f"{temp:g}"

                H_column = f"H {temp_label}℃ (A/m)"
                B_column = f"B {temp_label}℃ (T)"

                temperature_ranges[temp] = {
                    "H_min": float(df[H_column].min()),
                    "H_max": float(df[H_column].max()),
                    "B_min": float(df[B_column].min()),
                    "B_max": float(df[B_column].max())
                }

            return {
                "material_id": material_id,
                "material_name": material["material_name"],
                "data_rows": len(df),
                "columns": required_columns,
                "temperature_ranges": temperature_ranges,
                "status": "PASS"
            }

        # ==================================================
        # 2. 통합 CSV 검증: PeriBHModel 재질
        # ==================================================
        elif material["bh_source"] == "consolidated":

            df = pd.read_csv(
                bh_path,
                encoding="utf-8-sig"
            )

            required_columns = [
                "재질명",
                "제조사",
                "온도(℃)",
                "분기",
                "H(A/m)",
                "B(T)"
            ]

            missing_columns = [
                column for column in required_columns
                if column not in df.columns
            ]

            if missing_columns:
                raise ValueError(
                    f"통합 B-H CSV 필수 컬럼이 없습니다: {missing_columns}"
                )

            # 선택한 재질만 추출
            selected_df = df[
                (df["제조사"].astype(str).str.strip().str.casefold()
                == material["manufacturer"].strip().casefold())
                &
                (df["재질명"].astype(str).str.strip().str.casefold()
                == material["material_name"].strip().casefold())
            ].copy()

            if selected_df.empty:
                raise ValueError(
                    f"통합 B-H CSV에 재질 데이터가 없습니다: "
                    f"{material['manufacturer']} / {material['material_name']}"
                )

            # 필수 데이터 결측 검사
            if selected_df[required_columns].isnull().any().any():
                raise ValueError(
                    "통합 B-H 데이터에 결측값이 있습니다."
                )

            # 숫자 데이터 검사
            for column in ["온도(℃)", "H(A/m)", "B(T)"]:
                selected_df[column] = pd.to_numeric(
                    selected_df[column],
                    errors="coerce"
                )

                values = selected_df[column].to_numpy(dtype=float)

                if not np.all(np.isfinite(values)):
                    raise ValueError(
                        f"{column}에 유효하지 않은 숫자가 있습니다."
                    )

            # 온도 및 분기 확인
            temperatures = sorted(
                selected_df["온도(℃)"].unique().tolist()
            )

            branches = sorted(
                selected_df["분기"].astype(str).str.strip().unique().tolist()
            )

            temperature_ranges = {}
            branch_counts = {}

            for temp in temperatures:
                temp_df = selected_df[
                    selected_df["온도(℃)"] == temp
                ]

                temperature_ranges[float(temp)] = {
                    "H_min": float(temp_df["H(A/m)"].min()),
                    "H_max": float(temp_df["H(A/m)"].max()),
                    "B_min": float(temp_df["B(T)"].min()),
                    "B_max": float(temp_df["B(T)"].max())
                }

                branch_counts[float(temp)] = {
                    str(branch): int(count)
                    for branch, count in
                    temp_df["분기"].value_counts().items()
                }

            # PeriBHModel 생성 및 곡선 검증
            model = self.create_bh_interpolator(material_id)

            for temp in model.temperatures:
                curve = model.curves[temp]

                H = np.asarray(curve["H"], dtype=float)
                B = np.asarray(curve["B"], dtype=float)

                if len(H) < 2 or len(B) < 2:
                    raise ValueError(
                        f"{temp}℃ 곡선의 데이터 포인트가 부족합니다."
                    )

                if len(H) != len(B):
                    raise ValueError(
                        f"{temp}℃ 곡선의 H/B 데이터 길이가 다릅니다."
                    )

                if not np.all(np.isfinite(H)):
                    raise ValueError(
                        f"{temp}℃ 곡선에 유효하지 않은 H 값이 있습니다."
                    )

                if not np.all(np.isfinite(B)):
                    raise ValueError(
                        f"{temp}℃ 곡선에 유효하지 않은 B 값이 있습니다."
                    )

                if np.any(np.diff(H) <= 0):
                    raise ValueError(
                        f"{temp}℃ 모델 곡선의 H가 엄격하게 증가하지 않습니다."
                    )

                if np.any(np.diff(B) <= 0):
                    raise ValueError(
                        f"{temp}℃ 모델 곡선의 B가 엄격하게 증가하지 않습니다."
                    )

            return {
                "material_id": material_id,
                "material_name": material["material_name"],
                "manufacturer": material["manufacturer"],
                "data_rows": len(selected_df),
                "columns": required_columns,
                "temperatures": temperatures,
                "branches": branches,
                "branch_counts": branch_counts,
                "temperature_ranges": temperature_ranges,
                "model": type(model).__name__,
                "status": "PASS"
            }

        else:
            raise ValueError(
                f"지원하지 않는 B-H 데이터 형식입니다: "
                f"{material['bh_source']}"
            )
