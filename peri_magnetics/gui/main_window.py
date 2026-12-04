
import sys
import peri_magnetics.models.core_database as core_module

from pathlib import Path
from peri_magnetics.models.bh_csv_normalizer import BHCSVNormalizer
from peri_magnetics.models.manufacturer_database import ManufacturerDatabase
from peri_magnetics.models.core_database import CoreDatabase
from peri_magnetics.models.material_database import MaterialDatabase



from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QStackedWidget,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QLineEdit,
    QComboBox,
    QAbstractItemView,
    QCheckBox,
    QAbstractScrollArea,
    QFileDialog,
    QMessageBox,
    QDialog,
    QFormLayout,
    QDialogButtonBox,
    QScrollArea,   
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("PERI Technology - Magnetics Design Tool")
        self.resize(1200, 800)

        self.manufacturer_db = ManufacturerDatabase()
        self.core_db = CoreDatabase()
        self.material_db = MaterialDatabase()
        print("Loaded file:", core_module.__file__)
        print("Available methods:", [
            name for name in dir(self.core_db)
            if "dimension" in name
        ])

        self.create_main_ui()

    def create_main_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # 왼쪽 메뉴 영역
        menu_layout = QVBoxLayout()

        logo_label = QLabel()

        logo_path = Path(__file__).resolve().parent / "peri_logo.png"
        logo = QPixmap(str(logo_path))

        if not logo.isNull():
            logo_label.setPixmap(
                logo.scaled(
                    220,
                    80,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )
        else:
            logo_label.setText("PERI Technology")

        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        menu_layout.addWidget(logo_label)

        # 오른쪽 화면 전환 영역
        self.pages = QStackedWidget()

        self.menu_buttons = []

        menu_names = [
            "Dashboard",
            "Material Database",
            "Core Database",
            "Inductor Design",
            "DC Bias Analysis",
            "Temperature Analysis",
        ]

        for index, menu_name in enumerate(menu_names):

            button = QPushButton(menu_name)
            button.setMinimumHeight(45)

            button.clicked.connect(
                lambda checked=False, page=index:
                self.change_page(page)
            )

            menu_layout.addWidget(button)
            self.menu_buttons.append(button)

            if index == 0:
                page = self.create_dashboard_page()
            elif index == 1:
                page = self.create_material_database_page()
            elif index == 2:
                page = self.create_core_database_page()
            else:
                page = self.create_page(menu_name)
                
            self.pages.addWidget(page)

        menu_layout.addStretch()

        main_layout.addLayout(menu_layout, 1)
        main_layout.addWidget(self.pages, 4)

        self.change_page(0)

    
    def create_dashboard_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Dashboard")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; padding: 15px;"
        )
        layout.addWidget(title)

        subtitle = QLabel(
            "PERI Magnetics Design Tool - System Overview"
        )
        subtitle.setStyleSheet(
            "font-size: 14px; color: gray; padding-left: 18px;"
        )
        layout.addWidget(subtitle)

        # 등록된 자성재료 수 확인
        material_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "materials"
            / "material_database.csv"
        )

        material_count = 0

        if material_file.exists():
            import csv

            with open(
                material_file,
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:
                material_count = sum(1 for row in csv.DictReader(file))

        # 현황 카드
        card_layout = QHBoxLayout()

        card_data = [
            ("등록된 자성재료", f"{material_count}개"),
            ("등록된 코어", "준비 중"),
            ("최근 계산 이력", "기록 없음"),
        ]

        for card_title, card_value in card_data:

            card = QFrame()
            card.setFrameShape(QFrame.Shape.StyledPanel)
            card.setStyleSheet(
                "QFrame {"
                "background-color: #F5F7FA;"
                "border: 1px solid #DDE2E8;"
                "border-radius: 8px;"
                "}"
            )

            card_content = QVBoxLayout(card)

            name_label = QLabel(card_title)
            name_label.setStyleSheet(
                "font-size: 14px; color: #555555; border: none;"
            )

            value_label = QLabel(card_value)
            value_label.setStyleSheet(
                "font-size: 25px; font-weight: bold;"
                "color: #263B59; border: none;"
            )

            card_content.addWidget(name_label)
            card_content.addWidget(value_label)

            card_layout.addWidget(card)

        layout.addLayout(card_layout)

        info_title = QLabel("Analysis Modules")
        info_title.setStyleSheet(
            "font-size: 20px; font-weight: bold; padding: 20px 10px 5px;"
        )
        layout.addWidget(info_title)

        info_text = QLabel(
            "• Material Database - 자성재료 및 B-H 데이터 관리\n"
            "• Core Database - 코어 형상 및 사양 관리\n"
            "• Inductor Design - 인덕턴스, 권선수, 갭 설계\n"
            "• DC Bias Analysis - 전류에 따른 인덕턴스 분석\n"
            "• Temperature Analysis - 온도별 특성 비교"
        )
        info_text.setStyleSheet(
            "font-size: 14px; line-height: 1.8; padding: 10px 18px;"
        )

        layout.addWidget(info_text)
        layout.addStretch()

        return page

    
    def create_material_database_page(self):

        import csv

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Material Database")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; padding: 15px;"
        )
        layout.addWidget(title)

        description = QLabel(
            "Registered magnetic materials and B-H data"
        )
        description.setStyleSheet(
            "font-size: 14px; color: gray; padding-left: 18px;"
        )
        layout.addWidget(description)

        # 자성재료 검색 영역
        search_layout = QHBoxLayout()

        self.material_search_input = QLineEdit()
        self.material_search_input.setPlaceholderText(
            "Material ID / Manufacturer / Material Name 검색"
        )

        search_button = QPushButton("Search")
        search_button.clicked.connect(
            self.search_materials
        )

        reset_search_button = QPushButton("Show All")
        reset_search_button.clicked.connect(
            self.refresh_material_table
        )

        search_layout.addWidget(self.material_search_input)
        search_layout.addWidget(search_button)
        search_layout.addWidget(reset_search_button)

        layout.addLayout(search_layout)

        # 신규 자성재료 입력 영역
        input_title = QLabel("Register New Material")
        input_title.setStyleSheet(
            "font-size: 20px; font-weight: bold; padding-top: 15px;"
        )
        layout.addWidget(input_title)

        # 제조사명 입력
        manufacturer_label = QLabel("Manufacturer")
        self.manufacturer_input = QLineEdit()
        self.manufacturer_input.setPlaceholderText(
            "예: TDK, DMEGC, TAIYO YUDEN"
        )

        manufacturer_layout = QHBoxLayout()
        manufacturer_layout.addWidget(manufacturer_label)
        manufacturer_layout.addWidget(self.manufacturer_input)

        layout.addLayout(manufacturer_layout)

        # 재료명 입력
        material_label = QLabel("Material Name")
        self.material_name_input = QLineEdit()
        self.material_name_input.setPlaceholderText(
            "예: PC40, N87"
        )

        material_layout = QHBoxLayout()
        material_layout.addWidget(material_label)
        material_layout.addWidget(self.material_name_input)

        layout.addLayout(material_layout)

        # B-H CSV 파일 및 등록 버튼 영역

        file_action_layout = QHBoxLayout()

        # 첫 번째 영역: CSV 파일 선택 버튼 + 파일 상태
        select_file_layout = QVBoxLayout()

        select_file_button = QPushButton("Select B-H CSV File")
        select_file_button.setMinimumHeight(36)
        select_file_button.clicked.connect(
            self.select_material_csv
        )

        self.selected_csv_label = QLabel("선택된 파일: 없음")

        select_file_layout.addWidget(select_file_button)
        select_file_layout.addWidget(self.selected_csv_label)

        # 두 번째 영역: 데이터 검증 버튼 + 검증 상태
        validate_layout = QVBoxLayout()

        validate_button = QPushButton("Validate B-H Data")
        validate_button.setMinimumHeight(36)
        validate_button.clicked.connect(
            self.validate_material_csv
        )

        self.validation_result_label = QLabel(
            "검증 상태: 아직 검증하지 않았습니다."
        )

        validate_layout.addWidget(validate_button)
        validate_layout.addWidget(self.validation_result_label)

        # 세 번째 영역: 신규 재료 등록 버튼
        register_layout = QVBoxLayout()

        register_button = QPushButton("Register Material")
        register_button.setMinimumHeight(36)
        register_button.clicked.connect(
            self.register_material
        )

        register_layout.addWidget(register_button)
        register_layout.addWidget(QLabel(""))

        # 세 영역을 가로로 배치
        file_action_layout.addLayout(select_file_layout, 1)
        file_action_layout.addLayout(validate_layout, 1)
        file_action_layout.addLayout(register_layout, 1)

        layout.addLayout(file_action_layout)



        self.selected_material_csv = None
        self.bh_normalizer = BHCSVNormalizer()


        # 재료 데이터베이스 파일 경로
        database_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "materials"
            / "material_database.csv"
        )

                # 자성재료 관리 버튼 영역
        management_layout = QHBoxLayout()

        # 선택한 자성재료 삭제 버튼
        delete_button = QPushButton("Delete Selected Material")
        delete_button.setMinimumHeight(30)
        delete_button.clicked.connect(
            self.delete_selected_material
        )

        # B-H CSV 파일 교체 버튼
        replace_csv_button = QPushButton("Replace B-H CSV File")
        replace_csv_button.setMinimumHeight(30)
        replace_csv_button.clicked.connect(
            self.replace_material_csv
        )

        # 선택한 재료 수정 버튼
        edit_button = QPushButton("Edit Selected Material")
        edit_button.setMinimumHeight(30)
        edit_button.clicked.connect(
            self.edit_selected_material
        )

        # 재료 상세 정보 버튼
        detail_button = QPushButton("View Material Details")
        detail_button.setMinimumHeight(30)
        detail_button.clicked.connect(
            self.show_material_details
        )

        management_layout.addWidget(delete_button)
        management_layout.addWidget(replace_csv_button)
        management_layout.addWidget(edit_button)
        management_layout.addWidget(detail_button)

        layout.addLayout(management_layout)

        # 등록 재료 목록
        table = QTableWidget()
        self.material_table = table
        table.setColumnCount(5)

        table.setHorizontalHeaderLabels([
            "Material ID",
            "Manufacturer",
            "Material Name",
            "Temperatures",
            "Data Source",
        ])

        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(table)

        # CSV 데이터 읽기
        if database_file.exists():

            with open(
                database_file,
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:

                reader = csv.DictReader(file)
                materials = list(reader)

            table.setRowCount(len(materials))

            for row_index, material in enumerate(materials):

                values = [
                    material.get("material_id", ""),
                    material.get("manufacturer", ""),
                    material.get("material_name", ""),
                    material.get("available_temperatures_C", ""),
                    material.get("data_source", ""),
                ]

                for column_index, value in enumerate(values):

                    item = QTableWidgetItem(str(value))

                    table.setItem(
                        row_index,
                        column_index,
                        item
                    )

            status_text = (
                f"등록된 자성재료: {len(materials)}개"
            )
           
            self.material_status_label = QLabel(status_text)
            layout.addWidget(self.material_status_label)

        else:

            status_text = "재료 데이터베이스 파일을 찾을 수 없습니다."

        status = QLabel(status_text)
        status.setStyleSheet(
            "font-size: 14px; padding: 10px; color: #263B59;"
        )

        layout.addWidget(status)
        layout.addStretch()

        return page

    
    def select_material_csv(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select B-H CSV File",
            "",
            "CSV Files (*.csv)"
        )

        if not file_path:
            return

        try:
            source_path = Path(file_path)

            normalized_path = (
                Path(__file__).resolve().parents[1]
                / "results"
                / f"{source_path.stem}_normalized.csv"
            )

            result = self.bh_normalizer.normalize_csv(
                source_path,
                normalized_path
            )

            self.selected_material_csv = str(normalized_path)
            
            self.validate_material_csv()

            self.selected_csv_label.setText(
                f"선택된 파일: {source_path.name} (표준 형식 변환 완료)"
            )

            QMessageBox.information(
                self,
                "CSV 변환 완료",
                f"B-H CSV 표준화가 완료되었습니다.\n\n"
                f"온도: {result['temperatures']}℃\n"
                f"데이터 행: {result['data_rows']}\n"
                f"저장 위치: {normalized_path}"
            )

        except Exception as error:
            self.selected_material_csv = None

            self.selected_csv_label.setText(
                "선택된 파일: 없음"
            )

            QMessageBox.critical(
                self,
                "CSV 변환 실패",
                str(error)
            )

    
    
    def validate_material_csv(self):

        if not self.selected_material_csv:
            self.validation_result_label.setText(
                "검증 실패: 먼저 CSV 파일을 선택하세요."
            )
            return

        try:
            import pandas as pd
            import numpy as np
            import re

            from peri_magnetics.models.bh_interpolation import BHInterpolator

            # B-H 데이터 파일 읽기
            validation_df = pd.read_csv(
                self.selected_material_csv,
                encoding="cp949"
            )

            if validation_df.empty:
                raise ValueError("CSV 데이터가 비어 있습니다.")

            if len(validation_df) < 2:
                raise ValueError("B-H 데이터는 최소 2행 이상이어야 합니다.")

            # B-H 보간 모델 생성 및 온도 확인
            bh_model = BHInterpolator(
                csv_path=self.selected_material_csv
            )

            checked_temperatures = []

            # 온도별 H, B 열 검사
            for temperature in bh_model.temperatures:

                h_column = f"H {temperature:g}℃ (A/m)"
                b_column = f"B {temperature:g}℃ (T)"

                if h_column not in validation_df.columns:
                    raise ValueError(f"H 데이터 열이 없습니다: {h_column}")

                if b_column not in validation_df.columns:
                    raise ValueError(f"B 데이터 열이 없습니다: {b_column}")

                # 숫자 형식 검사
                h_values = pd.to_numeric(
                    validation_df[h_column],
                    errors="coerce"
                )

                b_values = pd.to_numeric(
                    validation_df[b_column],
                    errors="coerce"
                )

                # 빈 셀 및 숫자가 아닌 값 검사
                if h_values.isna().any() or b_values.isna().any():
                    raise ValueError(
                        f"{temperature:g}℃ 데이터에 빈 셀 또는 숫자가 아닌 값이 있습니다."
                    )

                # 무한대 및 NaN 검사
                if not np.isfinite(h_values).all():
                    raise ValueError(
                        f"{temperature:g}℃ H 데이터에 유효하지 않은 값이 있습니다."
                    )

                if not np.isfinite(b_values).all():
                    raise ValueError(
                        f"{temperature:g}℃ B 데이터에 유효하지 않은 값이 있습니다."
                    )

                # 음수 검사
                if (h_values < 0).any() or (b_values < 0).any():
                    raise ValueError(
                        f"{temperature:g}℃ 데이터에 음수 값이 있습니다."
                    )

                # H 단조 증가 검사
                if not h_values.is_monotonic_increasing:
                    raise ValueError(
                        f"{temperature:g}℃ H 데이터가 단조 증가하지 않습니다."
                    )

                # B 단조 증가 검사
                if not b_values.is_monotonic_increasing:
                    raise ValueError(
                        f"{temperature:g}℃ B 데이터가 단조 증가하지 않습니다."
                    )

                checked_temperatures.append(temperature)

            self.validation_result_label.setText(
                "검증 완료: PASS | "
                f"데이터 행: {len(validation_df)} | "
                f"온도: {checked_temperatures}℃ | "
                "숫자/결측값/음수/단조 증가 검사 통과"
            )

        except Exception as error:
            self.validation_result_label.setText(
                f"검증 실패: {error}"
            )


    
    def register_material(self):

        from pathlib import Path
        import csv
        import shutil
        import re

        manufacturer = self.manufacturer_input.text().strip()
        material_name = self.material_name_input.text().strip()

        if not manufacturer or not material_name:
            self.validation_result_label.setText(
                "등록 실패: 제조사명과 재료명을 입력하세요."
            )
            return

        if not self.selected_material_csv:
            self.validation_result_label.setText(
                "등록 실패: B-H CSV 파일을 선택하세요."
            )
            return

        if not self.validation_result_label.text().startswith(
            "검증 완료: PASS"
        ):
            self.validation_result_label.setText(
                "등록 실패: 먼저 B-H 데이터 검증을 실행하세요."
            )
            return

        try:
            data_dir = (
                Path(__file__).resolve().parents[1] / "data"
            )
            materials_dir = data_dir / "materials"
            database_file = materials_dir / "material_database.csv"

            safe_manufacturer = re.sub(
                r"[^A-Za-z0-9_-]", "_", manufacturer
            )
            safe_material = re.sub(
                r"[^A-Za-z0-9_-]", "_", material_name
            )

            material_id = (
                f"{safe_manufacturer}_{safe_material}".lower()
            )

            with open(
                database_file,
                "r",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                reader = csv.DictReader(file)
                rows = list(reader)
                fieldnames = reader.fieldnames

            
            duplicate_exists = any(
                row["material_id"].strip().lower()
                == material_id.lower()
                or (
                    row["manufacturer"].strip().lower()
                    == manufacturer.lower()
                    and row["material_name"].strip().lower()
                    == material_name.lower()
                )
                for row in rows
            )

            if duplicate_exists:
                raise ValueError(
                    "이미 등록된 제조사 또는 재료명입니다."
                )


            destination_dir = materials_dir / safe_manufacturer
            destination_dir.mkdir(parents=True, exist_ok=True)

            source_file = Path(self.selected_material_csv)
            destination_file = (
                destination_dir / f"{safe_material}.csv"
            )

            if destination_file.exists():
                raise ValueError(
                    "같은 이름의 B-H 데이터 파일이 이미 존재합니다."
                )

            shutil.copy2(source_file, destination_file)

            import pandas as pd

            df = pd.read_csv(
                destination_file,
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
                raise ValueError("온도 데이터를 찾을 수 없습니다.")

            relative_path = destination_file.relative_to(
                materials_dir
            ).as_posix()

            new_row = {
                "material_id": material_id,
                "manufacturer": manufacturer,
                "material_name": material_name,
                "bh_data_file": relative_path,
                "available_temperatures_C": ";".join(
                    str(int(t)) if t.is_integer() else str(t)
                    for t in temperatures
                ),
                "data_source": "manufacturer_table_derived",
                "notes": "Registered through PERI Magnetics GUI"
            }

            rows.append(new_row)

            with open(
                database_file,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=fieldnames
                )
                writer.writeheader()
                writer.writerows(rows)

            self.validation_result_label.setText(
                f"등록 완료: {material_id}"
            )

            self.refresh_material_table()

        except Exception as error:
            self.validation_result_label.setText(
                f"등록 실패: {error}"
            )

    
    def refresh_material_table(self):

        import csv
        from pathlib import Path

        database_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "materials"
            / "material_database.csv"
        )

        with open(
            database_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            rows = list(csv.DictReader(file))

        self.material_table.setRowCount(len(rows))

        for row_index, row in enumerate(rows):

            values = [
                row["material_id"],
                row["manufacturer"],
                row["material_name"],
                row["available_temperatures_C"],
                row["data_source"]
            ]

            for column_index, value in enumerate(values):
                self.material_table.setItem(
                    row_index,
                    column_index,
                    QTableWidgetItem(value)
                )

        self.material_status_label.setText(
            f"등록된 자성재료: {len(rows)}개"
        )

    
    def delete_selected_material(self):

        import csv
        from pathlib import Path

        selected_rows = self.material_table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Delete Material",
                "삭제할 재료를 먼저 선택하세요."
            )
            return

        row_index = selected_rows[0].row()

        material_id = self.material_table.item(
            row_index, 0
        ).text()

        if material_id.strip().lower() == "tdk_pc40":
            QMessageBox.warning(
                self,
                "Delete Material",
                "기본 재료인 TDK_PC40은 삭제할 수 없습니다."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Delete",
            f"{material_id} 재료를 삭제하시겠습니까?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            materials_dir = (
                Path(__file__).resolve().parents[1]
                / "data"
                / "materials"
            )

            database_file = materials_dir / "material_database.csv"

            with open(
                database_file,
                "r",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                reader = csv.DictReader(file)
                fieldnames = reader.fieldnames
                rows = list(reader)

            target = next(
                (
                    row for row in rows
                    if row["material_id"].strip().lower()
                    == material_id.strip().lower()
                ),
                None
            )

            if target is None:
                raise ValueError("데이터베이스에서 재료를 찾을 수 없습니다.")

            remaining_rows = [
                row for row in rows
                if row["material_id"].strip().lower()
                != material_id.strip().lower()
            ]

            with open(
                database_file,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=fieldnames
                )
                writer.writeheader()
                writer.writerows(remaining_rows)

            csv_file = materials_dir / target["bh_data_file"]
            if csv_file.exists():
                csv_file.unlink()

            self.refresh_material_table()

            QMessageBox.information(
                self,
                "Delete Material",
                f"{material_id} 재료가 삭제되었습니다."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Delete Error",
                f"재료 삭제 실패: {error}"
            )

    
    def edit_selected_material(self):

        import csv
        from pathlib import Path
        from PySide6.QtWidgets import QInputDialog, QMessageBox

        selected_rows = self.material_table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "알림",
                "수정할 재료를 먼저 선택하세요."
            )
            return

        row_index = selected_rows[0].row()
        material_id = self.material_table.item(row_index, 0).text()

        database_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "materials"
            / "material_database.csv"
        )

        with open(
            database_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            rows = list(csv.DictReader(file))
            fieldnames = [
                "material_id",
                "manufacturer",
                "material_name",
                "bh_data_file",
                "available_temperatures_C",
                "data_source",
                "notes"
            ]

        target = next(
            (
                row for row in rows
                if row["material_id"].lower() == material_id.lower()
            ),
            None
        )

        if target is None:
            QMessageBox.warning(self, "오류", "재료 정보를 찾을 수 없습니다.")
            return

        manufacturer, accepted = QInputDialog.getText(
            self,
            "제조사 수정",
            "제조사명:",
            text=target["manufacturer"]
        )

        if not accepted:
            return

        material_name, accepted = QInputDialog.getText(
            self,
            "재료명 수정",
            "재료명:",
            text=target["material_name"]
        )

        if not accepted:
            return

        manufacturer = manufacturer.strip()
        material_name = material_name.strip()

        if not manufacturer or not material_name:
            QMessageBox.warning(
                self,
                "입력 오류",
                "제조사명과 재료명은 비워둘 수 없습니다."
            )
            return

        duplicate_exists = any(
            row is not target
            and row["manufacturer"].strip().lower() == manufacturer.lower()
            and row["material_name"].strip().lower() == material_name.lower()
            for row in rows
        )

        if duplicate_exists:
            QMessageBox.warning(
                self,
                "중복 오류",
                "동일한 제조사와 재료명이 이미 등록되어 있습니다."
            )
            return

        target["manufacturer"] = manufacturer
        target["material_name"] = material_name

        with open(
            database_file,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        self.refresh_material_table()

        QMessageBox.information(
            self,
            "수정 완료",
            "재료 정보가 수정되었습니다."
        )

    
    def replace_material_csv(self):

        import csv
        import re
        import shutil
        import os
        from pathlib import Path
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        from peri_magnetics.models.bh_interpolation import BHInterpolator

        selected_rows = self.material_table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "알림",
                "B-H 파일을 교체할 재료를 먼저 선택하세요."
            )
            return

        row_index = selected_rows[0].row()
        material_id = self.material_table.item(row_index, 0).text()

        database_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "materials"
            / "material_database.csv"
        )

        with open(
            database_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            reader = csv.DictReader(file)
            fieldnames = reader.fieldnames
            rows = list(reader)

        target = next(
            (
                row for row in rows
                if row["material_id"].lower() == material_id.lower()
            ),
            None
        )

        if target is None:
            QMessageBox.warning(
                self,
                "오류",
                "재료 정보를 찾을 수 없습니다."
            )
            return

        source_path, _ = QFileDialog.getOpenFileName(
            self,
            "새 B-H CSV 파일 선택",
            "",
            "CSV Files (*.csv)"
        )

        if not source_path:
            return

        source_file = Path(source_path)

        try:
            new_bh_model = BHInterpolator(
                csv_path=str(source_file)
            )

            temperatures = sorted(new_bh_model.temperatures)

            if not temperatures:
                raise ValueError("온도별 B-H 데이터가 없습니다.")

            destination_file = (
                database_file.parent
                / target["bh_data_file"]
            )

            if not destination_file.exists():
                raise FileNotFoundError(
                    "기존 B-H 데이터 파일을 찾을 수 없습니다."
                )


            temp_file = destination_file.with_name(
                destination_file.name + ".tmp"
            )

            database_temp_file = database_file.with_name(
                database_file.name + ".tmp"
            )

            backup_file = destination_file.with_name(
                destination_file.name + ".bak"
            )

            try:
                # 기존 B-H 파일 백업
                shutil.copy2(destination_file, backup_file)

                # 새 B-H 파일 임시 복사
                shutil.copy2(source_file, temp_file)

                # 온도 정보 갱신
                target["available_temperatures_C"] = ";".join(
                    f"{temperature:g}"
                    for temperature in temperatures
                )

                # 데이터베이스 임시 파일 작성
                with open(
                    database_temp_file,
                    "w",
                    newline="",
                    encoding="utf-8-sig"
                ) as file:
                    writer = csv.DictWriter(
                        file,
                        fieldnames=fieldnames
                    )
                    writer.writeheader()
                    writer.writerows(rows)

                # B-H 파일 교체
                os.replace(temp_file, destination_file)

                try:
                    # 데이터베이스 파일 교체
                    os.replace(database_temp_file, database_file)

                except Exception:
                    # 데이터베이스 교체 실패 시 기존 B-H 파일 복원
                    shutil.copy2(backup_file, destination_file)
                    backup_file.unlink()
                    raise

                # 모든 교체 성공 시 백업 삭제
                backup_file.unlink()

            except Exception:
                # 오류 발생 시 백업 파일이 있으면 원본 복원
                if backup_file.exists():
                    try:
                        shutil.copy2(backup_file, destination_file)
                        backup_file.unlink()
                    except Exception:
                        pass

                raise

            finally:
                # 임시 파일 정리
                if temp_file.exists():
                    temp_file.unlink()

                if database_temp_file.exists():
                    database_temp_file.unlink()


            self.refresh_material_table()

            QMessageBox.information(
                self,
                "교체 완료",
                "B-H CSV 파일이 교체되었습니다.\n"
                f"적용 온도: {temperatures}℃"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "교체 실패",
                str(error)
            )



    def show_material_details(self):

        from pathlib import Path
        import csv

        selected_rows = self.material_table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Material Details",
                "상세 정보를 확인할 재료를 먼저 선택하세요."
            )
            return

        row_index = selected_rows[0].row()

        material_id = self.material_table.item(
            row_index, 0
        ).text()

        materials_dir = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "materials"
        )

        database_file = materials_dir / "material_database.csv"

        try:
            with open(
                database_file,
                "r",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                rows = list(csv.DictReader(file))

            material = next(
                (
                    row for row in rows
                    if row["material_id"].strip().lower()
                    == material_id.strip().lower()
                ),
                None
            )

            if material is None:
                raise ValueError("재료 정보를 찾을 수 없습니다.")

            csv_path = (
                materials_dir / material["bh_data_file"]
            )

            details = (
                f"Material ID: {material['material_id']}\n"
                f"Manufacturer: {material['manufacturer']}\n"
                f"Material Name: {material['material_name']}\n"
                f"Available Temperatures: "
                f"{material['available_temperatures_C']} ℃\n"
                f"Data Source: {material['data_source']}\n"
                f"B-H CSV File: {csv_path}\n"
                f"File Exists: {csv_path.exists()}"
            )

            QMessageBox.information(
                self,
                "Material Details",
                details
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Material Details Error",
                str(error)
            )
    
    def search_materials(self):

        keyword = self.material_search_input.text().strip().lower()

        if not keyword:
            self.refresh_material_table()
            return

        import csv
        from pathlib import Path

        database_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "materials"
            / "material_database.csv"
        )

        with open(
            database_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            rows = list(csv.DictReader(file))

        filtered_rows = [
            row for row in rows
            if keyword in row["material_id"].lower()
            or keyword in row["manufacturer"].lower()
            or keyword in row["material_name"].lower()
        ]

        self.material_table.setRowCount(len(filtered_rows))

        for row_index, row in enumerate(filtered_rows):

            values = [
                row["material_id"],
                row["manufacturer"],
                row["material_name"],
                row["available_temperatures_C"],
                row["data_source"]
            ]

            for column_index, value in enumerate(values):
                self.material_table.setItem(
                    row_index,
                    column_index,
                    QTableWidgetItem(value)
                )

        self.material_status_label.setText(
            f"검색 결과: {len(filtered_rows)}개"
        )

    def create_core_database_page(self):

        page = QWidget()

        main_layout = QVBoxLayout(page)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 8, 12, 8)

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)

        title = QLabel("Core Database")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; padding: 15px;"
        )

        description = QLabel(
            "Ferrite Core Database Management"
        )
        description.setStyleSheet(
            "font-size: 14px; color: gray; padding-left: 18px;"
        )

        layout.addWidget(title)
        layout.addWidget(description)

        # 검색 및 필터 영역
        search_layout = QHBoxLayout()

        self.core_search_input = QLineEdit()
        self.core_search_input.setPlaceholderText(
            "Search Manufacturer / Part Number / Size"
        )
        self.core_search_input.setMinimumHeight(35)

        self.core_geometry_filter = QComboBox()
        self.core_geometry_filter.addItems([
            "All Geometries",
            "EE",
            "ER",
            "EQ",
            "EFD",
            "ETD",
            "PQ",
            "RM",
        ])

        self.core_geometry_filter.setMinimumHeight(35)

        search_layout.addWidget(self.core_search_input, 3)
        search_layout.addWidget(self.core_geometry_filter, 1)

        layout.addLayout(search_layout)

        # 코어 등록 버튼 영역
        register_layout = QHBoxLayout()

        self.register_core_button = QPushButton(
            "+ Register Core"
        )
        self.register_core_button.setMinimumHeight(40)

        self.register_core_button.clicked.connect(
            self.open_standard_core_dialog
        )

        self.view_core_list_button = QPushButton(
            "View List"
        )
        self.view_core_list_button.setMinimumHeight(40)

        self.view_core_list_button.clicked.connect(
            self.open_core_list_dialog
        )

        register_layout.addWidget(self.register_core_button)
        register_layout.addWidget(self.view_core_list_button)

        layout.addLayout(register_layout)

        # 코어 상세 정보 영역
        details_label = QLabel("Core Details")
        details_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; padding-top: 15px;"
        )
        # 도면 및 치수 정보 영역
        core_detail_layout = QHBoxLayout()

        # 왼쪽: 코어 도면
        drawing_frame = QFrame()
        drawing_frame.setFrameShape(QFrame.Shape.StyledPanel)

        drawing_layout = QVBoxLayout(drawing_frame)

        drawing_title = QLabel("Core Drawing")
        drawing_title.setStyleSheet("font-weight: bold;")

        drawing_placeholder = QLabel()
        drawing_placeholder.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        drawing_placeholder.setMinimumHeight(220)

        def update_core_drawing(geometry):
            if geometry == "All Geometries":
                geometry = "EE"

            drawing_path = (
                Path(__file__).resolve().parents[1]
                / "data"
                / "cores"
                / "drawings"
                / f"{geometry.upper()}.png"
            )

            pixmap = QPixmap(str(drawing_path))

            if not pixmap.isNull():
                drawing_placeholder.setPixmap(
                    pixmap.scaled(
                        350,
                        220,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
            else:
                drawing_placeholder.setText(
                    f"{geometry} Core Drawing Not Found"
                )

        self.core_geometry_filter.currentTextChanged.connect(
            update_core_drawing
        )

        update_core_drawing(
            self.core_geometry_filter.currentText()
        )

        drawing_layout.addWidget(drawing_title)
        drawing_layout.addWidget(drawing_placeholder)

        # 오른쪽: 치수 정보
        dimension_frame = QFrame()
        dimension_frame.setFrameShape(QFrame.Shape.StyledPanel)

        dimension_layout = QVBoxLayout(dimension_frame)

        dimension_title = QLabel("Core Dimensions")
        dimension_title.setStyleSheet("font-weight: bold;")

        dimension_table = QTableWidget()
        dimension_table.setColumnCount(3)
        dimension_table.setHorizontalHeaderLabels([
            "Dimension",
            "Value",
            "Unit",
        ])

        dimension_table.setRowCount(9)

        dimension_rows = [
            ("Geometry", "-", "-"),
            ("Size", "-", "-"),
            ("Overall Width", "-", "mm"),
            ("Overall Height", "-", "mm"),
            ("Center Leg Width", "-", "mm"),
            ("Outer Leg Width", "-", "mm"),
            ("Window Width", "-", "mm"),
            ("Window Height", "-", "mm"),
            ("Depth", "-", "mm"),
        ]

        for row, values in enumerate(dimension_rows):
            for column, value in enumerate(values):
                dimension_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(value)
                )

        dimension_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        dimension_table.verticalHeader().setVisible(False)
        dimension_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        dimension_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        dimension_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        dimension_table.resizeRowsToContents()

        dimension_table.setFixedHeight(
            dimension_table.horizontalHeader().height()
            + sum(
                dimension_table.rowHeight(row)
                for row in range(dimension_table.rowCount())
            )
            + 4
        )

        dimension_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        dimension_layout.addWidget(dimension_title)
        dimension_layout.addWidget(dimension_table)

        self.core_dimension_table = dimension_table

        core_detail_layout.addWidget(drawing_frame, 1)
        core_detail_layout.addWidget(dimension_frame, 1)

        layout.addWidget(details_label)

        layout.addLayout(core_detail_layout)

        # 재질 및 자기적 특성 영역
        material_detail_layout = QHBoxLayout()

        # 왼쪽: 재질 목록
        material_frame = QFrame()
        material_frame.setFrameShape(QFrame.Shape.StyledPanel)

        material_layout = QVBoxLayout(material_frame)

        material_title = QLabel("Available Materials")
        material_title.setStyleSheet("font-weight: bold;")

        self.core_material_list = QTableWidget()
        self.core_material_list.setColumnCount(2)
        self.core_material_list.setHorizontalHeaderLabels([
            "Material",
            "Manufacturer",
        ])

        self.core_material_list.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        material_layout.addWidget(material_title)
        material_layout.addWidget(self.core_material_list)

        # 오른쪽: 자기적 특성
        magnetic_frame = QFrame()
        magnetic_frame.setFrameShape(QFrame.Shape.StyledPanel)

        magnetic_layout = QVBoxLayout(magnetic_frame)

        magnetic_title = QLabel("Magnetic Properties")
        magnetic_title.setStyleSheet("font-weight: bold;")

        magnetic_table = QTableWidget()
        magnetic_table.setColumnCount(4)

        magnetic_table.setHorizontalHeaderLabels([
            "Parameter",
            "Value",
            "Unit",
            "Data Source",
        ])

        magnetic_rows = [
            ("Initial Permeability (μi)", "-", "-", "Manufacturer"),
            ("Saturation Flux Density (Bsat)", "-", "T", "Manufacturer"),
            ("Effective Area (Ae)", "-", "mm²", "Calculated"),
            ("Effective Length (le)", "-", "mm", "Calculated"),
            ("Core Volume (Ve)", "-", "mm³", "Calculated"),
            ("Inductance Factor (AL)", "-", "nH/N²", "Manufacturer / Calculated"),
            ("Core Loss", "-", "kW/m³", "Manufacturer"),
        ]

        magnetic_table.setRowCount(len(magnetic_rows))

        for row, values in enumerate(magnetic_rows):
            for column, value in enumerate(values):
                magnetic_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(value)
                )

        magnetic_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        magnetic_table.verticalHeader().setVisible(False)

        magnetic_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        magnetic_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        magnetic_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        magnetic_table.resizeRowsToContents()

        magnetic_table.setFixedHeight(
            magnetic_table.horizontalHeader().height()
            + sum(
                magnetic_table.rowHeight(row)
                for row in range(magnetic_table.rowCount())
            )
            + 4
        )

        magnetic_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        magnetic_layout.addWidget(magnetic_title)
        magnetic_layout.addWidget(magnetic_table)

        # 재질 및 자기적 특성 영역을 좌우로 배치
        material_detail_layout.addWidget(material_frame, 1)
        material_detail_layout.addWidget(magnetic_frame, 1)

        layout.addLayout(material_detail_layout)

        layout.addStretch()

        return page

    def refresh_core_table(self):

        self.core_table.setRowCount(0)

        manufacturers = {
            item["manufacturer_id"]: item["manufacturer_name"]
            for item in self.manufacturer_db.get_manufacturers()
        }

        cores = self.core_db.get_cores()

        for row, core in enumerate(cores):

            self.core_table.insertRow(row)

            values = [
                core["geometry"],
                core["nominal_size"],
                manufacturers.get(core["manufacturer_id"], "Unknown"),
                core["manufacturer_part_number"],
                "-"
            ]

            for column, value in enumerate(values):
                self.core_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value))
                )
    def open_core_list_dialog(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Registered Core List")
        dialog.resize(900, 500)

        layout = QVBoxLayout(dialog)

        # 검색 및 필터 영역
        filter_layout = QHBoxLayout()

        self.core_search_input = QLineEdit()
        self.core_search_input.setPlaceholderText(
            "Search Manufacturer, Part Number, Size..."
        )

        self.core_geometry_filter = QComboBox()
        self.core_geometry_filter.addItems([
            "All Geometries",
            "EE",
            "ER",
            "EQ",
            "EFD",
            "ETD",
            "PQ",
            "RM",
        ])

        filter_layout.addWidget(self.core_search_input, 2)
        filter_layout.addWidget(self.core_geometry_filter, 1)

        layout.addLayout(filter_layout)

        # 코어 데이터 불러오기
        cores = self.core_db.get_cores()

        # 코어 테이블 생성
        core_table = QTableWidget()
        core_table.setColumnCount(6)

        core_table.setHorizontalHeaderLabels([
            "Core ID",
            "Manufacturer",
            "Part Number",
            "Geometry",
            "Size",
            "Material",
        ])

        core_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        core_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        core_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        core_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        manufacturers = {
            item["manufacturer_id"]: item["manufacturer_name"]
            for item in self.manufacturer_db.get_manufacturers()
        }

        core_table.setRowCount(len(cores))

        for row, core in enumerate(cores):

            values = [
                core["core_id"],
                manufacturers.get(core["manufacturer_id"], "Unknown"),
                core["manufacturer_part_number"],
                core["geometry"],
                core["nominal_size"],
                "-"
            ]

            for column, value in enumerate(values):

                core_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value))
                )

        # 검색 및 필터 기능
        def filter_core_list():
            search_text = self.core_search_input.text().strip().lower()
            selected_geometry = self.core_geometry_filter.currentText()

            for row, core in enumerate(cores):
                manufacturer = manufacturers.get(
                    core["manufacturer_id"], "Unknown"
                )

                searchable_text = " ".join([
                    manufacturer,
                    core["manufacturer_part_number"],
                    core["nominal_size"],
                ]).lower()

                matches_search = search_text in searchable_text

                matches_geometry = (
                    selected_geometry == "All Geometries"
                    or core["geometry"] == selected_geometry
                )

                core_table.setRowHidden(
                    row,
                    not (matches_search and matches_geometry)
                )

        # 검색 이벤트 연결
        self.core_search_input.textChanged.connect(
            filter_core_list
        )

        self.core_geometry_filter.currentTextChanged.connect(
            filter_core_list
        )

        layout.addWidget(core_table)

        # 코어 수정 및 삭제 버튼
        action_layout = QHBoxLayout()

        edit_core_button = QPushButton("Edit Selected Core")
        delete_core_button = QPushButton("Delete Selected Core")

        action_layout.addWidget(edit_core_button)
        action_layout.addWidget(delete_core_button)

        layout.addLayout(action_layout)

        edit_core_button.clicked.connect(
            lambda: self.edit_selected_core(core_table)
        )

        delete_core_button.clicked.connect(
            lambda: self.delete_selected_core(core_table)
        )

        core_table.itemDoubleClicked.connect(
            lambda: self.show_core_selection(core_table)
        )

        dialog.exec()

    def update_core_dimension_table(self, core_id):

        dimensions = self.core_db.get_core_dimensions(core_id)

        core = next(
            (
                item for item in self.core_db.get_cores()
                if item["core_id"] == core_id
            ),
            None
        )

        if core is None:
            return

        dimension_values = {
            item["dimension_code"]: item
            for item in dimensions
        }

        table = self.core_dimension_table

        table.item(0, 1).setText(core["geometry"])
        table.item(1, 1).setText(core["nominal_size"])

        dimension_labels = {
            "A": 2,
            "B": 3,
            "C": 4,
            "D": 6,
            "E": 7,
            "F": 8,
        }

        for code, row in dimension_labels.items():

            item = dimension_values.get(code)

            if item:
                table.item(row, 1).setText(
                    str(item["dimension_value"])
                )
                table.item(row, 2).setText(
                    item.get("unit", "mm")
                )
            else:
                table.item(row, 1).setText("-")
                table.item(row, 2).setText("mm")


    def show_core_selection(self, core_table):

        selected_rows = core_table.selectionModel().selectedRows()

        if not selected_rows:
            return

        row = selected_rows[0].row()
        core_id = core_table.item(row, 0).text()

        core = next(
            (
                item for item in self.core_db.get_cores()
                if item["core_id"] == core_id
            ),
            None
        )

        if core is None:
            return

        geometry = core["geometry"].upper()

        drawing_path = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "cores"
            / "drawings"
            / f"{geometry}.png"
        )

        pixmap = QPixmap(str(drawing_path))

        self.update_core_dimension_table(core_id)

        dialog = QDialog(self)

        dialog = QDialog(self)
        dialog.setWindowTitle("Core Details")
        dialog.resize(750, 850)

        layout = QVBoxLayout(dialog)

        # Core Information
        info_layout = QFormLayout()

        manufacturer = core_table.item(row, 1).text()

        info_layout.addRow("Core ID:", QLabel(core["core_id"]))
        info_layout.addRow("Manufacturer:", QLabel(manufacturer))
        info_layout.addRow(
            "Part Number:",
            QLabel(core["manufacturer_part_number"])
        )
        info_layout.addRow("Geometry:", QLabel(core["geometry"]))
        info_layout.addRow("Size:", QLabel(core["nominal_size"]))

        layout.addLayout(info_layout)

        # Core Drawing
        layout.addWidget(QLabel("Core Drawing"))

        drawing_label = QLabel()
        drawing_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        drawing_label.setMinimumHeight(220)

        if not pixmap.isNull():
            drawing_label.setPixmap(
                pixmap.scaled(
                    350,
                    220,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            drawing_label.setText(
                f"{geometry} Core Drawing Not Found"
            )

        layout.addWidget(drawing_label)


        # Core Dimensions
        layout.addWidget(QLabel("Core Dimensions"))

        dimension_table = QTableWidget()
        dimension_table.setColumnCount(6)
        dimension_table.setHorizontalHeaderLabels([
            "Dimension",
            "Value",
            "Unit",
            "Dimension",
            "Value",
            "Unit",
        ])

        dimensions = self.core_db.get_core_dimensions(core_id)


        dimension_definitions = {
            item["dimension_code"]: item
            for item in self.core_db.get_dimension_definitions(geometry)
        }

        row_count = (len(dimensions) + 1) // 2
        dimension_table.setRowCount(row_count)

        for index, item in enumerate(dimensions):

            row = index // 2
            start_column = (index % 2) * 3

            code = item["dimension_code"]

            definition = dimension_definitions.get(code)

            if definition:
                dimension_name = (
                    f'{definition["manufacturer_symbol"]} : '
                    f'{definition["display_name"]}'
                )
            else:
                dimension_name = code

            values = [
                dimension_name,
                str(item["dimension_value"]),
                item.get("unit", "mm"),
            ]

            for offset, value in enumerate(values):
                    cell = QTableWidgetItem(value)
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                    dimension_table.setItem(
                        row,
                        start_column + offset,
                        cell
                    )
        header = dimension_table.horizontalHeader()

        for column in (0, 3):
            header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.Stretch
            )

        for column in (1, 4):
            header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.ResizeToContents
            )

        for column in (2, 5):
            header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.Fixed
            )
            dimension_table.setColumnWidth(column, 45)

        dimension_table.verticalHeader().setVisible(False)
        dimension_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        layout.addWidget(dimension_table)


        # Available Materials
        layout.addWidget(QLabel("Available Materials"))

        material_table = QTableWidget()
        material_table.setColumnCount(4)
        material_table.setHorizontalHeaderLabels([
            "Material ID",
            "Manufacturer",
            "Material Name",
            "Default"
        ])

        material_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        material_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        material_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(material_table)

        # Refresh Material Table
        def refresh_material_table():

            mappings = self.core_db.get_core_materials(core_id)
            materials = self.material_db.load_materials()

            material_table.setRowCount(0)

            for mapping in mappings:

                material = next(
                    (
                        item for item in materials
                        if item["material_id"] == mapping["material_id"]
                    ),
                    None
                )

                if material is None:
                    continue

                table_row = material_table.rowCount()
                material_table.insertRow(table_row)

                values = [
                    material["material_id"],
                    material["manufacturer"],
                    material["material_name"],
                    mapping["is_default"]
                ]

                for column, value in enumerate(values):
                    cell = QTableWidgetItem(str(value))
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                    material_table.setItem(
                        table_row,
                        column,
                        cell
                    )

        # Add Material
        add_button = QPushButton("+ Add Material")

        def open_add_material_dialog():

            materials = self.material_db.load_materials()

            material_dialog = QDialog(dialog)
            material_dialog.setWindowTitle("Add Material")
            material_dialog.resize(350, 150)

            material_layout = QVBoxLayout(material_dialog)
            material_combo = QComboBox()

            existing_ids = [
                mapping["material_id"]
                for mapping in self.core_db.get_core_materials(core_id)
            ]

            for material in materials:
                if material["material_id"] not in existing_ids:
                    material_combo.addItem(
                        material["material_name"],
                        material["material_id"]
                    )

            if material_combo.count() == 0:
                QMessageBox.information(
                    material_dialog,
                    "Information",
                    "All registered materials are already mapped."
                )
                return

            material_layout.addWidget(material_combo)

            default_checkbox = QCheckBox("Set as default material")
            material_layout.addWidget(default_checkbox)

            button_layout = QHBoxLayout()

            save_button = QPushButton("Save")
            cancel_button = QPushButton("Cancel")

            button_layout.addWidget(save_button)
            button_layout.addWidget(cancel_button)

            material_layout.addLayout(button_layout)

            def save_material():

                material_id = material_combo.currentData()

                if not material_id:
                    return

                success = self.core_db.add_core_material(
                    core_id,
                    material_id,
                    default_checkbox.isChecked()
                )

                if success:
                    refresh_material_table()
                    material_dialog.accept()
                else:
                    QMessageBox.warning(
                        material_dialog,
                        "Warning",
                        "Failed to add material mapping."
                    )

            save_button.clicked.connect(save_material)
            cancel_button.clicked.connect(material_dialog.reject)

            material_dialog.exec()

        add_button.clicked.connect(open_add_material_dialog)
        layout.addWidget(add_button)

        # Remove Material
        remove_button = QPushButton("- Remove Selected Material")

        def remove_selected_material():

            selected = material_table.selectionModel().selectedRows()

            if not selected:
                QMessageBox.information(
                    dialog,
                    "Information",
                    "Please select a material first."
                )
                return

            selected_row = selected[0].row()
            material_id = material_table.item(selected_row, 0).text()

            reply = QMessageBox.question(
                dialog,
                "Confirm",
                f"Remove material mapping '{material_id}'?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:

                success = self.core_db.remove_core_material(
                    core_id,
                    material_id
                )

                if success:
                    refresh_material_table()
                else:
                    QMessageBox.warning(
                        dialog,
                        "Warning",
                        "Failed to remove material mapping."
                    )

        remove_button.clicked.connect(remove_selected_material)
        layout.addWidget(remove_button)

                # Set Default Material
        default_button = QPushButton("Set as Default Material")

        def set_default_material():

            selected = material_table.selectionModel().selectedRows()

            if not selected:
                QMessageBox.information(
                    dialog,
                    "Information",
                    "Please select a material first."
                )
                return

            selected_row = selected[0].row()
            material_id = material_table.item(selected_row, 0).text()

            try:
                self.core_db.set_core_material_default(
                    core_id,
                    material_id
                )

                refresh_material_table()

            except Exception as error:
                QMessageBox.warning(
                    dialog,
                    "Warning",
                    f"Failed to change default material: {error}"
                )

        default_button.clicked.connect(set_default_material)
        layout.addWidget(default_button)

        refresh_material_table()

        dialog.exec()


    def edit_selected_core(self, core_table):

        selected_rows = core_table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a core to edit."
            )
            return

        row = selected_rows[0].row()

        core_id = core_table.item(row, 0).text()

        core = next(
            (
                item for item in self.core_db.get_cores()
                if item["core_id"] == core_id
            ),
            None
        )

        if core is None:
            QMessageBox.warning(
                self,
                "Error",
                "Selected core was not found."
            )
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Core")
        dialog.resize(450, 300)

        form_layout = QFormLayout(dialog)

        # Core Type
        core_type_combo = QComboBox()
        core_type_combo.addItems([
            "Standard",
            "Custom",
        ])
        core_type_combo.setCurrentText(
            core.get("core_type", "Standard")
        )

        geometry_combo = QComboBox()
        geometry_combo.addItems([
            "EE", "ER", "EQ", "EFD", "ETD", "PQ", "RM"
        ])
        geometry_combo.setCurrentText(core["geometry"])

        size_input = QLineEdit(core["nominal_size"])

        manufacturer_combo = QComboBox()

        manufacturers = self.manufacturer_db.get_manufacturers()

        for manufacturer in manufacturers:
            manufacturer_combo.addItem(
                manufacturer["manufacturer_name"],
                manufacturer["manufacturer_id"]
            )

        manufacturer_index = manufacturer_combo.findData(
            core["manufacturer_id"]
        )
        manufacturer_combo.setCurrentIndex(manufacturer_index)

        part_number_input = QLineEdit(
            core["manufacturer_part_number"]
        )

        form_layout.addRow("Geometry:", geometry_combo)
        form_layout.addRow("Core Type:", core_type_combo)
        form_layout.addRow("Nominal Size:", size_input)
        form_layout.addRow("Manufacturer:", manufacturer_combo)
        form_layout.addRow("Part Number:", part_number_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        form_layout.addRow(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        try:
            self.core_db.update_core(
                core_id,
                core_type_combo.currentText(),
                geometry_combo.currentText(),
                size_input.text(),
                manufacturer_combo.currentData(),
                part_number_input.text()
            )

            QMessageBox.information(
                self,
                "Success",
                "Core information updated successfully."
            )

            core_table.setItem(row, 1, QTableWidgetItem(
                manufacturer_combo.currentText()
            ))
            core_table.setItem(row, 2, QTableWidgetItem(
                part_number_input.text()
            ))
            core_table.setItem(row, 3, QTableWidgetItem(
                geometry_combo.currentText()
            ))
            core_table.setItem(row, 4, QTableWidgetItem(
                size_input.text()
            ))

        except Exception as e:
            QMessageBox.warning(
                self,
                "Update Failed",
                str(e)
            )        

    def delete_selected_core(self, core_table):

        selected_rows = core_table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a core to delete."
            )
            return

        row = selected_rows[0].row()

        core_id = core_table.item(row, 0).text()
        part_number = core_table.item(row, 2).text()

        reply = QMessageBox.question(
            self,
            "Delete Core",
            f"Are you sure you want to delete this core?\n\n"
            f"Core ID: {core_id}\n"
            f"Part Number: {part_number}",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self.core_db.delete_core(core_id)

            core_table.removeRow(row)

            QMessageBox.information(
                self,
                "Success",
                "Core deleted successfully."
            )

        except Exception as e:
            QMessageBox.warning(
                self,
                "Delete Failed",
                str(e)
            )
                        
    def open_standard_core_dialog(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Register Core")
        dialog.setMinimumWidth(900)

        layout = QVBoxLayout(dialog)
        form_layout = QFormLayout()

        # Core Type
        core_type_combo = QComboBox()
        core_type_combo.addItems([
            "Standard",
            "Custom",
        ])

        # Geometry
        geometry_combo = QComboBox()
        geometry_combo.addItems([
            "EE",
            "ER",
            "EQ",
            "EFD",
            "ETD",
            "PQ",
            "RM",
        ])

        

        # Nominal Size
        size_input = QLineEdit()
        size_input.setPlaceholderText("Enter nominal size")

        # Manufacturer
        manufacturer_layout = QHBoxLayout()
        manufacturer_combo = QComboBox()

        for manufacturer in self.manufacturer_db.get_manufacturers():
            manufacturer_combo.addItem(
                manufacturer["manufacturer_name"],
                manufacturer["manufacturer_id"]
            )

        add_manufacturer_button = QPushButton(
            "+ Add Manufacturer"
        )

        add_manufacturer_button.clicked.connect(
            lambda: self.open_add_manufacturer_dialog(
                manufacturer_combo
            )
        )

        manufacturer_layout.addWidget(manufacturer_combo)
        manufacturer_layout.addWidget(add_manufacturer_button)

        # Manufacturer Part Number
        part_number_input = QLineEdit()
        part_number_input.setPlaceholderText(
            "Enter manufacturer part number"
        )

        form_layout.addRow("Core Type:", core_type_combo)
        form_layout.addRow("Geometry:", geometry_combo)
        form_layout.addRow("Nominal Size:", size_input)
        form_layout.addRow("Manufacturer:", manufacturer_layout)
        form_layout.addRow(
            "Manufacturer Part Number:",
            part_number_input
        )

        layout.addLayout(form_layout)

        # Core Drawing and Dimensions Area
        core_detail_layout = QHBoxLayout()

        # Left: Core Drawing
        drawing_layout = QVBoxLayout()
        drawing_layout.setContentsMargins(0, 10, 0, 0)
        drawing_title = QLabel("Core Drawing")
        drawing_layout.addWidget(drawing_title)

        # Core Drawing Preview
        drawing_image = QLabel()
        drawing_image.setFixedSize(350, 300)
        drawing_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        drawing_image.setScaledContents(False)

        drawing_layout.addWidget(drawing_image)

        # Update Core Drawing by Geometry
        def update_core_drawing(geometry):

            drawing_path = (
                Path(__file__).resolve().parent.parent
                / "data"
                / "cores"
                / "drawings"
                / f"{geometry}.png"
            )

            pixmap = QPixmap(str(drawing_path))

            if not pixmap.isNull():
                drawing_image.setPixmap(
                    pixmap.scaled(
                        drawing_image.size(),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                )
            else:
                drawing_image.clear()

        geometry_combo.currentTextChanged.connect(
            update_core_drawing
        )

        update_core_drawing(geometry_combo.currentText())

        # Right: Core Dimensions
        dimension_layout = QVBoxLayout()
        dimension_layout.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )
        dimension_layout.setContentsMargins(0, 10, 0, 0)

        # Core Dimensions Title
        title_layout = QHBoxLayout()

        dimension_title = QLabel("Core Dimensions (mm)")
        title_layout.addWidget(dimension_title)
        title_layout.addStretch()

        title_layout.setContentsMargins(0, 15, 0, -15)

        dimension_layout.addLayout(title_layout)

        # Core Dimension Inputs
        dimension_form = QFormLayout()
        dimension_form.setHorizontalSpacing(30)

        dimension_layout.addSpacing(20)
        dimension_layout.addLayout(dimension_form)

        dimension_inputs = {}

        def create_dimension_fields(geometry):

            while dimension_form.rowCount():
                dimension_form.removeRow(0)

            dimension_inputs.clear()

            definitions = self.core_db.get_dimension_definitions(
                geometry
            )

            definitions = self.core_db.get_dimension_definitions(
                geometry
            )

            definitions = sorted(
                definitions,
                key=lambda item: int(item["sort_order"])
            )

            for item in definitions:

                code = item["dimension_code"]
                symbol = item["manufacturer_symbol"]
                display_name = item["display_name"]
                view = item["view"]

                input_field = QLineEdit()
                input_field.setPlaceholderText("Enter value in mm")
                input_field.setFixedWidth(120)

                label = f"{symbol} : {display_name}"

                dimension_form.addRow(label, input_field)

                dimension_inputs[code] = input_field

        core_detail_layout.addLayout(drawing_layout, 1)

        dimension_layout.setContentsMargins(150, 0, 0, 0)

        core_detail_layout.addLayout(dimension_layout, 1)

        core_detail_layout.setStretch(0, 1)
        core_detail_layout.setStretch(1, 1)

        layout.addLayout(core_detail_layout)            

        geometry_combo.currentTextChanged.connect(
            create_dimension_fields
        )

        create_dimension_fields(geometry_combo.currentText())

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        def save_core():

            geometry = geometry_combo.currentText()
            core_type = core_type_combo.currentText()
            nominal_size = size_input.text().strip()
            manufacturer_id = manufacturer_combo.currentData()
            manufacturer_part_number = part_number_input.text().strip()

            if not nominal_size:
                QMessageBox.warning(
                    dialog,
                    "Input Error",
                    "Nominal Size is required."
                )
                return

            if not manufacturer_id:
                QMessageBox.warning(
                    dialog,
                    "Input Error",
                    "Please select a Manufacturer."
                )
                return

            dimensions = {}

            for code, input_field in dimension_inputs.items():
                dimensions[code] = input_field.text().strip()

            definitions = self.core_db.get_dimension_definitions(
                geometry
            )

            for item in definitions:

                code = item["dimension_code"]
                display_name = item["display_name"]
                symbol = item["manufacturer_symbol"]

                value = dimensions.get(code, "").strip()

                if item["required"].strip().lower() == "true" and not value:
                    QMessageBox.warning(
                        dialog,
                        "Input Error",
                        f"{display_name} ({symbol}) is required."
                    )
                    return

            for code, value in dimensions.items():

                if not value:
                    continue

                try:
                    numeric_value = float(value)
                except ValueError:
                    QMessageBox.warning(
                        dialog,
                        "Input Error",
                        f"{code} must be a numeric value."
                    )
                    return

                if numeric_value <= 0:
                    QMessageBox.warning(
                        dialog,
                        "Input Error",
                        f"{code} must be greater than zero."
                    )
                    return

            try:
                new_core = self.core_db.add_core(
                    core_type,
                    geometry,
                    nominal_size,
                    manufacturer_id,
                    manufacturer_part_number
                )

                self.core_db.add_core_dimensions(
                    new_core["core_id"],
                    dimensions
                )

            except ValueError as error:
                QMessageBox.warning(
                    dialog,
                    "Registration Error",
                    str(error)
                )
                return

            except Exception as error:
                QMessageBox.critical(
                    dialog,
                    "Save Error",
                    str(error)
                )
                return

            QMessageBox.information(
                dialog,
                "Success",
                "Core and dimensions registered successfully."
            )

            dialog.accept()

        buttons.accepted.connect(save_core)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        dialog.exec()
        
    def open_add_manufacturer_dialog(self, manufacturer_combo):

        dialog = QDialog(self)
        dialog.setWindowTitle("Add Manufacturer")
        dialog.resize(400, 220)

        layout = QVBoxLayout(dialog)
        form_layout = QFormLayout()

        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)
        form_layout.setVerticalSpacing(6)
        form_layout.setHorizontalSpacing(12)

        # Manufacturer Name
        name_input = QLineEdit()
        name_input.setPlaceholderText("Enter manufacturer name")

        # Country
        country_input = QLineEdit()
        country_input.setPlaceholderText("Enter country")

        # Website
        website_input = QLineEdit()
        website_input.setPlaceholderText("Enter website")

        form_layout.addRow("Manufacturer Name:", name_input)
        form_layout.addRow("Country:", country_input)
        form_layout.addRow("Website:", website_input)

        layout.addLayout(form_layout)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        def save_manufacturer():

            manufacturer_name = name_input.text().strip()
            country = country_input.text().strip()
            website = website_input.text().strip()

            if not manufacturer_name:
                QMessageBox.warning(
                    dialog,
                    "Input Error",
                    "Manufacturer Name is required."
                )
                return

            try:
                manufacturer = self.manufacturer_db.add_manufacturer(
                    manufacturer_name,
                    country,
                    website
                )

            except ValueError as error:
                QMessageBox.warning(
                    dialog,
                    "Registration Error",
                    str(error)
                )
                return

            manufacturer_combo.addItem(
                manufacturer["manufacturer_name"],
                manufacturer["manufacturer_id"]
            )

            manufacturer_combo.setCurrentIndex(
                manufacturer_combo.count() - 1
            )

            QMessageBox.information(
                dialog,
                "Success",
                "Manufacturer registered successfully."
            )

            dialog.accept()

        buttons.accepted.connect(save_manufacturer)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        dialog.exec()


    def create_page(self, page_name):

        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel(page_name)
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; padding: 15px;"
        )

        description = QLabel(
            "PERI Magnetics Design and Analysis"
        )

        description.setStyleSheet(
            "font-size: 14px; color: gray; padding-left: 18px;"
        )

        layout.addWidget(title)
        layout.addWidget(description)

        layout.addStretch()

        return page

    def change_page(self, index):

        self.pages.setCurrentIndex(index)

        for button_index, button in enumerate(self.menu_buttons):

            if button_index == index:
                button.setStyleSheet(
                    "background-color: #263B59;"
                    "color: white;"
                    "font-weight: bold;"
                    "padding: 8px;"
                )
            else:
                button.setStyleSheet(
                    "background-color: #F0F2F5;"
                    "color: #222222;"
                    "padding: 8px;"
                )


def main():

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
