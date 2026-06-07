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
pdf_dir = ("/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/PDF/te_verwerken/Dats")

# CSV-bestand
csv_dir = ("//home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/CSV")
os.makedirs(csv_dir, exist_ok=True)
csv_filename = os.path.join(csv_dir, "tariefkaarten_Dats.csv")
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
            "Supplier": "Dats",
            "ContractType": "Vast",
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
            "AdministrativeCosts": 65,
            "WKK": "",
            "GreenElectricity": "",
            "Month": maand,
            "Year": jaar
        }

        # Open de PDF en haal de gegevens op
        with pdfplumber.open(pdf_path) as pdf:
            pagina0 = pdf.pages[1].extract_text()

        # Enkelvoudige meterfactor en balanceringskost ophalen
        Enkelvoudig_match = re.search(r"Enkelvoudige meter\s*:\s*Belpex RLP \* ([0-9,]+) \+ ([0-9,]+)", pagina0)
        if Enkelvoudig_match:
            tarief_data["SingleMeterVariableMeterFactor"] = Enkelvoudig_match.group(1).replace(',', '.')
            tarief_data["SingleMeterVariableBalancingCost"] = Enkelvoudig_match.group(2).replace(',', '.')


        groene_stroom_match = re.search(r"Kosten groene stroom\s*([0-9,]+)", pagina0)
        if groene_stroom_match:
                tarief_data["GreenElectricity"] = groene_stroom_match.group(1).replace(',', '.')

        # Kosten WKK ophalen
        wkk_match = re.search(r"Kosten WKK\s*([0-9,]+)", pagina0)
        if wkk_match:
            tarief_data["WKK"] = wkk_match.group(1).replace(',', '.')
            
        pattern = re.compile(r"(Enkelvoudige meter|Tweevoudige meter Dag|Nacht|Uitsluitend nachtmeter)?\s*\(?(BE_spotRLP|BE_spotSPP)\s*x\s*([0-9,]+)\s*([-+])\s*([0-9,]+)", re.IGNORECASE)

        label_mapping = {
            "Enkelvoudige meter": ("SingleMeterVariableMeterFactor", "SingleMeterVariableBalancingCost"),
            "Tweevoudige meter Dag": ("DualMeterDayVariableMeterFactor", "DualMeterDayVariableBalancingCost"),
            "Nacht": ("DualMeterNightVariableMeterFactor", "DualMeterNightVariableBalancingCost"),
            "Uitsluitend nachtmeter": ("ExclusiveNightMeterVariableMeterFactor", "ExclusiveNightMeterVariableBalancingCost"),
            "BE_spotSPP": ("SingleMeterInjectionMeterFactor", "SingleMeterInjectionBalancingCost")
        }

        for match in pattern.finditer(pagina0):
            context, spot_type, factor, teken, balancing = match.groups()
            factor = factor.replace(',', '.')
            balancing = balancing.replace(',', '.')

            if spot_type == "BE_spotSPP":
                key_factor, key_balancing = label_mapping["BE_spotSPP"]
            elif context:
                key_factor, key_balancing = label_mapping.get(context.strip(), (None, None))
            else:
                continue  # geen context, overslaan

            if key_factor:
                tarief_data[key_factor] = factor
            if key_balancing:
                tarief_data[key_balancing] = balancing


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
