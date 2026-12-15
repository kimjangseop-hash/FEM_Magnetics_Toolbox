
import csv
from pathlib import Path
from peri_magnetics.models.material_database import MaterialDatabase

class CoreDatabase:

    def __init__(self):
        self.data_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "cores"
            / "standard_cores.csv"
        )

        self.material_db = MaterialDatabase()
        self.cores = []
        self.load_cores()
        self.core_materials_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "cores"
            / "core_materials.csv"
        )

        self.core_materials = []
        self.load_core_materials()
        self.core_dimensions_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "cores"
            / "core_dimensions.csv"
        )

        self.core_dimensions = []
        self.load_core_dimensions()
        self.core_dimension_definitions_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "cores"
            / "core_dimension_definitions.csv"
        )

        self.core_dimension_definitions = []
        self.load_core_dimension_definitions()

        self.core_magnetic_properties_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "cores"
            / "core_magnetic_properties.csv"
        )

        self.core_magnetic_properties = []
        self.load_core_magnetic_properties()

    def load_cores(self):

        self.cores = []

        if not self.data_file.exists():
            return self.cores

        with open(
            self.data_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                if not row.get("core_type"):
                    row["core_type"] = "Standard"

                self.cores.append(row)

        return self.cores

    def get_cores(self):
        return self.cores

    def load_core_materials(self):

        self.core_materials = []

        if not self.core_materials_file.exists():
            return self.core_materials

        with open(
            self.core_materials_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:
                self.core_materials.append(row)

        return self.core_materials

    def load_core_dimensions(self):

        self.core_dimensions = []

        if not self.core_dimensions_file.exists():
            return self.core_dimensions

        with open(
            self.core_dimensions_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:
                self.core_dimensions.append(row)

        return self.core_dimensions


    def load_core_dimension_definitions(self):

        self.core_dimension_definitions = []

        if not self.core_dimension_definitions_file.exists():
            return self.core_dimension_definitions

        with open(
            self.core_dimension_definitions_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                if not row.get("geometry"):
                    continue

                item = {
                    key: (value or "").strip()
                    for key, value in row.items()
                    if key
                }

                self.core_dimension_definitions.append(item)

        return self.core_dimension_definitions


    def load_core_magnetic_properties(self):

        self.core_magnetic_properties = []
        
        if not self.core_magnetic_properties_file.exists():
            return self.core_magnetic_properties

        with open(
            self.core_magnetic_properties_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:
                self.core_magnetic_properties.append(row)

        return self.core_magnetic_properties

    def get_dimension_definitions(self, geometry):

        geometry = str(geometry).strip().upper()

        return [
            item
            for item in self.core_dimension_definitions
            if item["geometry"].strip().upper() == geometry
        ]

    def save_core_dimensions(self):

        fieldnames = [
            "core_id",
            "dimension_code",
            "dimension_value",
            "unit",
        ]

        with open(
            self.core_dimensions_file,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(self.core_dimensions)

    def save_core_magnetic_properties(self):

        fieldnames = [
            "core_id",
            "property_code",
            "manufacturer_value",
            "calculated_value",
            "unit",
            "source",
            "temperature_C",
            "frequency_kHz",
            "flux_density_mT",
            "notes",
        ]

        with open(
            self.core_magnetic_properties_file,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(self.core_magnetic_properties)

    def add_core_magnetic_properties(self, core_id, properties):

        if not any(
            core["core_id"] == core_id
            for core in self.cores
        ):
            raise ValueError("Core ID does not exist.")

        valid_codes = {
            "Ae", "le", "Ve", "AL", "Core Loss"
        }

        updated_properties = []

        for property_code, values in properties.items():

            if property_code not in valid_codes:
                raise ValueError(
                    f"Invalid property code: {property_code}"
                )

            # 기존 데이터 검색
            existing = next(
                (
                    item for item in self.core_magnetic_properties
                    if item["core_id"] == core_id
                    and item["property_code"] == property_code
                ),
                None
            )

            if existing:
                # 기존 데이터 유지
                updated = existing.copy()

                # Manufacturer Data만 갱신
                updated["manufacturer_value"] = str(
                    values.get(
                        "manufacturer_value",
                        existing.get("manufacturer_value", "")
                    )
                ).strip()

                # 나머지 값은 전달된 경우에만 갱신
                for key in [
                    "calculated_value",
                    "unit",
                    "source",
                    "temperature_C",
                    "frequency_kHz",
                    "flux_density_mT",
                    "notes",
                ]:
                    if key in values:
                        updated[key] = values[key]

            else:
                # 신규 데이터 생성
                updated = {
                    "core_id": core_id,
                    "property_code": property_code,
                    "manufacturer_value": str(
                        values.get("manufacturer_value", "")
                    ).strip(),
                    "calculated_value": str(
                        values.get("calculated_value", "")
                    ).strip(),
                    "unit": values.get("unit", ""),
                    "source": values.get("source", ""),
                    "temperature_C": values.get("temperature_C", ""),
                    "frequency_kHz": values.get("frequency_kHz", ""),
                    "flux_density_mT": values.get("flux_density_mT", ""),
                    "notes": values.get("notes", ""),
                }

            updated_properties.append(updated)

        # 해당 코어의 기존 데이터 중 수정 대상만 교체
        for updated in updated_properties:

            self.core_magnetic_properties = [
                item for item in self.core_magnetic_properties
                if not (
                    item["core_id"] == core_id
                    and item["property_code"] == updated["property_code"]
                )
            ]

            self.core_magnetic_properties.append(updated)

        self.save_core_magnetic_properties()

        return updated_properties      


    def remove_core_magnetic_properties(self, core_id, property_code):

        valid_codes = {
            "Ae", "le", "Ve", "AL", "Core Loss"
        }

        if property_code not in valid_codes:
            raise ValueError(
                f"Invalid property code: {property_code}"
            )

        original_count = len(self.core_magnetic_properties)

        self.core_magnetic_properties = [
            item for item in self.core_magnetic_properties
            if not (
                item["core_id"] == core_id
                and item["property_code"] == property_code
            )
        ]

        if len(self.core_magnetic_properties) == original_count:
            return False

        self.save_core_magnetic_properties()

        return True


    def get_core_magnetic_properties(self, core_id):

        return [
            item
            for item in self.core_magnetic_properties
            if item["core_id"] == core_id
        ]

    def add_core_dimensions(self, core_id, dimensions):

        if not any(
            core["core_id"] == core_id
            for core in self.cores
        ):
            raise ValueError("Core ID does not exist.")

        new_dimensions = []

        for dimension_code, dimension_value in dimensions.items():

            value = str(dimension_value).strip()

            if not value:
                continue

            try:
                numeric_value = float(value)
            except ValueError:
                raise ValueError(
                    f"{dimension_code} must be a numeric value."
                )

            # EFD의 q와 K는 0 허용, 음수만 금지
            if (
                dimension_code.strip().lower() in ("q", "k")
                and any(
                    core["core_id"] == core_id
                    and core["geometry"].upper() == "EFD"
                    for core in self.cores
                )
            ):
                invalid = numeric_value < 0
            else:
                invalid = numeric_value <= 0

            if invalid:
                raise ValueError(
                    (
                        f"{dimension_code} must be zero or greater."
                        if dimension_code.strip().lower() in ("q", "k")
                        else f"{dimension_code} must be greater than zero."
                    )
                )

            new_dimensions.append({
                "core_id": core_id,
                "dimension_code": dimension_code,
                "dimension_value": str(numeric_value),
                "unit": "mm",
            })

        if not new_dimensions:
            raise ValueError("At least one dimension is required.")

        self.core_dimensions = [
            item for item in self.core_dimensions
            if item["core_id"] != core_id
        ]

        self.core_dimensions.extend(new_dimensions)

        self.save_core_dimensions()

        return new_dimensions

    def get_core_dimensions(self, core_id):

        return [
            item
            for item in self.core_dimensions
            if item["core_id"] == core_id
        ]  

    def test_dimension_method(self):
        return "Dimension method check"      

    def save_core_materials(self):

        fieldnames = [
            "core_id",
            "material_id",
            "is_default",
            "notes",
        ]

        with open(
            self.core_materials_file,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(self.core_materials)

    def get_core_materials(self, core_id):

        return [
            material
            for material in self.core_materials
            if material["core_id"] == core_id
        ]

    def add_core_material(
        self,
        core_id,
        material_id,
        is_default=False,
        notes=""
    ):

        core_exists = any(
            core["core_id"] == core_id
            for core in self.cores
        )

        if not core_exists:
            raise ValueError("Core not found.")

        material = self.material_db.get_material(material_id)

        existing_materials = self.get_core_materials(core_id)

        for item in existing_materials:

            if item["material_id"] == material_id:
                raise ValueError(
                    "This material is already mapped to this core."
                )

            if is_default and item["is_default"].lower() == "true":
                raise ValueError(
                    "A default material is already assigned to this core."
                )

        new_mapping = {
            "core_id": core_id,
            "material_id": material_id,
            "is_default": str(is_default),
            "notes": notes.strip(),
        }

        self.core_materials.append(new_mapping)
        self.save_core_materials()

        return new_mapping

    def remove_core_material(self, core_id, material_id):

        target = None

        for material in self.core_materials:
            if (
                material["core_id"] == core_id
                and material["material_id"] == material_id
            ):
                target = material
                break

        if target is None:
            raise ValueError("Material mapping not found.")

        self.core_materials.remove(target)

        self.save_core_materials()

        return target

    def set_core_material_default(self, core_id, material_id):

        target = None

        for material in self.core_materials:

            if (
                material["core_id"] == core_id
                and material["material_id"] == material_id
            ):
                target = material

        if target is None:
            raise ValueError("Material mapping not found.")

        for material in self.core_materials:

            if material["core_id"] == core_id:

                if material["material_id"] == material_id:
                    material["is_default"] = "1"
                else:
                    material["is_default"] = "0"

        self.save_core_materials()

        return target

    def add_core(
        self,
        core_type,
        geometry,
        nominal_size,
        manufacturer_id,
        manufacturer_part_number
    ):

        core_type = core_type.strip()
        geometry = geometry.strip()
        nominal_size = nominal_size.strip()
        manufacturer_id = (manufacturer_id or "").strip()
        manufacturer_part_number = manufacturer_part_number.strip()

        if core_type not in ["Standard", "Custom"]:
            raise ValueError("Core Type must be Standard or Custom.")

        if not geometry:
            raise ValueError("Geometry is required.")

        if not nominal_size:
            raise ValueError("Nominal size is required.")

        if not manufacturer_part_number:
            raise ValueError("Manufacturer Part Number is required.")

        for core in self.cores:

            if (
                core["manufacturer_id"] == manufacturer_id
                and core["manufacturer_part_number"].strip().lower()
                == manufacturer_part_number.lower()
            ):
                raise ValueError(
                    "This manufacturer part number already exists."
                )

        existing_numbers = []

        for core in self.cores:
            core_id_value = core["core_id"]

            if core_id_value.startswith("CORE"):
                try:
                    number = int(core_id_value[4:])
                    existing_numbers.append(number)
                except ValueError:
                    continue

        next_number = max(existing_numbers, default=0) + 1

        core_id = f"CORE{next_number:03d}"

        new_core = {
            "core_id": core_id,
            "core_type": core_type,
            "geometry": geometry,
            "nominal_size": nominal_size,
            "manufacturer_id": manufacturer_id,
            "manufacturer_part_number": manufacturer_part_number,
        }

        if self.data_file.exists() and self.data_file.stat().st_size > 0:

            with open(self.data_file, "rb") as check_file:
                check_file.seek(-1, 2)
                last_byte = check_file.read(1)

            if last_byte != b"\n":
                with open(
                    self.data_file,
                    "a",
                    encoding="utf-8-sig"
                ) as file:
                    file.write("\n")


        with open(
            self.data_file,
            "a",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            fieldnames = [
                "core_id",
                "core_type",
                "geometry",
                "nominal_size",
                "manufacturer_id",
                "manufacturer_part_number",
            ]

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            if self.data_file.stat().st_size == 0:
                writer.writeheader()

            writer.writerow(new_core)

        self.cores.append(new_core)

        return new_core
    
    def update_core(
        self,
        core_id,
        core_type,
        geometry,
        nominal_size,
        manufacturer_id,
        manufacturer_part_number
    ):
        core_type = core_type.strip()
        geometry = geometry.strip()
        nominal_size = nominal_size.strip()
        manufacturer_id = (manufacturer_id or "").strip()
        manufacturer_part_number = manufacturer_part_number.strip()

        if core_type not in ["Standard", "Custom"]:
            raise ValueError("Core Type must be Standard or Custom.")

        if not all([
            geometry,
            nominal_size,
            manufacturer_part_number
        ]):
            raise ValueError(
                "Geometry, Nominal Size and Manufacturer Part Number are required."
            )

        target_core = None

        for core in self.cores:

            if core["core_id"] == core_id:
                target_core = core
                continue

            if (
                core["manufacturer_id"] == manufacturer_id
                and core["manufacturer_part_number"].strip().lower()
                == manufacturer_part_number.lower()
            ):
                raise ValueError(
                    "This manufacturer part number already exists."
                )

        if target_core is None:
            raise ValueError("Core not found.")
        
        target_core["core_type"] = core_type
        target_core["geometry"] = geometry
        target_core["nominal_size"] = nominal_size
        target_core["manufacturer_id"] = manufacturer_id
        target_core["manufacturer_part_number"] = (
            manufacturer_part_number
        )

        self.save_cores()

        return target_core


    def delete_core(self, core_id):

        target_core = next(
            (
                core for core in self.cores
                if core["core_id"] == core_id
            ),
            None
        )

        if target_core is None:
            raise ValueError("Core not found.")

        # 1. 코어 기본 정보 삭제
        self.cores = [
            core for core in self.cores
            if core["core_id"] != core_id
        ]
        self.save_cores()

        # 2. 코어 치수 삭제
        self.core_dimensions = [
            item for item in self.core_dimensions
            if item["core_id"] != core_id
        ]
        self.save_core_dimensions()

        # 3. 코어 재료 연결 삭제
        self.core_materials = [
            item for item in self.core_materials
            if item["core_id"] != core_id
        ]
        self.save_core_materials()

        # 4. 코어 자기 특성 삭제
        self.core_magnetic_properties = [
            item for item in self.core_magnetic_properties
            if item["core_id"] != core_id
        ]
        self.save_core_magnetic_properties()

        return target_core


    def save_cores(self):

        fieldnames = [
            "core_id",
            "core_type",
            "geometry",
            "nominal_size",
            "manufacturer_id",
            "manufacturer_part_number",
        ]

        with open(
            self.data_file,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(self.cores)
