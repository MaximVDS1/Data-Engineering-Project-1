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
pdf_dir = ("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/PDF/te_verwerken/Octa-Dynamic")

# CSV-bestand
csv_dir = ("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/CSV")
os.makedirs(csv_dir, exist_ok=True)
csv_filename = os.path.join(csv_dir, "tariefkaarten_Octa-Dynamic.csv")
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
            "Supplier": "Octa",
            "ContractType": "Dynamisch",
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
            "AdministrativeCosts": 75,
            "Month": maand,
            "Year": jaar
        }

        # Open de PDF en haal de gegevens op
        with pdfplumber.open(pdf_path) as pdf:
            pagina1 = pdf.pages[1].extract_text()

        # Enkelvoudige meterfactor en balanceringskost ophalen
        Enkelvoudig_match = re.search(
            r'Belpex(?: H)? \* (\d{1,3}(?:,\d{3})*(?:,\d+)?|\d+\.\d+|\d+)\s*([+\-]\s*\d{1,3}(?:,\d{3})*(?:,\d+)?|\d+\.\d+|\d+)', 
            pagina1
    )
        if Enkelvoudig_match:
            tarief_data["DynamicMeterCost"] = Enkelvoudig_match.group(1).replace(',', '.')
            tarief_data["DynamicBalancingCost"] = Enkelvoudig_match.group(2).replace(',', '.')
        

        # Regex voor Belpex-formule
        belpex_match = re.search(
            r'Belpex(?: H)? \* (\d{1,3}(?:,\d{3})*(?:,\d+)?|\d+\.\d+|\d+)\s*[–-]\s*(\d{1,3}(?:,\d{3})*(?:,\d+)?|\d+\.\d+|\d+)', 
            pagina1
        )

        # Regex voor "Forfait Zonnepanelen" met minimale context
        forfait_match = re.search(
            r'Forfait Zonnepanelen.*?(\d{1,3}(?:,\d{3})*(?:,\d+)?|\d+\.\d+|\d+)\s*€/kVA', 
            pagina1, 
            re.DOTALL
        )

        # Verwerking Belpex H
        if belpex_match:
            tarief_data["SingleMeterInjectionMeterFactor"] = belpex_match.group(1).replace(',', '.')
            tarief_data["SingleMeterInjectionBalancingCost"] = belpex_match.group(2).replace(',', '.')
            tarief_data["DualMeterDayInjectionMeterFactor"] = '-' + belpex_match.group(1).replace(',', '.')
            tarief_data["DualMeterNightInjectionMeterFactor"] = '-' + belpex_match.group(1).replace(',', '.')
            tarief_data["DualMeterDayInjectionBalancingCost"] = belpex_match.group(2).replace(',', '.')
            tarief_data["DualMeterNightInjectionBalancingCost"] = belpex_match.group(2).replace(',', '.')

        # Verwerking Forfait Zonnepanelen
        elif forfait_match:
            # Als er een forfaitaire zonnepaneelkost wordt gevonden
            tarief_data["SingleMeterInjectionMeterFactor"] = '0'  # Meterfactor is standaard 0
            tarief_data["SingleMeterInjectionBalancingCost"] = forfait_match.group(1).replace(',', '.')
            tarief_data["DualMeterDayInjectionMeterFactor"] = '0'
            tarief_data["DualMeterNightInjectionMeterFactor"] = '0'
            tarief_data["DualMeterDayInjectionBalancingCost"] = forfait_match.group(1).replace(',', '.')
            tarief_data["DualMeterNightInjectionBalancingCost"] = forfait_match.group(1).replace(',', '.')

        print("Zoekresultaat voor Enkelvoudig_match:", Enkelvoudig_match)
        print("Zoekresultaat voor injectie_match:", belpex_match)
        print("Zoekresultaat voor forfait_match:", forfait_match)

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
