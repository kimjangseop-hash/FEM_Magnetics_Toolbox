
from peri_magnetics.models.material_database import MaterialDatabase


material_db = MaterialDatabase()

material_id = "TDK_PC40"

print(f"Material: {material_id}")

temperatures = material_db.get_available_temperatures(
    material_id
)

print(f"Available temperatures: {temperatures}")

for temperature in temperatures:
    mu_i = material_db.get_initial_permeability(
        material_id,
        temperature
    )

    print(
        f"Initial permeability at {temperature}°C: "
        f"{mu_i:.2f}"
    )
