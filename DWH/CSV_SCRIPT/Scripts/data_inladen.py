import sqlalchemy
import pandas as pd


# Data inladen in de database

df = pd.read_csv("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/samengevoegd.csv")

engine = sqlalchemy.create_engine("mssql+pyodbc://SA:Groep12!@127.0.0.1:1500/DigitalMeterDWH?driver=ODBC+Driver+17+for+SQL+Server")

table_name = 'FactEnergyPrice'

# Haal hoogste bestaande sleutel op uit de database
with engine.connect() as conn:
    result = conn.execute(sqlalchemy.text("SELECT MAX(EnergyPriceKey) FROM FactEnergyPrice"))
    max_id = result.scalar()

df.insert(0, 'EnergyPriceKey', range(max_id + 1, max_id + 1 + len(df)))

df['DateKey'] = df['Year'] * 10000 + df['Month'] * 100 + 1

# Haal de ContractKey en relevante kolommen uit DimContract
# Haal de ContractKey en SupplierName uit DimContract
dim_contract_df = pd.read_sql("SELECT ContractKey, SupplierName FROM DimContract", engine)

# Merge op de juiste kolomnamen
EnergyPrice_df = df.merge(dim_contract_df, left_on="Supplier", right_on="SupplierName", how="left")

missing_contracts = EnergyPrice_df[EnergyPrice_df["ContractKey"].isna()]
if not missing_contracts.empty:
    print("⚠️ Waarschuwing: Er zijn rijen zonder ContractKey:")
    print(missing_contracts[["Supplier"]].drop_duplicates())
    raise ValueError("ContractKey ontbreekt voor sommige leveranciers. Stoppen met laden.")

kolommen = [
    "SingleMeterFixed", "DualMeterDayFixed", "DualMeterNightFixed", "ExclusiveNightMeterFixed",
    "SingleMeterVariableMeterFactor", "SingleMeterVariableBalancingCost",
    "DualMeterDayVariableMeterFactor", "DualMeterDayVariableBalancingCost",
    "DualMeterNightVariableMeterFactor", "DualMeterNightVariableBalancingCost",
    "ExclusiveNightMeterVariableMeterFactor", "ExclusiveNightMeterVariableBalancingCost",
    "DynamicMeterCost", "DynamicBalancingCost",
    "SingleMeterInjectionMeterFactor", "SingleMeterInjectionBalancingCost",
    "DualMeterDayInjectionMeterFactor", "DualMeterDayInjectionBalancingCost",
    "DualMeterNightInjectionMeterFactor", "DualMeterNightInjectionBalancingCost",
    "AdministrativeCosts", "GreenElectricity", "WKK"
]

# Vul de kolommen met de data uit het CSV-bestand
EnergyPrice_df = EnergyPrice_df[['EnergyPriceKey', 'DateKey', 'ContractKey'] + kolommen]


EnergyPrice_df.to_sql(table_name, engine, if_exists="append", index=False)
print(f"{table_name} succesvol geëxporteerd naar de database in SQL Server.")


print("Nieuwe data succesvol toegevoegd aan de bestaande tabel!")