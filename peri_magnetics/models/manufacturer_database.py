
import csv
from pathlib import Path


class ManufacturerDatabase:

    def __init__(self):
        self.data_file = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "manufacturers"
            / "manufacturers.csv"
        )

        self.manufacturers = []
        self.load_manufacturers()

    def load_manufacturers(self):
        self.manufacturers = []

        if not self.data_file.exists():
            return self.manufacturers

        with open(
            self.data_file,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:
                self.manufacturers.append(row)

        return self.manufacturers

    def get_manufacturers(self):
        return self.manufacturers

    def add_manufacturer(
        self,
        manufacturer_name,
        country="",
        website=""
    ):
        manufacturer_name = manufacturer_name.strip()

        if not manufacturer_name:
            raise ValueError("Manufacturer name is required.")

        for manufacturer in self.manufacturers:
            if (
                manufacturer["manufacturer_name"].strip().lower()
                == manufacturer_name.lower()
            ):
                raise ValueError("Manufacturer already exists.")

        manufacturer_id = f"MFR{len(self.manufacturers) + 1:03d}"

        new_manufacturer = {
            "manufacturer_id": manufacturer_id,
            "manufacturer_name": manufacturer_name,
            "country": country.strip(),
            "website": website.strip(),
        }

        file_exists = self.data_file.exists()

        with open(
            self.data_file,
            "a",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            fieldnames = [
                "manufacturer_id",
                "manufacturer_name",
                "country",
                "website",
            ]

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            if not file_exists or self.data_file.stat().st_size == 0:
                writer.writeheader()

            writer.writerow(new_manufacturer)

        self.manufacturers.append(new_manufacturer)

        return new_manufacturer
