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
pdf_dir = ("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/PDF/te_verwerken/Eneco")

# CSV-bestand
csv_dir = ("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/CSV")
os.makedirs(csv_dir, exist_ok=True)
csv_filename = os.path.join(csv_dir, "tariefkaarten_Eneco.csv")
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
            "Supplier": "Eneco",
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
            "AdministrativeCosts": "",
            "Month": maand,
            "Year": jaar
        }

        # Open de PDF en haal de gegevens op
        with pdfplumber.open(pdf_path) as pdf:
            pagina0 = pdf.pages[0].extract_text()

        # Enkelvoudige meterfactor en balanceringskost ophalen
        Enkelvoudig_match = re.search(r"\(([0-9,]+)\s*X\s*BELPEX-RLP-M\s*\+\s*([0-9,]+)\)", pagina0)
        if Enkelvoudig_match:
            tarief_data["SingleMeterVariableMeterFactor"] = Enkelvoudig_match.group(1).replace(',', '.')
            tarief_data["SingleMeterVariableBalancingCost"] = Enkelvoudig_match.group(2).replace(',', '.')


        # Tweevoudige meterfactor en balanceringskost ophalen
        tweevoudig_dag_match = re.search(r"\(([0-9,]+)\s*X\s*BELPEX-RLP-M\s*\+\s*([0-9,]+)\)", pagina0)
        if tweevoudig_dag_match:
            tarief_data["DualMeterDayVariableMeterFactor"] = tweevoudig_dag_match.group(1).replace(',', '.')
            tarief_data["DualMeterDayVariableBalancingCost"] = tweevoudig_dag_match.group(2).replace(',', '.')

        tweevoudig_nacht_match = re.search(r"\(([0-9,]+)\s*X\s*BELPEX-RLP-M\s*\+\s*([0-9,]+)\)", pagina0)
        if tweevoudig_nacht_match:
            tarief_data["DualMeterNightVariableMeterFactor"] = tweevoudig_nacht_match.group(1).replace(',', '.')
            tarief_data["DualMeterNightVariableBalancingCost"] = tweevoudig_nacht_match.group(2).replace(',', '.')

        # Exclusief nachtmeterfactor en balanceringskost ophalen
        uitsluitend_nacht_match = re.search(r"\(([0-9,]+)\s*X\s*BELPEX-RLP-M\s*\+\s*([0-9,]+)\)", pagina0)
        if uitsluitend_nacht_match:
            tarief_data["ExclusiveNightMeterVariableMeterFactor"] = uitsluitend_nacht_match.group(1).replace(',', '.')
            tarief_data["ExclusiveNightMeterVariableBalancingCost"] = uitsluitend_nacht_match.group(2).replace(',', '.')
        
        with pdfplumber.open(pdf_path) as pdf:
            pagina1 = pdf.pages[1].extract_text()
        # Pas de reguliere expressie aan om negatieve getallen voor zowel de meterfactor als de balanceringskost te ondersteunen
        injectie_match = re.search(r"([0-9,]+)\s*X\s*BELPEX\s*([+-]?[0-9,]+)", pagina1)
        if injectie_match:
            # Haal de injectie meterfactor en balanceringskost op, met behoud van het negatieve teken
            tarief_data["SingleMeterInjectionMeterFactor"] = injectie_match.group(1).replace(',', '.')
            tarief_data["SingleMeterInjectionBalancingCost"] = '-' + injectie_match.group(2).replace(',', '.')

        # Zoek naar de VASTE VERGOEDING regel en haal de abonnementskost eruit
        abonnementskost_match = re.search(r"([0-9,]+)\s+[0-9,]+\s+[0-9,]+\s+[0-9,]+\s+[0-9,]+\s*>\s*Maandprijs", pagina0)
        if abonnementskost_match:
            # Haal de abonnementskost op en vervang de komma door een punt voor decimale notatie
            abonnementskost = abonnementskost_match.group(1).replace(',', '.')
            # Voeg de abonnementskost toe aan de tarief_data dictionary
            tarief_data["AdministrativeCosts"] = abonnementskost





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
