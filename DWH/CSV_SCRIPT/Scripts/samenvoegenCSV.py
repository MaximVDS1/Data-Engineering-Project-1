import pandas as pd
import os

# Map waarin de CSV-bestanden staan
map_pad = "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/CSV"

# Check of de map bestaat
if not os.path.exists(map_pad):
    print(f"FOUT: Map bestaat niet: {map_pad}")
    exit()

# Alle CSV-bestanden in de map ophalen
csv_bestanden = [f for f in os.listdir(map_pad) if f.endswith('.csv')]

# Check of er CSV's gevonden zijn
if not csv_bestanden:
    print("FOUT: Geen CSV-bestanden gevonden in de map.")
    exit()

print(f"Gevonden CSV-bestanden: {csv_bestanden}")

# Dataframes samenvoegen
df_lijst = []
for bestand in csv_bestanden:
    bestand_pad = os.path.join(map_pad, bestand)
    try:
        df = pd.read_csv(bestand_pad)
        df_lijst.append(df)
        print(f"Ingelezen: {bestand}")
    except Exception as e:
        print(f"FOUT bij inlezen {bestand}: {e}")

# Check of er dataframes zijn
if not df_lijst:
    print("FOUT: Geen geldige CSV-bestanden om samen te voegen.")
    exit()

# Alles samenvoegen in één dataframe
samengevoegd_df = pd.concat(df_lijst, ignore_index=True)

# Opslaan als nieuwe CSV
samengevoegd_df.to_csv("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/samengevoegd.csv", index=False)

print("✅ CSV's succesvol samengevoegd!")
