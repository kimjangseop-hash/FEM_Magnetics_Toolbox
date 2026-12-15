
import sys
import peri_magnetics.models.core_database as core_module
from peri_magnetics.models.peri_core_effective_parameters import calculate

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
        material_count = len(self.material_db.load_materials())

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

        # Material Database 초기 데이터 로딩
        materials = self.material_db.load_materials()

        table.setRowCount(len(materials))

        for row_index, material in enumerate(materials):

            values = [
                material["material_id"],
                material["manufacturer"],
                material["material_name"],
                material["available_temperatures_C"],
                material["data_source"],
            ]

            for column_index, value in enumerate(values):
                table.setItem(
                    row_index,
                    column_index,
                    QTableWidgetItem(str(value))
                )

        status_text = f"등록된 자성재료: {len(materials)}개"

        self.material_status_label = QLabel(status_text)
        layout.addWidget(self.material_status_label)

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

        from peri_magnetics.models.material_database import MaterialDatabase

        materials = self.material_db.load_materials()

        self.material_table.setRowCount(len(materials))

        for row_index, material in enumerate(materials):

            values = [
                material["material_id"],
                material["manufacturer"],
                material["material_name"],
                material["available_temperatures_C"],
                material["data_source"]
            ]

            for column_index, value in enumerate(values):
                self.material_table.setItem(
                    row_index,
                    column_index,
                    QTableWidgetItem(str(value))
                )

        self.material_status_label.setText(
            f"등록된 자성재료: {len(materials)}개"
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

        if material_id.strip().lower().startswith("bh_"):
            QMessageBox.warning(
                self,
                "Delete Material",
                "통합 B-H 데이터베이스에 등록된 재료입니다.\n"
                "원본 데이터 보호를 위해 GUI에서 삭제할 수 없습니다."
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

            # 다른 재료가 같은 B-H 파일을 사용하는지 확인
            shared_file = any(
                row.get("bh_data_file", "").strip()
                == target["bh_data_file"].strip()
                and row.get("material_id", "").strip().lower()
                != material_id.strip().lower()
                for row in rows
            )

            # B-H 파일 경로 확인
            csv_file = (materials_dir / target["bh_data_file"]).resolve()

            # materials 폴더 외부 파일 삭제 방지
            if materials_dir.resolve() not in csv_file.parents:
                raise ValueError("허용되지 않은 B-H 파일 경로입니다.")

            # 등록 정보 저장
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

            # 다른 재료가 사용하지 않는 경우에만 B-H 파일 삭제
            if csv_file.exists() and not shared_file:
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

        if material_id.strip().lower().startswith("bh_"):
            QMessageBox.warning(
                self,
                "재료 수정",
                "통합 B-H 데이터베이스에 등록된 재료입니다.\n"
                "원본 데이터 보호를 위해 GUI에서 수정할 수 없습니다."
            )
            return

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

        properties_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "materials"
            / "material_properties.csv"
        )

        old_manufacturer = target["manufacturer"].strip()
        old_material_name = target["material_name"].strip()

        # 물성 데이터 읽기
        property_rows = []
        property_fieldnames = []

        if properties_file.exists():
            with open(
                properties_file,
                "r",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                reader = csv.DictReader(file)
                property_rows = list(reader)
                property_fieldnames = reader.fieldnames

        # 기존 제조사 + 재료명이 일치하는 물성 행 확인
        property_matches = [
            row for row in property_rows
            if row["manufacturer"].strip().lower() == old_manufacturer.lower()
            and row["material_name"].strip().lower() == old_material_name.lower()
        ]

        if len(property_matches) > 1:
            QMessageBox.warning(
                self,
                "수정 오류",
                "동일한 물성 데이터가 여러 건 존재합니다.\n"
                "데이터 보호를 위해 수정을 취소합니다."
            )
            return

        # 변경할 데이터 준비
        target["manufacturer"] = manufacturer
        target["material_name"] = material_name

        for property_row in property_matches:
            property_row["manufacturer"] = manufacturer
            property_row["material_name"] = material_name

        # 원본 파일 백업
        database_backup = database_file.read_bytes()
        properties_backup = (
            properties_file.read_bytes()
            if properties_file.exists()
            else None
        )

        try:
            # Material Database 저장
            with open(
                database_file,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)

            # Material Properties 저장
            if property_matches:
                with open(
                    properties_file,
                    "w",
                    newline="",
                    encoding="utf-8-sig"
                ) as file:
                    writer = csv.DictWriter(
                        file,
                        fieldnames=property_fieldnames
                    )
                    writer.writeheader()
                    writer.writerows(property_rows)

        except Exception as e:
            # 오류 발생 시 두 파일 모두 원상 복구
            database_file.write_bytes(database_backup)

            if properties_backup is not None:
                properties_file.write_bytes(properties_backup)

            QMessageBox.critical(
                self,
                "저장 오류",
                "재료 정보 저장에 실패했습니다.\n"
                "원본 데이터를 복구했습니다.\n\n"
                f"오류 내용: {e}"
            )
            return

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

        selected_rows = self.material_table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Material Details",
                "상세 정보를 확인할 재료를 먼저 선택하세요."
            )
            return

        row_index = selected_rows[0].row()
        material_id = self.material_table.item(row_index, 0).text()

        try:
            material = self.material_db.get_material(material_id)
            validation = self.material_db.validate_material(material_id)

            csv_path = material["bh_data_path"]

            details = (
                f"Material ID: {material['material_id']}\n"
                f"Manufacturer: {material['manufacturer']}\n"
                f"Material Name: {material['material_name']}\n"
                f"Available Temperatures: "
                f"{material['available_temperatures_C']} °C\n"
                f"Data Source: {material['data_source']}\n"
                f"B-H CSV File: {csv_path}\n"
                f"File Exists: {csv_path.exists()}\n\n"
                f"===== B-H Validation =====\n"
                f"Status: {validation['status']}\n"
                f"Data Rows: {validation['data_rows']}\n"
                f"Model: {validation.get('model', 'BHInterpolator')}\n"
            )

            if "temperatures" in validation:
                details += (
                    f"Temperatures: {validation['temperatures']}\n"
                    f"Branch Counts:\n"
                )

                for temp, counts in validation["branch_counts"].items():
                    details += f"  {temp} °C: {counts}\n"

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

        materials = self.material_db.load_materials()

        filtered_rows = [
            material for material in materials
            if keyword in str(material["material_id"]).lower()
            or keyword in str(material["manufacturer"]).lower()
            or keyword in str(material["material_name"]).lower()
        ]

        self.material_table.setRowCount(len(filtered_rows))

        for row_index, material in enumerate(filtered_rows):

            values = [
                material["material_id"],
                material["manufacturer"],
                material["material_name"],
                material["available_temperatures_C"],
                material["data_source"]
            ]

            for column_index, value in enumerate(values):
                self.material_table.setItem(
                    row_index,
                    column_index,
                    QTableWidgetItem(str(value))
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

        # Core information and detail page
        self._selected_core_id = None
        self._core_form_mode = "new"
        self._core_form_core_id = None
        self._core_form_source_id = None
        self._core_form_dimension_inputs = {}
        self._core_form_dimension_container = None
        self._core_form_dimension_layout = None

        self.core_empty_page = self._create_core_empty_page()
        self.core_detail_page = self._create_core_detail_page()

        self.core_right_stack = QStackedWidget()
        self.core_right_stack.addWidget(self.core_empty_page)
        self.core_right_stack.addWidget(self.core_detail_page)

        root_layout.addWidget(self.core_right_stack, 1)

        # Initial state
        self._selected_core_id = None
        self._selected_part_number = None
        self._selected_material_id = None

        self.core_right_stack.setCurrentWidget(
            self.core_detail_page
        )
        self._refresh_core_part_numbers()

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
        outer_layout.setSpacing(6)

        # ---------------------------------------------------------
        # Core Information
        # ---------------------------------------------------------
        top_frame = QFrame()
        top_frame.setFrameShape(QFrame.Shape.StyledPanel)
        top_layout = QVBoxLayout(top_frame)
        top_layout.setContentsMargins(8, 6, 8, 8)
        top_layout.setSpacing(6)

        top_title = QLabel("Core Information")
        top_title.setStyleSheet("font-weight: bold; font-size: 16px;")
        top_layout.addWidget(top_title)

        info_layout = QGridLayout()
        info_layout.setHorizontalSpacing(10)
        info_layout.setVerticalSpacing(4)

        self.core_detail_manufacturer_combo = QComboBox()
        self.core_detail_geometry_combo = QComboBox()
        self.core_detail_geometry_combo.addItems([
            "EE", "ER", "EQ", "EFD", "PQ",
        ])

        self.core_detail_part_number_combo = QComboBox()
        self.core_detail_part_number_combo.setEditable(True)
        self.core_detail_part_number_combo.setInsertPolicy(
            QComboBox.InsertPolicy.NoInsert
        )
        self.core_detail_part_number_combo.setMinimumWidth(180)

        self.core_detail_material_combo = QComboBox()


        fields = [
            ("Geometry", self.core_detail_geometry_combo),
            ("Part Number", self.core_detail_part_number_combo),
            ("Manufacturer", self.core_detail_manufacturer_combo),
            ("Material Name", self.core_detail_material_combo),
        ]

        for column, (caption, widget) in enumerate(fields):
            label = QLabel(caption)
            label.setStyleSheet("font-weight: bold;")
            info_layout.addWidget(label, 0, column)
            info_layout.addWidget(widget, 1, column)
            info_layout.setColumnStretch(column, 1)

        top_layout.addLayout(info_layout)


        # Core Registration / Edit Fields
        self.core_form_widget = QWidget()
        form_layout = QGridLayout(self.core_form_widget)
        form_layout.setContentsMargins(0, 5, 0, 5)
        form_layout.setHorizontalSpacing(10)
        form_layout.setVerticalSpacing(5)

        self.core_form_core_type = QComboBox()
        self.core_form_core_type.addItems(["Standard", "Custom"])

        self.core_form_geometry = QComboBox()
        self.core_form_geometry.addItems([
            "EE", "ER", "EQ", "EFD", "PQ"
        ])

        self.core_form_size = QLineEdit()

        self.core_form_manufacturer = QComboBox()

        self.core_form_part_number = QLineEdit()

        form_fields = [
            ("Core Type", self.core_form_core_type),
            ("Geometry", self.core_form_geometry),
            ("Nominal Size", self.core_form_size),
            ("Manufacturer", self.core_form_manufacturer),
            ("Part Number", self.core_form_part_number),
        ]

        for column, (caption, widget) in enumerate(form_fields):
            label = QLabel(caption)
            label.setStyleSheet("font-weight: bold;")
            form_layout.addWidget(label, 0, column)
            form_layout.addWidget(widget, 1, column)
            form_layout.setColumnStretch(column, 1)

        # ---------------------------------------------------------
        # Registration Drawing + Dimension Input
        # ---------------------------------------------------------
        self.core_form_dimension_container = QWidget()

        form_dimension_layout = QHBoxLayout(
            self.core_form_dimension_container
        )
        form_dimension_layout.setContentsMargins(0, 5, 0, 5)
        form_dimension_layout.setSpacing(15)

        # 왼쪽: Core Drawing
        self.core_form_drawing_label = QLabel()
        self.core_form_drawing_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.core_form_drawing_label.setMinimumWidth(300)
        self.core_form_drawing_label.setMinimumHeight(250)
        self.core_form_drawing_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        form_dimension_layout.addWidget(
            self.core_form_drawing_label, 1
        )

        # 오른쪽: Dimension Input
        self._core_form_dimension_layout = QFormLayout()
        self._core_form_dimension_layout.setContentsMargins(
            5, 5, 5, 5
        )
        self._core_form_dimension_layout.setHorizontalSpacing(20)
        self._core_form_dimension_layout.setVerticalSpacing(8)

        dimension_input_widget = QWidget()

        dimension_input_outer_layout = QVBoxLayout(
            dimension_input_widget
        )
        dimension_input_outer_layout.setContentsMargins(
            0, 20, 0, 0
        )

        dimension_input_outer_layout.addLayout(
            self._core_form_dimension_layout
        )

        form_dimension_layout.addWidget(
            dimension_input_widget, 1
        )

        form_layout.addWidget(
            self.core_form_dimension_container, 2, 0, 1, 5
        )

        self.core_form_widget.hide()
        top_layout.addWidget(self.core_form_widget)

        # Save / Cancel Buttons
        self.core_form_button_widget = QWidget()
        form_button_layout = QHBoxLayout(self.core_form_button_widget)
        form_button_layout.setContentsMargins(0, 0, 0, 0)

        self.core_form_save_button = QPushButton("Save")
        self.core_form_cancel_button = QPushButton("Cancel")

        form_button_layout.addStretch()
        form_button_layout.addWidget(self.core_form_save_button)
        form_button_layout.addWidget(self.core_form_cancel_button)

        self.core_form_button_widget.hide()
        top_layout.addWidget(self.core_form_button_widget)

        # Core management buttons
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
            button.setMinimumHeight(32)
            action_layout.addWidget(button)

        action_layout.addStretch()
        top_layout.addLayout(action_layout)

        outer_layout.addWidget(top_frame)

        # ---------------------------------------------------------
        # Material Information
        # ---------------------------------------------------------
        self.core_material_frame = QFrame()
        material_frame = self.core_material_frame
        material_frame.setFrameShape(QFrame.Shape.StyledPanel)
        material_layout = QHBoxLayout(material_frame)
        material_layout.setContentsMargins(8, 5, 8, 5)

        material_title = QLabel("Material Information")
        material_title.setStyleSheet("font-weight: bold;")
        material_layout.addWidget(material_title)

        self.add_core_material_button = QPushButton("+ Add Material")
        self.remove_core_material_button = QPushButton("Remove Material")
        self.set_default_core_material_button = QPushButton("Set as Default")

        material_layout.addWidget(self.add_core_material_button)
        material_layout.addWidget(self.remove_core_material_button)
        material_layout.addWidget(self.set_default_core_material_button)
        material_layout.addStretch()

        outer_layout.addWidget(material_frame)

        # ---------------------------------------------------------
        # Core Drawing and Dimensions
        # ---------------------------------------------------------
        bottom_layout = QHBoxLayout()
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        bottom_layout.setSpacing(4)

        self.core_dimension_frame = QFrame()
        dimension_frame = self.core_dimension_frame
        dimension_frame.setFrameShape(QFrame.Shape.StyledPanel)
        dimension_layout = QVBoxLayout(dimension_frame)
        dimension_layout.setContentsMargins(4, 0, 4, 3)
        dimension_layout.setSpacing(0)

        self.core_detail_dimension_layout = dimension_layout

        dimension_title = QLabel("Core Dimensions (mm)")
        dimension_title.setStyleSheet("font-weight: bold;")
        dimension_title.setFixedHeight(20)
        dimension_layout.addWidget(dimension_title)

        self.core_detail_drawing_label = QLabel()
        self.core_detail_drawing_label.setAlignment(
            Qt.AlignmentFlag.AlignTop |
            Qt.AlignmentFlag.AlignHCenter
        )
        self.core_detail_drawing_label.setFixedHeight(200)
        self.core_detail_drawing_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )
        dimension_layout.addWidget(self.core_detail_drawing_label)

        self.core_detail_dimension_table = QTableWidget()
        self.core_detail_dimension_table.setColumnCount(3)
        self.core_detail_dimension_table.setHorizontalHeaderLabels([
            "Dimension", "Value", "Unit"
        ])
        self.core_detail_dimension_table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.core_detail_dimension_table.verticalHeader().setVisible(False)
        self.core_detail_dimension_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.core_detail_dimension_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        header = self.core_detail_dimension_table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )

        self.core_detail_dimension_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        dimension_layout.addWidget(self.core_detail_dimension_table)

        self.core_detail_dimension_table.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        # ---------------------------------------------------------
        # Magnetic Properties
        # ---------------------------------------------------------
        self.core_magnetic_frame = QFrame()
        magnetic_frame = self.core_magnetic_frame
        magnetic_frame.setFrameShape(QFrame.Shape.StyledPanel)
        magnetic_layout = QVBoxLayout(magnetic_frame)
        magnetic_layout.setContentsMargins(4, 0, 4, 3)
        magnetic_layout.setSpacing(0)

        magnetic_title_layout = QHBoxLayout()

        magnetic_title = QLabel("Magnetic Properties")
        magnetic_title.setStyleSheet("font-weight: bold;")

        magnetic_title_layout.addWidget(magnetic_title)
        magnetic_title_layout.addStretch()

        magnetic_layout.addLayout(magnetic_title_layout)

        self.core_magnetic_table = QTableWidget()
        self.core_magnetic_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.core_magnetic_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.core_magnetic_table.setColumnCount(5)
        self.core_magnetic_table.setHorizontalHeaderLabels([
            "Parameter",
            "Condition",
            "Manufacturer\nData",
            "Calculated\nData",
            "Unit"
        ])

        self.core_magnetic_table.horizontalHeader().setMinimumHeight(40)

        # Magnetic Properties 열 너비 자동 조정
        header = self.core_magnetic_table.horizontalHeader()

        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.Fixed
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.Fixed
        )
        header.setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents
        )

        # 제조사 데이터와 계산 데이터 열 너비 동일하게 설정
        self.core_magnetic_table.setColumnWidth(2, 120)
        self.core_magnetic_table.setColumnWidth(3, 120)

        magnetic_rows = [
            ("Initial Permeability (μi)", "25℃", "-", "-", "-"),
            ("", "100℃", "-", "-", "-"),

            ("Saturation Flux Density (Bsat)", "25℃", "-", "-", "T"),
            ("", "100℃", "-", "-", "T"),

            ("Saturation Field Strength (Hsat)", "25℃", "-", "-", "A/m"),
            ("", "100℃", "-", "-", "A/m"),

            ("Effective Area (Ae)", "-", "-", "-", "mm²"),
            ("Effective Length (le)", "-", "-", "-", "mm"),
            ("Core Volume (Ve)", "-", "-", "-", "mm³"),
            ("Inductance Factor (AL)", "-", "-", "-", "nH/N²"),

            ("Core Loss", "25℃", "-", "-", "kW/m³"),
            ("", "100℃", "-", "-", "kW/m³"),
        ]

        self.core_magnetic_table.setRowCount(len(magnetic_rows))

        for row, values in enumerate(magnetic_rows):
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)

                # Parameter 왼쪽 정렬
                if column == 0:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignLeft |
                        Qt.AlignmentFlag.AlignVCenter
                    )

                # Manufacturer Data 열만 편집 허용
                if column == 2:
                    item.setFlags(
                        item.flags() |
                        Qt.ItemFlag.ItemIsEditable
                    )
                else:
                    item.setFlags(
                        item.flags() &
                        ~Qt.ItemFlag.ItemIsEditable
                    )

                self.core_magnetic_table.setItem(
                    row, column, item
                )

        # 온도별 2행 항목의 Parameter 및 Unit 셀 병합
        for row in (0, 2, 4, 10):
            self.core_magnetic_table.setSpan(row, 0, 2, 1)
            self.core_magnetic_table.setSpan(row, 4, 2, 1)

        self.core_magnetic_table.verticalHeader().setVisible(False)
        self.core_magnetic_table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked |
            QAbstractItemView.EditTrigger.EditKeyPressed
        )
        self.core_magnetic_table.setWordWrap(False)
        self.core_magnetic_table.resizeRowsToContents()

        # 데이터 열 가운데 정렬
        for row in range(self.core_magnetic_table.rowCount()):
            for column in (2, 3):
                item = self.core_magnetic_table.item(row, column)
                if item:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

        # 헤더 가운데 정렬
        self.core_magnetic_table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        for row in range(self.core_magnetic_table.rowCount()):
            self.core_magnetic_table.setRowHeight(
                row,
                int(self.core_magnetic_table.rowHeight(row) * 1.2)
            )

        row_height = sum(
            self.core_magnetic_table.rowHeight(row)
            for row in range(self.core_magnetic_table.rowCount())
        )

        header_height = self.core_magnetic_table.horizontalHeader().height()

        self.core_magnetic_table.setMinimumHeight(
            row_height + header_height + 4
        )

        self.core_magnetic_table.setMaximumHeight(
            row_height + header_height + 4
        )

        header = self.core_magnetic_table.horizontalHeader()

        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self.core_magnetic_table.verticalHeader().setDefaultSectionSize(27)
        self.core_magnetic_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.core_magnetic_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        
        # Magnetic Properties 관리 버튼
        magnetic_button_layout = QHBoxLayout()

        magnetic_button_layout.addStretch()

        self.edit_core_magnetic_properties_button = QPushButton(
            "Edit Manufacturer Data"
        )

        magnetic_button_layout.addWidget(
            self.edit_core_magnetic_properties_button
        )

        magnetic_layout.addLayout(magnetic_button_layout)
        magnetic_layout.addSpacing(5)
        magnetic_layout.addWidget(self.core_magnetic_table)


        dimension_frame.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum
        )
        magnetic_frame.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum
        )

        bottom_layout.addWidget(
            dimension_frame, 1, Qt.AlignmentFlag.AlignTop
        )
        bottom_layout.addWidget(
            magnetic_frame, 1, Qt.AlignmentFlag.AlignTop
        )

        outer_layout.addLayout(bottom_layout)
        outer_layout.addStretch(1)

        # Signals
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

        self.add_core_material_button.clicked.connect(
            self.add_material_to_selected_core
        )
        self.remove_core_material_button.clicked.connect(
            self.remove_material_from_selected_core
        )
        self.set_default_core_material_button.clicked.connect(
            self.set_selected_core_default_material
        )
        self.edit_core_magnetic_properties_button.clicked.connect(
            self.edit_core_magnetic_properties
        )
        self.core_detail_manufacturer_combo.currentIndexChanged.connect(
            self._on_detail_manufacturer_changed
        )

        self.core_detail_geometry_combo.currentTextChanged.connect(
            self._on_detail_geometry_changed
        )

        self.core_detail_part_number_combo.currentIndexChanged.connect(
            self._on_detail_part_number_changed
        )

        self.core_detail_material_combo.currentIndexChanged.connect(
            self._on_detail_material_changed
        )

        self.core_form_save_button.clicked.connect(
            self.save_core_form
        )

        self.core_form_cancel_button.clicked.connect(
            self.cancel_core_form
        )

        self.core_form_geometry.currentTextChanged.connect(
            self.rebuild_core_form_dimension_fields
        )

        self.core_form_geometry.currentTextChanged.connect(
            self.update_core_form_drawing
        )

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
            "EE", "ER", "EQ", "EFD", "PQ"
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

        # ---------------------------------------------------------
        # Registration / Edit / Copy Drawing
        # ---------------------------------------------------------
        if pixmap.isNull():

            self.core_form_drawing_label.setText(
                f"{geometry} Core Drawing Not Found"
            )
            self.core_form_drawing_label.setPixmap(QPixmap())

            return

        self.core_form_drawing_label.setText("")

        self.core_form_drawing_label.setPixmap(
            pixmap.scaled(
                350, 230,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def update_core_detail_drawing(self, geometry):

        drawing_path = (
            Path(__file__).resolve().parents[1]
            / "data" / "cores" / "drawings"
            / f"{str(geometry).upper()}.png"
        )

        pixmap = QPixmap(str(drawing_path))

        if pixmap.isNull():
            self.core_detail_drawing_label.setText(
                f"{geometry} Core Drawing Not Found"
            )
            self.core_detail_drawing_label.setPixmap(QPixmap())
            return

        self.core_detail_drawing_label.setText("")

        self.core_detail_drawing_label.setPixmap(
            pixmap.scaled(
                350, 195,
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

            field = QLineEdit()
            field.setPlaceholderText("Enter value in mm")
            field.setFixedWidth(130)
            field.setText(previous_values.get(code, ""))

            self._core_form_dimension_layout.addRow(
                code, field
            )
            self._core_form_dimension_inputs[code] = field

    def start_core_form(self, mode):

        selected_id = self._selected_core_id
        source_core = None

        if mode in ("edit", "copy"):

            part_number = (
                self.core_detail_part_number_combo.currentText().strip()
            )

            geometry = (
                self.core_detail_geometry_combo.currentText().upper()
            )

            if part_number:

                matching_cores = [
                    core for core in self.core_db.get_cores()
                    if core["manufacturer_part_number"].strip().lower()
                    == part_number.lower()
                    and core["geometry"].upper() == geometry
                ]

                # 제조사 선택은 필수가 아님.
                # 동일 파트넘버가 여러 제조사에 존재하면
                # 현재 제조사 선택값으로 구분을 시도한다.
                if len(matching_cores) > 1:

                    manufacturer_id = (
                        self.core_detail_manufacturer_combo.currentData()
                    )

                    if manufacturer_id:
                        filtered_cores = [
                            core for core in matching_cores
                            if core["manufacturer_id"] == manufacturer_id
                        ]

                        if filtered_cores:
                            matching_cores = filtered_cores

                if len(matching_cores) == 1:
                    source_core = matching_cores[0]
                    selected_id = source_core["core_id"]

                elif len(matching_cores) > 1:
                    QMessageBox.warning(
                        self,
                        "Duplicate Part Number",
                        "동일한 파트넘버가 여러 제조사에 등록되어 있습니다.\n"
                        "정확한 코어를 선택하려면 제조사를 선택해 주세요."
                    )
                    return

                else:
                    QMessageBox.warning(
                        self,
                        "Core Not Found",
                        "입력한 파트넘버에 해당하는 코어를 찾을 수 없습니다."
                    )
                    return

            elif selected_id:

                source_core = next(
                    (
                        core for core in self.core_db.get_cores()
                        if core["core_id"] == selected_id
                    ),
                    None
                )

            if not source_core:
                QMessageBox.warning(
                    self,
                    "Selection Required",
                    "파트넘버를 입력하거나 코어를 선택해 주세요."
                )
                return

        else:
            selected_id = None

        if mode in ("copy", "edit") and source_core["geometry"] not in {
            "EE", "ER", "EQ", "EFD", "PQ"
        }:
            QMessageBox.warning(
                self, "Unsupported Geometry",
                "ETD and RM geometries are no longer supported."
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

        self.core_detail_manufacturer_combo.setEnabled(False)
        self.core_detail_geometry_combo.setEnabled(False)
        self.core_detail_part_number_combo.setEnabled(False)
        self.core_detail_material_combo.setEnabled(False)

        self.new_core_button.setEnabled(False)
        self.copy_core_button.setEnabled(False)
        self.edit_core_button.setEnabled(False)
        self.delete_core_button.setEnabled(False)

        if mode == "new":

            self.core_form_core_type.setCurrentText("Standard")
            self.core_form_geometry.setCurrentText("EE")
            self.core_form_size.clear()
            self.core_form_part_number.clear()
            self.core_form_manufacturer.setCurrentIndex(-1)

            self.rebuild_core_form_dimension_fields("EE")

        else:

            self.core_form_core_type.setCurrentText(
                source_core.get("core_type", "Standard")
            )

            self.core_form_geometry.setCurrentText(
                source_core["geometry"]
            )

            self.core_form_size.setText(
                source_core["nominal_size"]
            )

            self.core_form_part_number.setText(
                "" if mode == "copy"
                else source_core["manufacturer_part_number"]
            )

            # Copy / Edit 모두 제조사 자동 선택하지 않음
            self.core_form_manufacturer.setCurrentIndex(-1)

            self.rebuild_core_form_dimension_fields(
                source_core["geometry"]
            )

            source_dimensions = {
                item["dimension_code"]: item["dimension_value"]
                for item in self.core_db.get_core_dimensions(selected_id)
            }

            for code, field in self._core_form_dimension_inputs.items():
                field.setText(
                    str(source_dimensions.get(code, ""))
                )

        self.update_core_form_drawing(
            self.core_form_geometry.currentText()
        )

        # ---------------------------------------------------------
        # Registration / Edit / Copy Mode UI
        # ---------------------------------------------------------

        # 기존 조회 영역 숨김
        self.core_material_frame.hide()
        self.core_dimension_frame.hide()
        self.core_magnetic_frame.hide()

        # 등록용 도면 및 치수 입력 영역 표시
        self.core_form_widget.show()
        self.core_form_button_widget.show()
        self.core_form_dimension_container.show()

        # Material 선택 비활성화
        self.core_detail_material_combo.setEnabled(False)

    def get_selected_core_id(self):

        return self._selected_core_id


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
            core_id = item.data(Qt.ItemDataRole.UserRole)

            if core_id:
                self._selected_core_id = core_id
                self.show_core_details(core_id)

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

        if index < 0:
            return

        manufacturer_id = (
            self.core_detail_manufacturer_combo.currentData()
        )

        if not manufacturer_id:
            return

        geometry = (
            self.core_detail_geometry_combo.currentText().upper()
        )

        part_number = (
            self.core_detail_part_number_combo.currentText().strip()
        )

        matching_core = next(
            (
                core for core in self.core_db.get_cores()
                if core["manufacturer_id"] == manufacturer_id
                and core["geometry"].upper() == geometry
                and core["manufacturer_part_number"].strip().lower()
                == part_number.lower()
            ),
            None
        )

        if not matching_core:
            self._selected_core_id = None
            self.core_detail_material_combo.clear()
            self.core_detail_dimension_table.setRowCount(0)
            self.core_detail_drawing_label.setPixmap(QPixmap())
            self.core_detail_drawing_label.setText(
                "No matching core found"
            )
            return

        self.show_core_details(matching_core["core_id"])



    def _on_detail_geometry_changed(self, geometry):

        if not geometry:
            return

        self._refresh_core_part_numbers()




    def _refresh_core_part_numbers(self):

        geometry = (
            self.core_detail_geometry_combo.currentText().upper()
        )

        part_combo = self.core_detail_part_number_combo

        part_combo.blockSignals(True)
        part_combo.clear()

        matching_cores = [
            core for core in self.core_db.get_cores()
            if core["geometry"].upper() == geometry
        ]

        matching_cores.sort(
            key=lambda item: item["manufacturer_part_number"].lower()
        )

        for core in matching_cores:
            part_combo.addItem(
                core["manufacturer_part_number"],
                core["core_id"]
            )

        part_combo.setCurrentIndex(-1)

        if part_combo.isEditable():
            part_combo.setEditText("")

        selected_core_id = None

        # Enable case-insensitive partial matching
        completer = part_combo.completer()
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setCaseSensitivity(
            Qt.CaseSensitivity.CaseInsensitive
        )

        part_combo.blockSignals(False)

        if selected_core_id:
            self.show_core_details(selected_core_id)
        else:
            self._selected_core_id = None

            # Manufacturer Magnetic Properties 초기화
            for row in range(10):
                item = self.core_magnetic_table.item(row, 2)
                if item:
                    item.setText("-")

            # Calculated Data 초기화
            for row in range(6, 10):
                item = self.core_magnetic_table.item(row, 3)
                if item:
                    item.setText("-")

            self.core_detail_material_combo.clear()
            
            manufacturer_combo = self.core_detail_manufacturer_combo
            manufacturer_combo.blockSignals(True)
            manufacturer_combo.clear()

            manufacturers = self.manufacturer_db.get_manufacturers()

            for manufacturer in manufacturers:
                manufacturer_combo.addItem(
                    manufacturer["manufacturer_name"],
                    manufacturer["manufacturer_id"]
                )

            manufacturer_combo.setCurrentIndex(-1)
            manufacturer_combo.blockSignals(False)
            # Core Drawing
            self.update_core_detail_drawing(geometry)

            # Core Dimensions
            definitions = self.core_db.get_dimension_definitions(geometry)

            self.core_detail_dimension_table.setRowCount(
                len(definitions)
            )

            for row, definition in enumerate(definitions):
                code = definition["dimension_code"]
                symbol = definition.get("manufacturer_symbol", code)
                unit = definition.get("unit", "mm")

                self.core_detail_dimension_table.setItem(
                    row, 0, QTableWidgetItem(symbol)
                )
                self.core_detail_dimension_table.setItem(
                    row, 1, QTableWidgetItem("")
                )
                self.core_detail_dimension_table.setItem(
                    row, 2, QTableWidgetItem(unit)
                )

            # 데이터 열 가운데 정렬
            for row in range(self.core_detail_dimension_table.rowCount()):
                for column in (0, 1, 2):
                    item = self.core_detail_dimension_table.item(row, column)
                    if item:
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignCenter
                        )
            self.core_detail_dimension_table.resizeRowsToContents()

            table_height = (
                self.core_detail_dimension_table.horizontalHeader().height()
                + sum(
                    self.core_detail_dimension_table.rowHeight(row)
                    for row in range(
                        self.core_detail_dimension_table.rowCount()
                    )
                )
                + 4
            )

            self.core_detail_dimension_table.setFixedHeight(
                table_height
            )


    def _on_detail_part_number_changed(self, index):

        if index < 0:
            return

        part_number = (
            self.core_detail_part_number_combo.currentText().strip()
        )

        if not part_number:
            return

        self._selected_part_number = part_number
        self._selected_core_id = None

        self.core_detail_material_combo.clear()
        self._selected_material_id = None

        geometry = (
            self.core_detail_geometry_combo.currentText().upper()
        )

        matching_core = next(
            (
                core for core in self.core_db.get_cores()
                if core["geometry"].upper() == geometry
                and core["manufacturer_part_number"].strip().lower()
                == part_number.lower()
            ),
            None
        )

        if not matching_core:
            return

        # 현재 선택된 Core ID 갱신
        core_id = matching_core["core_id"]
        self._selected_core_id = core_id

        # 현재 코어의 기본 재질 조회
        self._refresh_core_detail_materials(
            matching_core["manufacturer_id"]
        )

        material_combo = self.core_detail_material_combo
        material_combo.blockSignals(True)
        material_combo.setCurrentIndex(-1)
        material_combo.blockSignals(False)

        self._selected_material_id = None

        # 제조사 자기 특성 데이터 표시
   
        property_row_map = {
            "Ae": 6,
            "le": 7,
            "Ve": 8,
            "AL": 9,
        }

        for row in (6, 7, 8, 9):
            self.core_magnetic_table.item(row, 2).setText("-")

        core_properties = self.core_db.get_core_magnetic_properties(
            core_id
        )

        for property_data in core_properties:
            property_code = property_data.get(
                "property_code", ""
            ).strip()

            row = property_row_map.get(property_code)

            if row is None:
                continue

            manufacturer_value = property_data.get(
                "manufacturer_value", ""
            )

            if manufacturer_value not in ("", None):
                self.core_magnetic_table.item(
                    row, 2
                ).setText(str(manufacturer_value))

        source_dimensions = {
            item["dimension_code"]: item["dimension_value"]
            for item in self.core_db.get_core_dimensions(
                matching_core["core_id"]
            )
        }

        definitions = self.core_db.get_dimension_definitions(
            geometry
        )

        for row, definition in enumerate(definitions):
            code = definition["dimension_code"]
            value = source_dimensions.get(code, "")

            item = QTableWidgetItem(str(value))

            item.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.core_detail_dimension_table.setItem(
                row, 1, item
            )

        self._update_calculated_magnetic_properties(
            geometry,
            source_dimensions,
            core_id,
            self._selected_material_id
        )

    def _on_detail_material_changed(self, index):

        if index < 0:
            return

        material_id = (
            self.core_detail_material_combo.currentData()
        )

        if not material_id:
            return

        self._selected_material_id = material_id

        # 재질 제조사 데이터(μi, Bsat, Hsat)만 초기화
        for row in range(6):
            item = self.core_magnetic_table.item(row, 2)
            if item:
                item.setText("-")

        material_info = self.material_db.get_material(material_id)

        if not material_info:
            return

        manufacturer = material_info["manufacturer"]
        material_name = material_info["material_name"]

        property_data = self.material_db.get_material_property(
            manufacturer,
            material_name
        )

        if not property_data:
            return

        
        # 제조사 제공 초기 투자율 μi (25℃ / 100℃ 공통)
        manufacturer_mu = property_data.get(
            "initial_permeability", ""
        )

        mu_text = (
            f"{float(manufacturer_mu):.2f}"
            if manufacturer_mu else "-"
        )

        self.core_magnetic_table.item(0, 2).setText(mu_text)
        self.core_magnetic_table.item(1, 2).setText(mu_text)


        # 제조사 제공 Bsat (25℃ / 100℃)
        bsat_25 = property_data.get(
            "saturation_flux_density_25C_mT", ""
        )

        bsat_100 = property_data.get(
            "saturation_flux_density_100C_mT", ""
        )

        self.core_magnetic_table.item(2, 2).setText(
            f"{float(bsat_25) / 1000:.3f}"
            if bsat_25 else "-"
        )

        self.core_magnetic_table.item(3, 2).setText(
            f"{float(bsat_100) / 1000:.3f}"
            if bsat_100 else "-"
        )

        # 제조사 제공 Hsat (25℃ / 100℃ 공통)
        hsat = property_data.get(
            "saturation_field_strength_Apm", ""
        )

        self.core_magnetic_table.item(4, 2).setText(
            f"{float(hsat):.0f}"
            if hsat else "-"
        )

        self.core_magnetic_table.item(5, 2).setText(
            f"{float(hsat):.0f}"
            if hsat else "-"
        )

        # 현재 선택된 코어의 계산 데이터 갱신
        core_id = self._selected_core_id

        if not core_id:
            return

        core = next(
            (
                item for item in self.core_db.get_cores()
                if item["core_id"] == core_id
            ),
            None
        )

        if not core:
            return

        geometry = core["geometry"].upper()

        source_dimensions = {
            item["dimension_code"]: item["dimension_value"]
            for item in self.core_db.get_core_dimensions(core_id)
        }

        self._update_calculated_magnetic_properties(
            geometry,
            source_dimensions,
            core_id,
            material_id
        )


    def _on_magnetic_temperature_changed(self, index):

        if index < 0:
            return

        material_id = self._selected_material_id

        if not material_id:
            return

        temperature = (
            self.core_magnetic_temperature_combo.currentData()
        )

        try:
            mu_i = self.material_db.get_initial_permeability(
                material_id,
                temperature
            )

            self.core_magnetic_table.item(0, 1).setText(
                f"{mu_i:.2f}"
            )

        except Exception as error:
            self.core_magnetic_table.item(0, 1).setText("-")
            print(
                f"Initial permeability calculation error: {error}"
            )

    def _update_calculated_magnetic_properties(
    self, geometry, source_dimensions, core_id=None, material_id=None
    ):

        # Calculated Data 초기화
        for row in (6, 7, 8, 9):
            self.core_magnetic_table.item(row, 3).setText("-")

        # 치수 데이터가 없는 코어는 계산 생략
        if not source_dimensions:
            print(
                f"[Core Calculation Skipped] "
                f"{core_id or geometry}: No dimension data"
            )
            return

        try:
            if geometry == "EE":
                result = calculate("EE", source_dimensions)

                self.core_magnetic_table.item(6, 3).setText(
                    f"{result.ae_mm2:.2f}"
                )
                self.core_magnetic_table.item(7, 3).setText(
                    f"{result.le_mm:.2f}"
                )
                self.core_magnetic_table.item(8, 3).setText(
                    f"{result.ve_mm3:.2f}"
                )

            elif geometry == "ER":
                result = calculate("ER", source_dimensions)

                self.core_magnetic_table.item(6, 3).setText(
                    f"{result.ae_mm2:.2f}"
                )
                self.core_magnetic_table.item(7, 3).setText(
                    f"{result.le_mm:.2f}"
                )
                self.core_magnetic_table.item(8, 3).setText(
                    f"{result.ve_mm3:.2f}"
                )

            elif geometry == "EQ":
                result = calculate("EQ", source_dimensions)

                self.core_magnetic_table.item(6, 3).setText(
                    f"{result.ae_mm2:.2f}"
                )
                self.core_magnetic_table.item(7, 3).setText(
                    f"{result.le_mm:.2f}"
                )
                self.core_magnetic_table.item(8, 3).setText(
                    f"{result.ve_mm3:.2f}"
                )    

            elif geometry == "EFD":
                result = calculate("EFD", source_dimensions)

                self.core_magnetic_table.item(6, 3).setText(
                    f"{result.ae_mm2:.2f}"
                )
                self.core_magnetic_table.item(7, 3).setText(
                    f"{result.le_mm:.2f}"
                )
                self.core_magnetic_table.item(8, 3).setText(
                    f"{result.ve_mm3:.2f}"
                )

            elif geometry == "PQ":
                pq_dimensions = {
                    "A": float(source_dimensions["A"]),
                    "B": float(source_dimensions["B"]),
                    "C": float(source_dimensions["C"]),
                    "D": float(source_dimensions["F"]),
                    "E": float(source_dimensions["D1"]),
                    "F": float(source_dimensions["E"]),
                    "G": float(source_dimensions["D2"]),
                }

                result = calculate("PQ", pq_dimensions)

                print(
                    f"[PQ Approximation] "
                    f"J={result.pq_j_used_mm:.4f} mm, "
                    f"L={result.pq_l_used_mm:.4f} mm, "
                    f"used={result.approximation_used}"
                )

                self.core_magnetic_table.item(6, 3).setText(
                    f"{result.ae_mm2:.2f}"
                )
                self.core_magnetic_table.item(7, 3).setText(
                    f"{result.le_mm:.2f}"
                )
                self.core_magnetic_table.item(8, 3).setText(
                    f"{result.ve_mm3:.2f}"
                )

            # Calculated AL 계산 (Ungapped Core)
            if material_id:
                material_info = self.material_db.get_material(
                    material_id
                )

                if material_info:
                    property_data = (
                        self.material_db.get_material_property(
                            material_info["manufacturer"],
                            material_info["material_name"]
                        )
                    )

                    if property_data:
                        mu_i = property_data.get(
                            "initial_permeability", ""
                        )

                        if mu_i not in ("", None):
                            mu_i = float(mu_i)

                            if (
                                mu_i > 0
                                and result.ae_mm2 > 0
                                and result.le_mm > 0
                            ):
                                al_value = (
                                    1.2566370614
                                    * mu_i
                                    * result.ae_mm2
                                    / result.le_mm
                                )

                                self.core_magnetic_table.item(
                                    9, 3
                                ).setText(f"{al_value:.2f}")

        except (KeyError, ValueError, TypeError) as exc:
            print(
                f"[Core Calculation Error] {core_id or geometry}: {exc}"
            )


    def show_core_details(self, core_id):

        core = next(
            (
                item for item in self.core_db.get_cores()
                if item["core_id"] == core_id
            ),
            None
        )

        if not core:
            return

        self._selected_core_id = core_id

        # ---------------------------------------------------------
        # Manufacturer
        # ---------------------------------------------------------
        manufacturers = self.manufacturer_db.get_manufacturers()

        manufacturer_names = {
            item["manufacturer_id"]: item["manufacturer_name"]
            for item in manufacturers
        }

        manufacturer_id = core["manufacturer_id"]
        manufacturer_name = manufacturer_names.get(
            manufacturer_id, ""
        )

        combo = self.core_detail_manufacturer_combo
        combo.blockSignals(True)
        combo.clear()

        for manufacturer in manufacturers:
            combo.addItem(
                manufacturer["manufacturer_name"],
                manufacturer["manufacturer_id"]
            )

        combo.setCurrentIndex(-1)

        combo.blockSignals(False)

        # ---------------------------------------------------------
        # Geometry
        # ---------------------------------------------------------
        geometry_combo = self.core_detail_geometry_combo
        geometry_combo.blockSignals(True)

        geometry = core["geometry"].upper()
        geometry_index = geometry_combo.findText(geometry)

        if geometry_index < 0:
            geometry_combo.addItem(geometry)
            geometry_index = geometry_combo.findText(geometry)

        geometry_combo.setCurrentIndex(geometry_index)
        geometry_combo.blockSignals(False)

        # ---------------------------------------------------------
        # Part Number
        # Filter by Geometry only
        # ---------------------------------------------------------
        part_combo = self.core_detail_part_number_combo
        part_combo.blockSignals(True)
        part_combo.clear()

        matching_cores = [
            item for item in self.core_db.get_cores()
            if item["geometry"].upper() == geometry
        ]

        matching_cores.sort(
            key=lambda item: item["manufacturer_part_number"].lower()
        )

        for item in matching_cores:
            part_combo.addItem(
                item["manufacturer_part_number"],
                item["core_id"]
            )

        part_index = part_combo.findData(core_id)

        if part_index >= 0:
            part_combo.setCurrentIndex(part_index)
        else:
            part_combo.setCurrentText(
                core["manufacturer_part_number"]
            )

        part_combo.blockSignals(False)
        self._refresh_core_detail_materials(manufacturer_id)
        # ---------------------------------------------------------
        # Core Drawing
        # ---------------------------------------------------------
        self.update_core_form_drawing(geometry)

        # ---------------------------------------------------------
        # Core Dimensions
        # ---------------------------------------------------------
        definitions = self.core_db.get_dimension_definitions(geometry)

        source_dimensions = {
            item["dimension_code"]: item["dimension_value"]
            for item in self.core_db.get_core_dimensions(core_id)
        }

        self.core_detail_dimension_table.setRowCount(len(definitions))

        for row, definition in enumerate(definitions):
            code = definition["dimension_code"]
            symbol = definition.get("manufacturer_symbol", code)
            value = source_dimensions.get(code, "")
            unit = definition.get("unit", "mm")

            for column, content in enumerate([symbol, str(value), unit]):
                item = QTableWidgetItem(content)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                self.core_detail_dimension_table.setItem(
                    row, column, item
                )

        self.core_detail_dimension_table.resizeRowsToContents()


        # ---------------------------------------------------------
        # Manufacturer Magnetic Properties
        # ---------------------------------------------------------

        # Manufacturer Data 초기화
        for row in range(9):
            self.core_magnetic_table.item(row, 2).setText("-")

        # 재질은 자동 선택하지 않음
        material_combo = self.core_detail_material_combo
        material_combo.blockSignals(True)
        material_combo.setCurrentIndex(-1)
        material_combo.blockSignals(False)

        self._selected_material_id = None

        # 재질 제조사 데이터 초기화
        for row in range(6):
            self.core_magnetic_table.item(row, 2).setText("-")


        # Core Manufacturer Magnetic Properties
        core_properties = self.core_db.get_core_magnetic_properties(
            core_id
        )

        for row in (6, 7, 8, 9):
            self.core_magnetic_table.item(row, 2).setText("-")

        property_row_map = {
            "Ae": 6,
            "le": 7,
            "Ve": 8,
            "AL": 9,
        }

        for property_data in core_properties:
            property_code = property_data.get(
                "property_code", ""
            ).strip()

            row = property_row_map.get(property_code)

            if row is None:
                continue

            manufacturer_value = property_data.get(
                "manufacturer_value", ""
            )

            if manufacturer_value not in ("", None):
                self.core_magnetic_table.item(
                    row, 2
                ).setText(str(manufacturer_value))

        # ---------------------------------------------------------
        # Calculated Magnetic Properties
        # ---------------------------------------------------------
        self._update_calculated_magnetic_properties(
            geometry,
            source_dimensions,
            core_id,
            self._selected_material_id
        )

        self.core_right_stack.setCurrentWidget(self.core_detail_page)


    def edit_core_magnetic_properties(self):

        core_id = getattr(self, "_selected_core_id", None)

        if not core_id:
            QMessageBox.warning(
                self,
                "Core Selection Required",
                "Select a core part number first."
            )
            return

        core_properties = (
            self.core_db.get_core_magnetic_properties(core_id)
        )

        existing_values = {
            item["property_code"]: item.get("manufacturer_value", "")
            for item in core_properties
        }

        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Manufacturer Magnetic Data")
        dialog.setMinimumWidth(350)

        layout = QVBoxLayout(dialog)
        form_layout = QFormLayout()

        ae_input = QLineEdit(
            str(existing_values.get("Ae", ""))
        )
        le_input = QLineEdit(
            str(existing_values.get("le", ""))
        )
        ve_input = QLineEdit(
            str(existing_values.get("Ve", ""))
        )
        al_input = QLineEdit(
            str(existing_values.get("AL", ""))
        )

        ae_input.setPlaceholderText("mm²")
        le_input.setPlaceholderText("mm")
        ve_input.setPlaceholderText("mm³")
        al_input.setPlaceholderText("nH/N²")

        form_layout.addRow("Effective Area (Ae):", ae_input)
        form_layout.addRow("Effective Length (le):", le_input)
        form_layout.addRow("Core Volume (Ve):", ve_input)
        form_layout.addRow("Inductance Factor (AL):", al_input)

        layout.addLayout(form_layout)

        delete_code_combo = QComboBox()
        delete_code_combo.addItem("Effective Area (Ae)", "Ae")
        delete_code_combo.addItem("Effective Length (le)", "le")
        delete_code_combo.addItem("Core Volume (Ve)", "Ve")
        delete_code_combo.addItem("Inductance Factor (AL)", "AL")

        delete_button = QPushButton("Delete Selected Data")

        def delete_selected_property():

            property_code = delete_code_combo.currentData()

            reply = QMessageBox.question(
                dialog,
                "Confirm Delete",
                f"Delete manufacturer data for {property_code}?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply != QMessageBox.StandardButton.Yes:
                return

            try:
                deleted = self.core_db.remove_core_magnetic_properties(
                    core_id,
                    property_code
                )

                if not deleted:
                    QMessageBox.information(
                        dialog,
                        "No Data",
                        f"No manufacturer data found for {property_code}."
                    )
                    return

                input_map = {
                    "Ae": ae_input,
                    "le": le_input,
                    "Ve": ve_input,
                    "AL": al_input,
                }

                input_map[property_code].clear()

                row_map = {
                    "Ae": 6,
                    "le": 7,
                    "Ve": 8,
                    "AL": 9,
                }

                self.core_magnetic_table.item(
                    row_map[property_code], 2
                ).setText("-")

                QMessageBox.information(
                    dialog,
                    "Deleted",
                    f"Manufacturer data for {property_code} has been deleted."
                )

            except Exception as exc:
                QMessageBox.critical(
                    dialog,
                    "Delete Error",
                    str(exc)
                )

        delete_button.clicked.connect(delete_selected_property)

        delete_layout = QHBoxLayout()
        delete_layout.addWidget(delete_code_combo)
        delete_layout.addWidget(delete_button)

        form_layout.addRow("Delete:", delete_layout)


        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        button_box.accepted.connect(dialog.accept)
        button_box.rejected.connect(dialog.reject)

        layout.addWidget(button_box)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        properties = {
            "Ae": ae_input.text().strip(),
            "le": le_input.text().strip(),
            "Ve": ve_input.text().strip(),
            "AL": al_input.text().strip(),
        }

        try:
            for code, value in properties.items():
                if value:
                    float_value = float(value)

                    if float_value <= 0:
                        raise ValueError(
                            f"{code} must be greater than zero."
                        )

            units = {
                "Ae": "mm²",
                "le": "mm",
                "Ve": "mm³",
                "AL": "nH/N²",
            }

            manufacturer_properties = {
                code: {
                    "manufacturer_value": value,
                    "unit": units[code],
                    "source": "manufacturer",
                }
                for code, value in properties.items()
                if value
            }

            self.core_db.add_core_magnetic_properties(
                core_id,
                manufacturer_properties
            )


        except (ValueError, TypeError) as exc:
            QMessageBox.warning(
                self,
                "Invalid Input",
                f"Please enter valid positive numbers.\n\n{exc}"
            )
            return

        for row, code in {
            6: "Ae",
            7: "le",
            8: "Ve",
            9: "AL",
        }.items():
            value = properties[code]
            self.core_magnetic_table.item(row, 2).setText(
                value if value else "-"
            )

        QMessageBox.information(
            self,
            "Saved",
            "Manufacturer magnetic data has been saved."
        )


    def _refresh_core_detail_materials(self, manufacturer_id=None):

        material_combo = self.core_detail_material_combo
        material_combo.blockSignals(True)
        material_combo.clear()

        self._detail_material_ids = []

        all_materials = self.material_db.load_materials()

        all_materials.sort(
            key=lambda item: (
                item["manufacturer"].lower(),
                item["material_name"].lower()
            )
        )

        for material in all_materials:

            material_id = material["material_id"]
            manufacturer = material["manufacturer"]
            material_name = material["material_name"]

            display_name = f"{manufacturer} / {material_name}"

            material_combo.addItem(display_name, material_id)
            self._detail_material_ids.append(material_id)

        material_combo.blockSignals(False)


    def _refresh_core_detail_materials(self, manufacturer_id=None):

        material_combo = self.core_detail_material_combo
        material_combo.blockSignals(True)
        material_combo.clear()

        self._detail_material_ids = []
        self._selected_material_id = None

        if not manufacturer_id:
            material_combo.blockSignals(False)
            return

        manufacturers = self.manufacturer_db.get_manufacturers()

        manufacturer = next(
            (
                item for item in manufacturers
                if item["manufacturer_id"] == manufacturer_id
            ),
            None
        )

        if not manufacturer:
            material_combo.blockSignals(False)
            return

        manufacturer_name = manufacturer["manufacturer_name"]

        all_materials = self.material_db.load_materials()

        matching_materials = [
            item for item in all_materials
            if item["manufacturer"].strip().lower()
            == manufacturer_name.strip().lower()
        ]

        matching_materials.sort(
            key=lambda item: item["material_name"].lower()
        )

        for material in matching_materials:

            material_id = material["material_id"]
            material_name = material["material_name"]

            display_name = f"{manufacturer_name} / {material_name}"

            material_combo.addItem(display_name, material_id)
            self._detail_material_ids.append(material_id)

        material_combo.setCurrentIndex(-1)
        material_combo.blockSignals(False)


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

        allowed_geometries = {"EE", "ER", "EQ", "EFD", "PQ"}

        if geometry not in allowed_geometries:
            QMessageBox.warning(
                self, "Input Error",
                "Only EE, ER, EQ, EFD and PQ geometries are supported for new registration."
            )
            return

        nominal_size = self.core_form_size.text().strip()
        manufacturer_id = self.core_form_manufacturer.currentData()
        part_number = self.core_form_part_number.text().strip()

        if not nominal_size or not part_number:
            QMessageBox.warning(
                self, "Input Error",
                "Nominal Size and Part Number are required."
            )
            return

        dimensions = {
            code: field.text().strip()
            for code, field in self._core_form_dimension_inputs.items()
        }
        definitions = self.core_db.get_dimension_definitions(geometry)

        for definition in definitions:
            code = definition["dimension_code"]
            symbol = definition.get("manufacturer_symbol", code)
            value = dimensions.get(code, "")
            required = str(definition.get("required", "")).strip().lower()

            if required in ("true", "1", "yes") and not value:
                QMessageBox.warning(
                    self, "Input Error",
                    f"{symbol} is required."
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
            # EFD의 q와 K는 0 허용, 음수만 금지
            if geometry.strip().upper() == "EFD" and code.strip().lower() in ("q", "k"):
                invalid = number < 0
            else:
                invalid = number <= 0

            if invalid:
                QMessageBox.warning(
                    self, "Input Error",
                    (
                        f"{code} must be zero or greater."
                        if geometry.strip().upper() == "EFD" and code.strip().lower() in ("q", "k")
                        else f"{code} must be greater than zero."
                    )
                )
                return
            has_dimension = True

        if not has_dimension:
            QMessageBox.warning(
                self, "Input Error",
                "At least one core dimension is required."
            )
            return
        # Validate geometry-specific dimensions before saving.
        try:
            numeric_dimensions = {
                code: float(value)
                for code, value in dimensions.items()
                if value != ""
            }

            if geometry == "PQ":
                calculation_dimensions = {
                    "A": numeric_dimensions["A"],
                    "B": numeric_dimensions["B"],
                    "C": numeric_dimensions["C"],
                    "D": numeric_dimensions["F"],
                    "E": numeric_dimensions["D1"],
                    "F": numeric_dimensions["E"],
                    "G": numeric_dimensions["D2"],
                }
            else:
                calculation_dimensions = numeric_dimensions

            calculate(geometry, calculation_dimensions)

        except (ValueError, KeyError) as error:
            QMessageBox.warning(
                self, "Invalid Core Dimensions", str(error)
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
            import traceback
            traceback.print_exc()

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

        # Close registration / edit mode and restore detail view
        self.cancel_core_form()

        QMessageBox.information(
            self, "Saved",
            "Core information and dimensions have been saved."
        )

    def cancel_core_form(self):

        # ---------------------------------------------------------
        # Restore Normal View Mode
        # ---------------------------------------------------------

        # 등록용 영역 숨김
        self.core_form_widget.hide()
        self.core_form_button_widget.hide()

        # 기존 조회 영역 다시 표시
        self.core_material_frame.show()
        self.core_dimension_frame.show()
        self.core_magnetic_frame.show()

        # Re-enable core selection controls
        self.core_detail_manufacturer_combo.setEnabled(True)
        self.core_detail_geometry_combo.setEnabled(True)
        self.core_detail_part_number_combo.setEnabled(True)
        self.core_detail_material_combo.setEnabled(True)

        # Re-enable core management buttons
        self.new_core_button.setEnabled(True)
        self.copy_core_button.setEnabled(True)
        self.edit_core_button.setEnabled(True)
        self.delete_core_button.setEnabled(True)

        # Restore the selected core
        if self._selected_core_id:
            self.show_core_details(self._selected_core_id)
        else:
            # 신규 등록 취소 시 기존 Core Database 화면 유지
            self.core_right_stack.setCurrentWidget(
                self.core_detail_page
            )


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

        core_id = self._selected_core_id

        if not core_id:
            QMessageBox.warning(
                self, "Selection Required",
                "Select a core using the Part Number selector."
            )
            return

        core = next(
            (
                item for item in self.core_db.get_cores()
                if item["core_id"] == core_id
            ),
            None
        )

        if not core:
            return

        part_number = core.get("manufacturer_part_number", "")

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

            self._selected_core_id = None

            remaining = self.core_db.get_cores()

            if remaining:
                self.show_core_details(remaining[0]["core_id"])
            else:
                self.core_detail_manufacturer_combo.clear()
                self.core_detail_geometry_combo.setCurrentIndex(-1)
                self.core_detail_part_number_combo.clear()
                self.core_detail_material_combo.clear()
                self.core_detail_dimension_table.setRowCount(0)
                self.core_right_stack.setCurrentWidget(
                    self.core_empty_page
                )

            QMessageBox.information(
                self, "Deleted",
                "Core and related mappings deleted."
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
        material_id = self._selected_material_id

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
