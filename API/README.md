# REST API assets

De Web API is gemaakt met Flask (Python) en maakt verbinding met een MS SQL Server-database via stored procedures.

## Endpoints

### GET `/verbruik-injectie`
Haalt het totale verbruik en de injectie op voor een gebruiker en maand.

**Queryparameters:**  
- `eanid`: EAN-code  
- `maand`: maand in formaat `MM` (bijv. `05`)

**Voorbeeld:** http://localhost:5000/verbruik-injectie?eanid=54&maand=05

### GET `/zonuren`
Haalt het gemiddeld aantal zonuren per dag op voor een meetstation.  
Queryparameter:  
- `stationid`: ID van het weerstation

**Voorbeeld:** http://localhost:5000/zonuren?stationid=6455

### POST `/belpex`
Voegt een Belpex-waarde toe voor een bepaald tijdstip.

Toegestane waarden voor `soort`: 
- `BelpexPrice`  
- `Belpex_RLP_MPrice`

**Voorbeeld**: http://localhost:5000/belpex

JSON-body:
```json
{
  "soort": "BelpexPrice",
  "timestamp": "2025-05-01T13:00:00",
  "waarde": 105.7
}
