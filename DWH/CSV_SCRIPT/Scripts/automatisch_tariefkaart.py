import subprocess

scrapers = [
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Dats-CSV.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Eneco-CSV.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Luminus-CSV.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Octa-Dynamic.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Octa-Fixed.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Octa-Smart.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Octa-Eco-Clear.py"
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Total-Pixel.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Total-Pixel-Next-Vast.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Total-Pixie.py",
    "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/Total-Emobility.py"
]

# Run all scrapers
for scraper in scrapers:
    print(f"Running {scraper}...")
    subprocess.run(["python", scraper])

# Combine CSVs
print("Combining CSVs...")
subprocess.run(["python", "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/samenvoegenCSV.py"])

print("All done.")

subprocess.run(["python", "/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Scripts/data_inladen.py"])