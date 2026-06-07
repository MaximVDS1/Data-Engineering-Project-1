#imports
import pdfplumber
import re
import csv
import os

# Function om maand om te zetten naar integer
def maand_naar_int(maand):
    maanden = {
        "januari": 1, "februari": 2, "maart": 3, "april": 4, "mei": 5, "juni": 6,
        "juli": 7, "augustus": 8, "september": 9, "oktober": 10, "november": 11, "december": 12
    }
    return maanden.get(maand.lower(), 0)  # Geeft 0 terug als de maand niet herkend wordt

# Map met PDF-bestanden
pdf_dir = ("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/PDF/te_verwerken/Total-Emobility")

# CSV-bestand
csv_dir = ("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/CSV")
os.makedirs(csv_dir, exist_ok=True)
csv_filename = os.path.join(csv_dir, "tariefkaarten_Total-Emobility.csv")
csv_headers = [
    "Supplier",
    "ContractType",
    "SingleMeterFixed",
    "DualMeterDayFixed",
    "DualMeterNightFixed",
    "ExclusiveNightMeterFixed",
    "SingleMeterVariableMeterFactor",
    "SingleMeterVariableBalancingCost",
    "DualMeterDayVariableMeterFactor",
    "DualMeterDayVariableBalancingCost",
    "DualMeterNightVariableMeterFactor",
    "DualMeterNightVariableBalancingCost",
    "ExclusiveNightMeterVariableMeterFactor",
    "ExclusiveNightMeterVariableBalancingCost",
    "DynamicMeterCost",
    "DynamicBalancingCost",
    "SingleMeterInjectionMeterFactor",
    "SingleMeterInjectionBalancingCost",
    "DualMeterDayInjectionMeterFactor",
    "DualMeterDayInjectionBalancingCost",
    "DualMeterNightInjectionMeterFactor",
    "DualMeterNightInjectionBalancingCost",
    "AdministrativeCosts",
    "WKK",
    "GreenElectricity",
    "Month",
    "Year"
]

# Lijst voor alle gegevens
alle_tarief_data = []

# Itereer door alle PDF-bestanden in de map
for bestand in os.listdir(pdf_dir):
    if bestand.endswith(".pdf"):
        pdf_path = os.path.join(pdf_dir, bestand)

        # Extract maand en jaar uit de bestandsnaam
        maand_match = re.search(r"(januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december)", bestand, re.IGNORECASE)
        jaar_match = re.search(r"\b(20\d{2})\b", bestand)

        maand = maand_naar_int(maand_match.group(1)) if maand_match else 0
        jaar = int(jaar_match.group(1)) if jaar_match else 0

        # Data dictionary voor deze PDF
        tarief_data = {
            "Supplier": "Total-Emobility",
            "ContractType": "Variabel",
            "SingleMeterFixed": "",
            "DualMeterDayFixed": "",
            "DualMeterNightFixed": "",
            "ExclusiveNightMeterFixed": "",
            "SingleMeterVariableMeterFactor": "",
            "SingleMeterVariableBalancingCost": "",
            "DualMeterDayVariableMeterFactor": "",
            "DualMeterDayVariableBalancingCost": "",
            "DualMeterNightVariableMeterFactor": "",
            "DualMeterNightVariableBalancingCost": "",
            "ExclusiveNightMeterVariableMeterFactor": "",
            "ExclusiveNightMeterVariableBalancingCost": "",
            "DynamicMeterCost": "",
            "DynamicBalancingCost": "",
            "SingleMeterInjectionMeterFactor": "",
            "SingleMeterInjectionBalancingCost": "",
            "DualMeterDayInjectionMeterFactor": "",
            "DualMeterDayInjectionBalancingCost": "",
            "DualMeterNightInjectionMeterFactor": "",
            "DualMeterNightInjectionBalancingCost": "",
            "AdministrativeCosts": 90,
            "WKK": "",
            "GreenElectricity": "",
            "Month": maand,
            "Year": jaar
        }

        # Open de PDF en haal de gegevens op
        with pdfplumber.open(pdf_path) as pdf:
            pagina0 = pdf.pages[0].extract_text()


        # Regex voor WKK
        wkk_match = re.search(r"(?m)^([0-9,]{4,6})$", pagina0)
        if wkk_match:
            tarief_data["WKK"] = wkk_match.group(1).replace(',', '.')
        # Regex voor meterfactoren
        meterfactor_match = re.search(
            r"([0-9,.]+)\s*\*\s*([0-9,.]+)\s*\*\s*([0-9,.]+)\s*\*\s*([0-9,.]+)\s*\*", pagina0
        )
        if meterfactor_match:
            tarief_data["SingleMeterVariableMeterFactor"] = meterfactor_match.group(1).replace(',', '.')
            tarief_data["DualMeterDayVariableMeterFactor"] = meterfactor_match.group(2).replace(',', '.')
            tarief_data["DualMeterNightVariableMeterFactor"] = meterfactor_match.group(3).replace(',', '.')
            tarief_data["ExclusiveNightMeterVariableMeterFactor"] = meterfactor_match.group(4).replace(',', '.')

        # Regex voor balanceringsfactoren
        balanceringsfactor_match = re.search(
            r"BELPEXM_RLP\s*\+\s*([0-9,.]+)\s*BELPEXM_RLP\s*\+\s*([0-9,.]+)\s*BELPEXM_RLP\s*\+\s*([0-9,.]+)\s*BELPEXM_RLP\s*\+\s*([0-9,.]+)", pagina0
        )
        if balanceringsfactor_match:
            tarief_data["SingleMeterVariableBalancingCost"] = balanceringsfactor_match.group(1).replace(',', '.')
            tarief_data["DualMeterDayVariableBalancingCost"] = balanceringsfactor_match.group(2).replace(',', '.')
            tarief_data["DualMeterNightVariableBalancingCost"] = balanceringsfactor_match.group(3).replace(',', '.')
            tarief_data["ExclusiveNightMeterVariableBalancingCost"] = balanceringsfactor_match.group(4).replace(',', '.')



        # Voeg de data toe aan de lijst
        alle_tarief_data.append(tarief_data)

# Sorteren op jaar en maand
alle_tarief_data_sorted = sorted(alle_tarief_data, key=lambda x: (x["Year"], x["Month"]))

# Schrijven naar CSV-bestand
with open(csv_filename, mode="w", newline="", encoding="utf-8") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=csv_headers)
    writer.writeheader()
    writer.writerows(alle_tarief_data_sorted)

print(f"Alle gegevens zijn opgeslagen in {csv_filename}, gesorteerd op jaar en maand.")
