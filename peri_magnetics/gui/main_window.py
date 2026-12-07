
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
    QGridLayout,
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
    QSplitter,
    QSizePolicy,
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
        root_layout = QVBoxLayout(page)
        root_layout.setContentsMargins(10, 8, 10, 8)
        root_layout.setSpacing(8)

        title = QLabel("Core Database")
        title.setStyleSheet(
            "font-size: 26px; font-weight: bold; padding: 5px;"
        )
        description = QLabel(
            "Ferrite Core Database Management"
        )
        description.setStyleSheet("color: gray; padding-left: 8px;")

        root_layout.addWidget(title)
        root_layout.addWidget(description)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        # ---------------------------------------------------------
        # LEFT: View List
        # ---------------------------------------------------------
        left_frame = QFrame()
        left_frame.setFrameShape(QFrame.Shape.StyledPanel)
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(8, 8, 8, 8)

        list_title = QLabel("View List")
        list_title.setStyleSheet("font-size: 17px; font-weight: bold;")
        left_layout.addWidget(list_title)

        filter_layout = QHBoxLayout()
        self.core_search_input = QLineEdit()
        self.core_search_input.setPlaceholderText(
            "Search Manufacturer / Part Number / Size"
        )
        self.core_geometry_filter = QComboBox()
        self.core_geometry_filter.addItems([
            "All Geometries", "EE", "ER", "EQ", "EFD", "ETD", "PQ", "RM"
        ])
        filter_layout.addWidget(self.core_search_input, 3)
        filter_layout.addWidget(self.core_geometry_filter, 1)
        left_layout.addLayout(filter_layout)

        self.core_table = QTableWidget()
        self.core_table.setColumnCount(5)
        self.core_table.setHorizontalHeaderLabels([
            "Manufacturer",
            "Part Number",
            "Geometry",
            "Nominal Size",
            "Core Type",
        ])
        self.core_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.core_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.core_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.core_table.verticalHeader().setVisible(False)
        self.core_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.core_table.setAlternatingRowColors(True)
        left_layout.addWidget(self.core_table, 1)

        action_layout = QHBoxLayout()
        self.new_core_button = QPushButton("New")
        self.copy_core_button = QPushButton("Copy")
        self.edit_core_button = QPushButton("Edit")
        self.delete_core_button = QPushButton("Delete")

        for button in (
            self.new_core_button,
            self.copy_core_button,
            self.edit_core_button,
            self.delete_core_button,
        ):
            button.setMinimumHeight(34)
            action_layout.addWidget(button)

        left_layout.addLayout(action_layout)

        splitter.addWidget(left_frame)

        # ---------------------------------------------------------
        # RIGHT: detail / registration form stack
        # ---------------------------------------------------------
        self.core_right_stack = QStackedWidget()
        self._selected_core_id = None
        self._core_form_mode = "new"
        self._core_form_core_id = None
        self._core_form_source_id = None
        self._core_form_dimension_inputs = {}
        self._core_form_dimension_container = None
        self._core_form_dimension_layout = None

        self.core_empty_page = self._create_core_empty_page()
        self.core_detail_page = self._create_core_detail_page()
        self.core_form_page = self._create_core_form_page()

        self.core_right_stack.addWidget(self.core_empty_page)
        self.core_right_stack.addWidget(self.core_detail_page)
        self.core_right_stack.addWidget(self.core_form_page)

        splitter.addWidget(self.core_right_stack)
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 7)
        splitter.setSizes([430, 770])

        root_layout.addWidget(splitter, 1)

        self.new_core_button.clicked.connect(
            lambda: self.start_core_form("new")
        )
        self.copy_core_button.clicked.connect(
            lambda: self.start_core_form("copy")
        )
        self.edit_core_button.clicked.connect(
            lambda: self.start_core_form("edit")
        )
        self.delete_core_button.clicked.connect(
            self.delete_selected_core
        )

        self.core_search_input.textChanged.connect(
            self.filter_core_table
        )
        self.core_geometry_filter.currentTextChanged.connect(
            self.filter_core_table
        )
        self.core_table.itemDoubleClicked.connect(
            self.on_core_list_double_clicked
        )

        self.core_table.itemSelectionChanged.connect(
            self.on_core_selection_changed
        )

        self.refresh_core_table()

        cores = self.core_db.get_cores()
        if cores:
            self._selected_core_id = cores[0]["core_id"]
            self.show_core_details(self._selected_core_id)
        else:
            self.core_right_stack.setCurrentWidget(self.core_empty_page)

        return page

    def _create_core_empty_page(self):

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        label = QLabel(
            "Select a core from View List\n"
            "or click New to register a core."
        )
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("font-size: 16px; color: gray;")
        layout.addWidget(label)

        return page

    def _create_core_detail_page(self):

        page = QWidget()
        outer_layout = QVBoxLayout(page)
        outer_layout.setContentsMargins(4, 4, 4, 4)
        outer_layout.setSpacing(3)

        # Top: compact horizontal core/material information selectors
        top_frame = QFrame()
        top_frame.setFrameShape(QFrame.Shape.StyledPanel)
        top_layout = QVBoxLayout(top_frame)
        top_layout.setContentsMargins(6, 4, 6, 5)
        top_layout.setSpacing(2)
        top_title = QLabel("Core Information & Available Materials")
        top_title.setStyleSheet("font-weight: bold; font-size: 16px;")
        top_layout.addWidget(top_title)

        info_layout = QGridLayout()
        info_layout.setHorizontalSpacing(10)
        info_layout.setVerticalSpacing(3)

        self.core_detail_manufacturer_combo = QComboBox()
        self.core_detail_geometry_label = QLabel("-")
        self.core_detail_part_number_label = QLabel("-")
        self.core_detail_material_combo = QComboBox()
        for widget in (self.core_detail_geometry_label,
                       self.core_detail_part_number_label):
            widget.setMinimumHeight(30)
            widget.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            widget.setStyleSheet("QLabel { background: palette(base); border: 1px solid palette(mid); padding: 5px; border-radius: 3px; }")

        fields = [
            ("Manufacturer", self.core_detail_manufacturer_combo),
            ("Geometry", self.core_detail_geometry_label),
            ("Part Number", self.core_detail_part_number_label),
            ("Material Name", self.core_detail_material_combo),
        ]
        for column, (caption, widget) in enumerate(fields):
            label = QLabel(caption)
            label.setStyleSheet("font-weight: bold;")
            info_layout.addWidget(label, 0, column)
            info_layout.addWidget(widget, 1, column)
            info_layout.setColumnStretch(column, 1)
        top_layout.addLayout(info_layout)
        outer_layout.addWidget(top_frame)

        material_actions = QHBoxLayout()
        self.add_core_material_button = QPushButton("+ Add Material")
        self.remove_core_material_button = QPushButton("Remove Material")
        self.set_default_core_material_button = QPushButton("Set as Default")
        material_actions.addWidget(self.add_core_material_button)
        material_actions.addWidget(self.remove_core_material_button)
        material_actions.addWidget(self.set_default_core_material_button)
        material_actions.addStretch()
        outer_layout.addLayout(material_actions)

        # Bottom: drawing above dimensions, with magnetic properties alongside
        bottom_layout = QHBoxLayout()
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        bottom_layout.setSpacing(4)

        dimension_frame = QFrame()
        dimension_frame.setFrameShape(QFrame.Shape.StyledPanel)
        dimension_layout = QVBoxLayout(dimension_frame)
        dimension_layout.setContentsMargins(4, 0, 4, 3)
        dimension_layout.setSpacing(0)
        self.core_detail_dimension_layout = dimension_layout

        dimension_title = QLabel("Core Dimensions (mm)", dimension_frame)
        self.core_detail_title_label = dimension_title
        dimension_title.setStyleSheet("font-weight: bold;")
        dimension_title.setContentsMargins(0, 0, 0, 0)
        dimension_title.setFixedHeight(20)
        dimension_layout.addWidget(
            dimension_title,
            alignment=Qt.AlignmentFlag.AlignTop
        )

        # 도면은 별도 메뉴 없이 Core Dimensions 제목 바로 아래,
        # 치수표 바로 위에 표시한다.
        self.core_detail_drawing_label = QLabel()
        self.core_detail_drawing_label.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter
        )
        self.core_detail_drawing_label.setFixedHeight(100)
        self.core_detail_drawing_label.setContentsMargins(0, 0, 0, 0)
        self.core_detail_drawing_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )
        dimension_layout.addWidget(
            self.core_detail_drawing_label,
            alignment=Qt.AlignmentFlag.AlignTop
)

        self.core_detail_dimension_table = QTableWidget()
        self.core_detail_dimension_table.setColumnCount(2)
        self.core_detail_dimension_table.setHorizontalHeaderLabels(["Dimension", "Value"])
        self.core_detail_dimension_table.verticalHeader().setVisible(False)
        self.core_detail_dimension_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.core_detail_dimension_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.core_detail_dimension_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.core_detail_dimension_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.core_detail_dimension_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        dimension_layout.addWidget(self.core_detail_dimension_table)

        magnetic_frame = QFrame()
        magnetic_frame.setFrameShape(QFrame.Shape.StyledPanel)
        magnetic_layout = QVBoxLayout(magnetic_frame)
        magnetic_layout.setContentsMargins(4, 3, 4, 3)
        magnetic_layout.setSpacing(2)
        magnetic_title = QLabel("Magnetic Properties")
        magnetic_title.setStyleSheet("font-weight: bold;")
        magnetic_layout.addWidget(magnetic_title)
        self.core_magnetic_table = QTableWidget()
        self.core_magnetic_table.setColumnCount(3)
        self.core_magnetic_table.setHorizontalHeaderLabels(["Parameter", "Value", "Unit"])
        magnetic_rows = [
            ("Initial Permeability (μi)", "-", "-"),
            ("Saturation Flux Density (Bsat)", "-", "T"),
            ("Effective Area (Ae)", "-", "mm²"),
            ("Effective Length (le)", "-", "mm"),
            ("Core Volume (Ve)", "-", "mm³"),
            ("Inductance Factor (AL)", "-", "nH/N²"),
            ("Core Loss", "-", "kW/m³"),
        ]
        self.core_magnetic_table.setRowCount(len(magnetic_rows))
        for row, values in enumerate(magnetic_rows):
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column == 0:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.core_magnetic_table.setItem(row, column, item)
        self.core_magnetic_table.verticalHeader().setVisible(False)
        self.core_magnetic_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.core_magnetic_table.setWordWrap(False)
        self.core_magnetic_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.core_magnetic_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.core_magnetic_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.core_magnetic_table.setColumnWidth(0, 205)
        self.core_magnetic_table.verticalHeader().setDefaultSectionSize(27)
        self.core_magnetic_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.core_magnetic_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        magnetic_layout.addWidget(self.core_magnetic_table)

        bottom_layout.addWidget(dimension_frame, 1)
        bottom_layout.addWidget(magnetic_frame, 1)
        outer_layout.addLayout(bottom_layout, 1)

        self.add_core_material_button.clicked.connect(self.add_material_to_selected_core)
        self.remove_core_material_button.clicked.connect(self.remove_material_from_selected_core)
        self.set_default_core_material_button.clicked.connect(self.set_selected_core_default_material)
        self.core_detail_manufacturer_combo.currentIndexChanged.connect(self._on_detail_manufacturer_changed)

        return page

    def _create_core_form_page(self):

        page = QWidget()
        outer_layout = QVBoxLayout(page)
        outer_layout.setContentsMargins(8, 8, 8, 8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        layout = QVBoxLayout(content)

        self.core_form_title = QLabel("Register Core")
        self.core_form_title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )
        layout.addWidget(self.core_form_title)

        form_layout = QFormLayout()
        self.core_form_core_type = QComboBox()
        self.core_form_core_type.addItems(["Standard", "Custom"])

        self.core_form_geometry = QComboBox()
        self.core_form_geometry.addItems([
            "EE", "ER", "EQ", "EFD", "ETD", "PQ", "RM"
        ])
        self.core_form_size = QLineEdit()
        self.core_form_size.setPlaceholderText("Enter nominal size")

        manufacturer_row = QHBoxLayout()
        self.core_form_manufacturer = QComboBox()
        self.refresh_core_form_manufacturers()
        add_manufacturer_button = QPushButton("+ Add Manufacturer")
        add_manufacturer_button.clicked.connect(
            lambda: self.open_add_manufacturer_dialog(
                self.core_form_manufacturer
            )
        )
        manufacturer_row.addWidget(self.core_form_manufacturer, 1)
        manufacturer_row.addWidget(add_manufacturer_button)

        self.core_form_part_number = QLineEdit()
        self.core_form_part_number.setPlaceholderText(
            "Enter manufacturer part number"
        )

        form_layout.addRow("Core Type:", self.core_form_core_type)
        form_layout.addRow("Geometry:", self.core_form_geometry)
        form_layout.addRow("Nominal Size:", self.core_form_size)
        form_layout.addRow("Manufacturer:", manufacturer_row)
        form_layout.addRow("Part Number:", self.core_form_part_number)
        layout.addLayout(form_layout)

        drawing_frame = QFrame()
        drawing_frame.setFrameShape(QFrame.Shape.StyledPanel)
        drawing_layout = QVBoxLayout(drawing_frame)
        drawing_title = QLabel("Core Drawing")
        drawing_title.setStyleSheet("font-weight: bold;")
        self.core_form_drawing_label = QLabel()
        self.core_form_drawing_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.core_form_drawing_label.setMinimumHeight(170)
        self.core_form_drawing_label.setMaximumHeight(220)
        drawing_layout.addWidget(drawing_title)
        drawing_layout.addWidget(self.core_form_drawing_label)
        layout.addWidget(drawing_frame)

        dimension_frame = QFrame()
        dimension_frame.setFrameShape(QFrame.Shape.StyledPanel)
        self._core_form_dimension_layout = QFormLayout(dimension_frame)
        self._core_form_dimension_layout.setHorizontalSpacing(30)
        self._core_form_dimension_layout.setVerticalSpacing(7)
        dimension_title = QLabel("Core Dimensions (mm)")
        dimension_title.setStyleSheet("font-weight: bold;")
        layout.addWidget(dimension_title)
        layout.addWidget(dimension_frame)

        layout.addStretch()

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.save_core_form)
        buttons.rejected.connect(self.cancel_core_form)
        outer_layout.addWidget(buttons)

        scroll.setWidget(content)
        outer_layout.insertWidget(0, scroll, 1)

        self.core_form_geometry.currentTextChanged.connect(
            self.rebuild_core_form_dimension_fields
        )
        self.core_form_geometry.currentTextChanged.connect(
            self.update_core_form_drawing
        )

        self.rebuild_core_form_dimension_fields(
            self.core_form_geometry.currentText()
        )
        self.update_core_form_drawing(
            self.core_form_geometry.currentText()
        )

        return page

    def refresh_core_form_manufacturers(self):

        if not hasattr(self, "core_form_manufacturer"):
            return

        current_id = self.core_form_manufacturer.currentData()
        self.core_form_manufacturer.clear()

        for manufacturer in self.manufacturer_db.get_manufacturers():
            self.core_form_manufacturer.addItem(
                manufacturer["manufacturer_name"],
                manufacturer["manufacturer_id"]
            )

        if current_id:
            index = self.core_form_manufacturer.findData(current_id)
            if index >= 0:
                self.core_form_manufacturer.setCurrentIndex(index)

    def update_core_form_drawing(self, geometry):

        drawing_path = (
            Path(__file__).resolve().parents[1]
            / "data" / "cores" / "drawings"
            / f"{str(geometry).upper()}.png"
        )
        pixmap = QPixmap(str(drawing_path))

        if pixmap.isNull():
            self.core_form_drawing_label.setText(
                f"{geometry} Core Drawing Not Found"
            )
            self.core_form_drawing_label.setPixmap(QPixmap())
            return

        self.core_form_drawing_label.setText("")
        self.core_form_drawing_label.setPixmap(
            pixmap.scaled(
                420, 210,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def rebuild_core_form_dimension_fields(self, geometry):

        previous_values = {
            code: field.text()
            for code, field in self._core_form_dimension_inputs.items()
        }

        while self._core_form_dimension_layout.rowCount():
            self._core_form_dimension_layout.removeRow(0)

        self._core_form_dimension_inputs = {}

        definitions = self.core_db.get_dimension_definitions(geometry)
        definitions = sorted(
            definitions,
            key=lambda item: int(item.get("sort_order", 0))
        )

        for definition in definitions:
            code = definition["dimension_code"]
            symbol = definition.get("manufacturer_symbol", code)
            name = definition.get("display_name", code)

            field = QLineEdit()
            field.setPlaceholderText("Enter value in mm")
            field.setFixedWidth(130)
            field.setText(previous_values.get(code, ""))

            self._core_form_dimension_layout.addRow(
                f"{symbol} : {name}", field
            )
            self._core_form_dimension_inputs[code] = field

    def start_core_form(self, mode):

        selected_id = self.get_selected_core_id()

        if mode in ("copy", "edit") and not selected_id:
            QMessageBox.warning(
                self, "Selection Required",
                "Select a core in View List first."
            )
            return

        source_core = None
        if selected_id:
            source_core = next(
                (
                    core for core in self.core_db.get_cores()
                    if core["core_id"] == selected_id
                ),
                None
            )

        if mode in ("copy", "edit") and source_core is None:
            QMessageBox.warning(
                self, "Core Not Found",
                "The selected core could not be found."
            )
            return

        self._core_form_mode = mode
        self._core_form_core_id = (
            selected_id if mode == "edit" else None
        )
        self._core_form_source_id = (
            selected_id if mode == "copy" else None
        )

        self.refresh_core_form_manufacturers()

        if mode == "new":
            self.core_form_title.setText("Register New Core")
            self.core_form_core_type.setCurrentText("Standard")
            self.core_form_geometry.setCurrentText("EE")
            self.core_form_size.clear()
            self.core_form_part_number.clear()
            self.core_form_manufacturer.setCurrentIndex(0)
            self.rebuild_core_form_dimension_fields("EE")

        else:
            self.core_form_title.setText(
                "Edit Core" if mode == "edit" else "Copy Core"
            )
            self.core_form_core_type.setCurrentText(
                source_core.get("core_type", "Standard")
            )
            self.core_form_geometry.setCurrentText(source_core["geometry"])
            self.core_form_size.setText(source_core["nominal_size"])
            self.core_form_part_number.setText(
                source_core["manufacturer_part_number"]
            )
            manufacturer_index = self.core_form_manufacturer.findData(
                source_core["manufacturer_id"]
            )
            self.core_form_manufacturer.setCurrentIndex(
                manufacturer_index
            )

            self.rebuild_core_form_dimension_fields(
                source_core["geometry"]
            )
            source_dimensions = {
                item["dimension_code"]: item["dimension_value"]
                for item in self.core_db.get_core_dimensions(selected_id)
            }
            for code, field in self._core_form_dimension_inputs.items():
                field.setText(str(source_dimensions.get(code, "")))

        self.update_core_form_drawing(
            self.core_form_geometry.currentText()
        )
        self.core_right_stack.setCurrentWidget(self.core_form_page)

    def get_selected_core_id(self):

        if not hasattr(self, "core_table"):
            return None

        selected_rows = self.core_table.selectionModel().selectedRows()
        if not selected_rows:
            return self._selected_core_id

        row = selected_rows[0].row()
        item = self.core_table.item(row, 0)
        if item is None:
            return None

        return item.data(Qt.ItemDataRole.UserRole)

    def filter_core_table(self):

        if not hasattr(self, "core_table"):
            return

        keyword = self.core_search_input.text().strip().lower()
        geometry_filter = self.core_geometry_filter.currentText()

        for row in range(self.core_table.rowCount()):
            searchable = " ".join(
                self.core_table.item(row, column).text().lower()
                if self.core_table.item(row, column) else ""
                for column in range(5)
            )
            geometry = (
                self.core_table.item(row, 2).text()
                if self.core_table.item(row, 2) else ""
            )
            matches_keyword = keyword in searchable
            matches_geometry = (
                geometry_filter == "All Geometries"
                or geometry == geometry_filter
            )
            self.core_table.setRowHidden(
                row, not (matches_keyword and matches_geometry)
            )

    def refresh_core_table(self):

        if not hasattr(self, "core_table"):
            return

        manufacturers = {
            item["manufacturer_id"]: item["manufacturer_name"]
            for item in self.manufacturer_db.get_manufacturers()
        }

        cores = self.core_db.get_cores()
        self.core_table.setRowCount(0)

        for core in cores:
            row = self.core_table.rowCount()
            self.core_table.insertRow(row)

            values = [
                manufacturers.get(core["manufacturer_id"], "Unknown"),
                core.get("manufacturer_part_number", ""),
                core.get("geometry", ""),
                core.get("nominal_size", ""),
                core.get("core_type", "Standard"),
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                if column == 0:
                    item.setData(
                        Qt.ItemDataRole.UserRole, core["core_id"]
                    )
                self.core_table.setItem(row, column, item)

        self.filter_core_table()

    def on_core_selection_changed(self):

        selected = self.core_table.selectionModel().selectedRows()
        if not selected:
            return

        row = selected[0].row()
        item = self.core_table.item(row, 0)
        if item:
            self._selected_core_id = item.data(
                Qt.ItemDataRole.UserRole
            )

    def on_core_list_double_clicked(self, item):

        row = item.row()
        first_item = self.core_table.item(row, 0)
        if first_item is None:
            return

        core_id = first_item.data(Qt.ItemDataRole.UserRole)
        if core_id:
            self._selected_core_id = core_id
            self.show_core_details(core_id)

    def show_core_selection(self, core_table=None):

        if core_table is None or core_table is self.core_table:
            core_id = self.get_selected_core_id()
        else:
            selected = core_table.selectionModel().selectedRows()
            if not selected:
                return
            row = selected[0].row()
            first = core_table.item(row, 0)
            core_id = (
                first.data(Qt.ItemDataRole.UserRole)
                if first else None
            )

        if core_id:
            self._selected_core_id = core_id
            self.show_core_details(core_id)

    def _on_detail_manufacturer_changed(self, index):
        # Display-only selector; saved core data changes only through Edit.
        return

    def show_core_details(self, core_id):

        core = next(
            (
                item for item in self.core_db.get_cores()
                if item["core_id"] == core_id
            ),
            None
        )
        if core is None:
            self.core_right_stack.setCurrentWidget(self.core_empty_page)
            return

        self._selected_core_id = core_id
        manufacturer = next(
            (
                item["manufacturer_name"]
                for item in self.manufacturer_db.get_manufacturers()
                if item["manufacturer_id"] == core["manufacturer_id"]
            ),
            "Unknown"
        )

        mappings = self.core_db.get_core_materials(core_id)
        materials = self.material_db.load_materials()
        material_by_id = {
            item["material_id"]: item for item in materials
        }

        manufacturer_combo = self.core_detail_manufacturer_combo
        manufacturer_combo.blockSignals(True)
        manufacturer_combo.clear()
        manufacturers = self.manufacturer_db.get_manufacturers()
        selected_index = -1
        for index, item in enumerate(manufacturers):
            manufacturer_combo.addItem(item["manufacturer_name"], item["manufacturer_id"])
            if item["manufacturer_id"] == core["manufacturer_id"]:
                selected_index = index
        if selected_index >= 0:
            manufacturer_combo.setCurrentIndex(selected_index)
        manufacturer_combo.blockSignals(False)

        self.core_detail_geometry_label.setText(core["geometry"])
        self.core_detail_part_number_label.setText(core["manufacturer_part_number"])

        material_combo = self.core_detail_material_combo
        material_combo.blockSignals(True)
        material_combo.clear()
        self._detail_material_ids = []
        default_index = 0
        for index, mapping in enumerate(mappings):
            material = material_by_id.get(mapping["material_id"])
            if not material:
                continue
            material_combo.addItem(material.get("material_name", mapping["material_id"]), mapping["material_id"])
            self._detail_material_ids.append(mapping["material_id"])
            if str(mapping.get("is_default", "")).strip().lower() in ("1", "true", "yes"):
                default_index = material_combo.count() - 1
        if material_combo.count():
            material_combo.setCurrentIndex(default_index)
        material_combo.blockSignals(False)

        drawing_path = (
            Path(__file__).resolve().parents[1]
            / "data" / "cores" / "drawings"
            / f'{core["geometry"].upper()}.png'
        )
        pixmap = QPixmap(str(drawing_path))
        if pixmap.isNull():
            self.core_detail_drawing_label.setPixmap(QPixmap())
            self.core_detail_drawing_label.setText(
                f'{core["geometry"]} Core Drawing Not Found'
            )
        else:
            self.core_detail_drawing_label.setText("")

            scaled_pixmap = pixmap.scaled(
                100,
                100,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

            print("Scaled Drawing size:", scaled_pixmap.size())

            self.core_detail_drawing_label.setPixmap(scaled_pixmap)
            self.core_detail_dimension_layout.activate()

            print("===== ACTUAL LAYOUT =====")
            print("Title:", self.core_detail_title_label.geometry())
            print("Drawing:", self.core_detail_drawing_label.geometry())
            print("Table:", self.core_detail_dimension_table.geometry())
            print("=========================")

            print("===== WIDGET PARENT CHECK =====")
            print("Title parent:", type(self.core_detail_title_label.parentWidget()).__name__)
            print("Drawing parent:", type(self.core_detail_drawing_label.parentWidget()).__name__)
            print("Title geometry:", self.core_detail_title_label.geometry())
            print("Drawing geometry:", self.core_detail_drawing_label.geometry())
            print("================================")
            print("Title object:", self.core_detail_title_label)
            print("Title object name:", self.core_detail_title_label.objectName()) 

        dimensions = self.core_db.get_core_dimensions(core_id)
        definitions = {
            item["dimension_code"]: item
            for item in self.core_db.get_dimension_definitions(
                core["geometry"]
            )
        }
        dimensions_by_code = {
            item["dimension_code"]: item for item in dimensions
        }
        ordered_codes = [
            item["dimension_code"]
            for item in sorted(
                definitions.values(),
                key=lambda value: int(value.get("sort_order", 0))
            )
        ]
        for item in dimensions:
            if item["dimension_code"] not in ordered_codes:
                ordered_codes.append(item["dimension_code"])

        dimension_table = self.core_detail_dimension_table
        dimension_table.setRowCount(len(ordered_codes))

        for row, code in enumerate(ordered_codes):
            definition = definitions.get(code, {})
            dimension = dimensions_by_code.get(code, {})
            symbol = definition.get("manufacturer_symbol", code)
            name = definition.get("display_name", code)
            values = [
                f"{symbol} : {name}",
                str(dimension.get("dimension_value", "-")),
            ]
            for column, value in enumerate(values):
                cell = QTableWidgetItem(value)
                if column > 0:
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                dimension_table.setItem(row, column, cell)

        dimension_table.resizeRowsToContents()
        dimension_table.setFixedHeight(
            dimension_table.horizontalHeader().height()
            + sum(dimension_table.rowHeight(row) for row in range(dimension_table.rowCount()))
            + 4
        )
        self.core_magnetic_table.resizeRowsToContents()
        self.core_magnetic_table.setFixedHeight(
            self.core_magnetic_table.horizontalHeader().height()
            + sum(self.core_magnetic_table.rowHeight(row) for row in range(self.core_magnetic_table.rowCount()))
            + 4
        )

        self.core_right_stack.setCurrentWidget(self.core_detail_page)

    def update_core_dimension_table(self, core_id):

        # Compatibility wrapper for the previous UI method.
        self.show_core_details(core_id)

    def open_core_list_dialog(self):

        # Compatibility wrapper: the list is now embedded in the main page.
        self.core_search_input.setFocus()

    def open_standard_core_dialog(self):

        # Compatibility wrapper: registration now appears in the right panel.
        self.start_core_form("new")

    def save_core_form(self):

        mode = self._core_form_mode
        core_id = self._core_form_core_id

        core_type = self.core_form_core_type.currentText()
        geometry = self.core_form_geometry.currentText()
        nominal_size = self.core_form_size.text().strip()
        manufacturer_id = self.core_form_manufacturer.currentData()
        part_number = self.core_form_part_number.text().strip()

        if not nominal_size or not manufacturer_id or not part_number:
            QMessageBox.warning(
                self, "Input Error",
                "Nominal Size, Manufacturer and Part Number are required."
            )
            return

        dimensions = {
            code: field.text().strip()
            for code, field in self._core_form_dimension_inputs.items()
        }
        definitions = self.core_db.get_dimension_definitions(geometry)

        for definition in definitions:
            code = definition["dimension_code"]
            value = dimensions.get(code, "")
            required = str(definition.get("required", "")).strip().lower()
            if required in ("true", "1", "yes") and not value:
                QMessageBox.warning(
                    self, "Input Error",
                    f'{definition.get("display_name", code)} '
                    f'({definition.get("manufacturer_symbol", code)}) is required.'
                )
                return

        has_dimension = False
        for code, value in dimensions.items():
            if not value:
                continue
            try:
                number = float(value)
            except ValueError:
                QMessageBox.warning(
                    self, "Input Error",
                    f"{code} must be a numeric value."
                )
                return
            if number <= 0:
                QMessageBox.warning(
                    self, "Input Error",
                    f"{code} must be greater than zero."
                )
                return
            has_dimension = True

        if not has_dimension:
            QMessageBox.warning(
                self, "Input Error",
                "At least one core dimension is required."
            )
            return

        created_core = None
        try:
            if mode == "edit":
                self.core_db.update_core(
                    core_id,
                    core_type,
                    geometry,
                    nominal_size,
                    manufacturer_id,
                    part_number
                )
                self.core_db.add_core_dimensions(core_id, dimensions)
                saved_core_id = core_id

            else:
                created_core = self.core_db.add_core(
                    core_type,
                    geometry,
                    nominal_size,
                    manufacturer_id,
                    part_number
                )
                saved_core_id = created_core["core_id"]

                self.core_db.add_core_dimensions(
                    saved_core_id, dimensions
                )

                # Copy material mappings only for Copy mode.
                if mode == "copy" and self._core_form_source_id:
                    source_mappings = self.core_db.get_core_materials(
                        self._core_form_source_id
                    )
                    default_assigned = False
                    for mapping in source_mappings:
                        is_default = (
                            str(mapping.get("is_default", "")).lower()
                            in ("1", "true", "yes")
                        ) and not default_assigned
                        self.core_db.add_core_material(
                            saved_core_id,
                            mapping["material_id"],
                            is_default,
                            mapping.get("notes", "")
                        )
                        if is_default:
                            default_assigned = True

        except Exception as error:
            # Roll back a newly created core if a later save step fails.
            if created_core is not None:
                try:
                    failed_id = created_core["core_id"]
                    self.core_db.cores = [
                        item for item in self.core_db.cores
                        if item["core_id"] != failed_id
                    ]
                    self.core_db.save_cores()
                    self.core_db.core_dimensions = [
                        item for item in self.core_db.core_dimensions
                        if item["core_id"] != failed_id
                    ]
                    self.core_db.save_core_dimensions()
                    self.core_db.core_materials = [
                        item for item in self.core_db.core_materials
                        if item["core_id"] != failed_id
                    ]
                    self.core_db.save_core_materials()
                except Exception:
                    pass

            QMessageBox.critical(
                self, "Save Failed", str(error)
            )
            return

        self._selected_core_id = saved_core_id
        self.refresh_core_table()
        self.select_core_in_list(saved_core_id)
        self.show_core_details(saved_core_id)

        QMessageBox.information(
            self, "Saved",
            "Core information and dimensions have been saved."
        )

    def cancel_core_form(self):

        if self._selected_core_id:
            self.show_core_details(self._selected_core_id)
        else:
            self.core_right_stack.setCurrentWidget(self.core_empty_page)

    def select_core_in_list(self, core_id):

        for row in range(self.core_table.rowCount()):
            item = self.core_table.item(row, 0)
            if (
                item
                and item.data(Qt.ItemDataRole.UserRole) == core_id
            ):
                self.core_table.selectRow(row)
                self._selected_core_id = core_id
                return

    def edit_selected_core(self, core_table=None):

        if core_table is not None and core_table is not self.core_table:
            selected = core_table.selectionModel().selectedRows()
            if not selected:
                QMessageBox.warning(
                    self, "Selection Required",
                    "Select a core to edit."
                )
                return
            first = core_table.item(selected[0].row(), 0)
            core_id = first.text() if first else None
            self.select_core_in_list(core_id)
        self.start_core_form("edit")

    def delete_selected_core(self, core_table=None):

        if core_table is not None and core_table is not self.core_table:
            selected = core_table.selectionModel().selectedRows()
            if not selected:
                QMessageBox.warning(
                    self, "Selection Required",
                    "Select a core to delete."
                )
                return
            core_id = core_table.item(selected[0].row(), 0).text()
            row = next(
                (
                    index for index in range(self.core_table.rowCount())
                    if self.core_table.item(index, 0).data(
                        Qt.ItemDataRole.UserRole
                    ) == core_id
                ),
                None
            )
        else:
            selected = self.core_table.selectionModel().selectedRows()
            if not selected:
                QMessageBox.warning(
                    self, "Selection Required",
                    "Select a core to delete."
                )
                return
            row = selected[0].row()
            core_id = self.core_table.item(row, 0).data(
                Qt.ItemDataRole.UserRole
            )

        if not core_id:
            return

        core = next(
            (
                item for item in self.core_db.get_cores()
                if item["core_id"] == core_id
            ),
            None
        )
        part_number = (
            core.get("manufacturer_part_number", "")
            if core else ""
        )

        reply = QMessageBox.question(
            self,
            "Delete Core",
            f"Delete this core?\n\nPart Number: {part_number}",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self.core_db.delete_core(core_id)

            # Remove dependent records to prevent orphaned CSV mappings.
            self.core_db.core_dimensions = [
                item for item in self.core_db.core_dimensions
                if item["core_id"] != core_id
            ]
            self.core_db.save_core_dimensions()

            self.core_db.core_materials = [
                item for item in self.core_db.core_materials
                if item["core_id"] != core_id
            ]
            self.core_db.save_core_materials()

            self._selected_core_id = None
            self.refresh_core_table()

            remaining = self.core_db.get_cores()
            if remaining:
                self._selected_core_id = remaining[0]["core_id"]
                self.select_core_in_list(self._selected_core_id)
                self.show_core_details(self._selected_core_id)
            else:
                self.core_right_stack.setCurrentWidget(
                    self.core_empty_page
                )

            QMessageBox.information(
                self, "Deleted", "Core and related mappings deleted."
            )

        except Exception as error:
            QMessageBox.critical(
                self, "Delete Failed", str(error)
            )

    def add_material_to_selected_core(self):

        core_id = self._selected_core_id
        if not core_id:
            return

        materials = self.material_db.load_materials()
        existing_ids = {
            item["material_id"]
            for item in self.core_db.get_core_materials(core_id)
        }

        dialog = QDialog(self)
        dialog.setWindowTitle("Add Material to Core")
        dialog.resize(380, 170)
        layout = QVBoxLayout(dialog)

        material_combo = QComboBox()
        for material in materials:
            if material["material_id"] not in existing_ids:
                material_combo.addItem(
                    f'{material["manufacturer"]} / '
                    f'{material["material_name"]}',
                    material["material_id"]
                )

        if material_combo.count() == 0:
            QMessageBox.information(
                self, "Materials",
                "No additional material is available to map."
            )
            return

        default_checkbox = QCheckBox("Set as default material")
        layout.addWidget(material_combo)
        layout.addWidget(default_checkbox)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        try:
            self.core_db.add_core_material(
                core_id,
                material_combo.currentData(),
                default_checkbox.isChecked()
            )
            self.show_core_details(core_id)
        except Exception as error:
            QMessageBox.warning(
                self, "Material Mapping Failed", str(error)
            )

    def _selected_material_id(self):

        selected = (
            self.core_info_material_table
            .selectionModel().selectedRows()
        )
        if not selected:
            return None

        row = selected[0].row()
        item = self.core_info_material_table.item(row, 3)
        return item.text() if item and item.text() else None

    def remove_material_from_selected_core(self):

        core_id = self._selected_core_id
        material_id = self._selected_material_id()

        if not core_id or not material_id:
            QMessageBox.information(
                self, "Select Material",
                "Select a material row in the top table first."
            )
            return

        reply = QMessageBox.question(
            self, "Remove Material",
            f"Remove material mapping '{material_id}'?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            self.core_db.remove_core_material(core_id, material_id)
            self.show_core_details(core_id)
        except Exception as error:
            QMessageBox.warning(
                self, "Remove Failed", str(error)
            )

    def set_selected_core_default_material(self):

        core_id = self._selected_core_id
        material_id = self._selected_material_id()

        if not core_id or not material_id:
            QMessageBox.information(
                self, "Select Material",
                "Select a material row in the top table first."
            )
            return

        try:
            self.core_db.set_core_material_default(
                core_id, material_id
            )
            self.show_core_details(core_id)
        except Exception as error:
            QMessageBox.warning(
                self, "Default Material Failed", str(error)
            )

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
