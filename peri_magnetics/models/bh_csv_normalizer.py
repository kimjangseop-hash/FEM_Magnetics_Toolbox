
import re
from pathlib import Path

import numpy as np
import pandas as pd


class BHCSVNormalizer:
    """제조사별 B-H CSV 데이터를 PERI 표준 형식으로 변환한다."""

    def __init__(self):
        self.standard_columns = {}

    @staticmethod
    def normalize_column_name(column_name):
        """CSV 열 이름의 공백과 표기 차이를 정리한다."""
        name = str(column_name).strip()
        name = name.replace("℃", "C")
        name = name.replace("°", "")
        name = re.sub(r"\s+", "", name)
        return name.lower()

    @staticmethod
    def detect_unit(column_name, data_type):
        """열 이름에서 H 또는 B 단위를 확인하고 변환 계수를 반환한다."""
        name = str(column_name).strip().lower()
        compact = re.sub(r"[\s_()\-]", "", name)

        if data_type == "H":

            # kA/m -> A/m
            if compact.endswith("ka/m") or compact.endswith("kaperm"):
                return "kA/m", 1000.0

            # A/m -> A/m
            if compact.endswith("a/m") or compact.endswith("aperm"):
                return "A/m", 1.0

            # Oe -> A/m
            if compact.endswith("oe") or compact.endswith("oersted"):
                return "Oe", 1000.0 / (4.0 * 3.141592653589793)

        elif data_type == "B":

            # mT -> T
            if compact.endswith("mt") or compact.endswith("millitesla"):
                return "mT", 0.001

            # Gauss -> T
            if compact.endswith("gauss") or compact.endswith("g"):
                return "G", 0.0001

            # T -> T
            if compact.endswith("tesla") or compact.endswith("t"):
                return "T", 1.0

        raise ValueError(
            f"단위를 인식할 수 없습니다: {column_name}"
        )

    def detect_columns(self, columns):
        """제조사별 열 이름에서 온도, H/B 종류 및 단위를 찾는다."""
        detected = {}

        for column in columns:
            name = self.normalize_column_name(column)
            name = re.sub(r"[\s_\-]+", "", name)

            # 온도 표기 정규화
            name = name.replace("degc", "c")
            name = name.replace("degreec", "c")

            temperature_match = re.search(
                r"(\d+(?:\.\d+)?)c",
                name
            )

            if temperature_match:
                temperature = float(temperature_match.group(1))
            else:
                temperature_match = re.search(
                    r"(\d+(?:\.\d+)?)",
                    name
                )

                if not temperature_match:
                    continue

                temperature = float(temperature_match.group(1))

            # H 데이터 열 판별
            h_keywords = (
                "magneticfield",
                "fieldstrength",
                "magnetizingforce",
                "magnetisingforce",
                "magneticintensity",
                "magnetizingfield",
                "magnetisingfield",
            )

            is_h = (
                name.startswith("h")
                or any(keyword in name for keyword in h_keywords)
            )

            # B 데이터 열 판별
            b_keywords = (
                "fluxdensity",
                "magneticfluxdensity",
                "magneticinduction",
                "induction",
            )

            is_b = (
                name.startswith("b")
                or any(keyword in name for keyword in b_keywords)
            )

            if not is_h and not is_b:
                continue

            if is_h and is_b:
                raise ValueError(
                    f"열 종류를 명확하게 구분할 수 없습니다: {column}"
                )

            detected.setdefault(temperature, {})

            data_type = "H" if is_h else "B"

            if data_type in detected[temperature]:
                raise ValueError(
                    f"{temperature:g}℃에 중복된 {data_type} 열이 있습니다."
                )

            unit, factor = self.detect_unit(column, data_type)

            detected[temperature][data_type] = {
                "column": column,
                "unit": unit,
                "factor": factor
            }

        for temperature, columns_found in detected.items():
            if "H" not in columns_found or "B" not in columns_found:
                raise ValueError(
                    f"{temperature:g}℃의 H 또는 B 데이터 열이 누락되었습니다."
                )

        if not detected:
            raise ValueError(
                "온도별 H-B 데이터 열을 찾을 수 없습니다."
            )

        return detected
    def normalize_csv(self, source_file, output_file):
        """원본 CSV를 PERI 표준 CSV 형식으로 변환한다."""
        source_file = Path(source_file)
        output_file = Path(output_file)

        try:
            df = pd.read_csv(source_file, encoding="utf-8-sig")
        except UnicodeDecodeError:
            df = pd.read_csv(source_file, encoding="cp949")

        detected = self.detect_columns(df.columns)

        normalized_data = {}
                # 원본 데이터 기본 검사
        if df.empty:
            raise ValueError("CSV 파일에 데이터가 없습니다.")

        if len(df.columns) == 0:
            raise ValueError("CSV 파일에 열이 없습니다.")

        if df.isnull().any().any():
            raise ValueError("CSV 파일에 빈 셀 또는 결측값이 있습니다.")

        for temperature in sorted(detected):

            h_info = detected[temperature]["H"]
            b_info = detected[temperature]["B"]

            h_values = pd.to_numeric(
                df[h_info["column"]],
                errors="raise"
            )

            b_values = pd.to_numeric(
                df[b_info["column"]],
                errors="raise"
            )
                        # 숫자 및 무한대 값 검사
            if not np.isfinite(h_values).all():
                raise ValueError(
                    f"{temperature:g}℃ H 데이터에 무한대 값이 있습니다."
                )

            if not np.isfinite(b_values).all():
                raise ValueError(
                    f"{temperature:g}℃ B 데이터에 무한대 값이 있습니다."
                )
                        # 음수 데이터 검사
            if (h_values < 0).any():
                raise ValueError(
                    f"{temperature:g}℃ H 데이터에 음수 값이 있습니다."
                )

            if (b_values < 0).any():
                raise ValueError(
                    f"{temperature:g}℃ B 데이터에 음수 값이 있습니다."
                )
                        # H와 B 데이터 단조 증가 검사
            if not h_values.is_monotonic_increasing:
                raise ValueError(
                    f"{temperature:g}℃ H 데이터가 단조 증가하지 않습니다."
                )

            if not b_values.is_monotonic_increasing:
                raise ValueError(
                    f"{temperature:g}℃ B 데이터가 단조 증가하지 않습니다."
                )

            # 표준 단위로 변환
            normalized_data[
                f"H {temperature:g}℃ (A/m)"
            ] = h_values * h_info["factor"]

            normalized_data[
                f"B {temperature:g}℃ (T)"
            ] = b_values * b_info["factor"]

        normalized_df = pd.DataFrame(normalized_data)

        output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        normalized_df.to_csv(
            output_file,
            index=False,
            encoding="cp949"
        )

        return {
            "source_file": str(source_file),
            "output_file": str(output_file),
            "temperatures": sorted(detected),
            "data_rows": len(normalized_df),
            "columns": normalized_df.columns.tolist(),
            "unit_conversion": {
                temperature: {
                    data_type: info["unit"]
                    for data_type, info in temperature_data.items()
                }
                for temperature, temperature_data in detected.items()
            }
        }
