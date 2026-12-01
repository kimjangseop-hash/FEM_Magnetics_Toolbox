
import sys

from pathlib import Path
from peri_magnetics.models.bh_csv_normalizer import BHCSVNormalizer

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
    QFileDialog,
    QMessageBox,
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("PERI Technology - Magnetics Design Tool")
        self.resize(1200, 800)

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
