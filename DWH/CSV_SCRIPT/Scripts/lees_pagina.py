import pdfplumber

pdf_path = ('/home/alvaro/Documents/DEP/DWH/CSV_SCRIPT/Data/PDF/te_verwerken/Dats/nl-be-dats-24-elektriciteit-electricity-maart-2025.pdf')


with pdfplumber.open(pdf_path) as pdf:
            pagina0 = pdf.pages[1].extract_text()

print(pagina0)