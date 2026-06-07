drop table #TempGebruikersdata

CREATE TABLE #TempGebruikersdata (
    EAN_ID VARCHAR(50),
    Datum VARCHAR(50),
    Datum_Startuur VARCHAR(100),
    Volume_Afname_kWh FLOAT,
    Volume_Injectie_kWh FLOAT,
    Warmtepomp_Indicator INT,
    Elektrisch_Voertuig_Indicator INT,
    PV_Installatie_Indicator INT,
    Contract_Categorie VARCHAR(50)
);

BULK INSERT #TempGebruikersdata
FROM 'C:\Users\Maxim\Downloads\Gebruikersdata.csv'
WITH (
	FORMAT = 'CSV',
    FIELDTERMINATOR = ';',  -- Scheidingsteken voor de kolommen
	ROWTERMINATOR = '0x0a', -- de hexadecimale representatie van een Line Feed (LF) karakter
    FIRSTROW = 2           -- Eerste rij is de data, de eerste rij bevat headers
);

INSERT INTO FactVolume (VolumeId, DateKey, TimeKey, UserKey, Volume_decrease, Volume_injection)
SELECT 
    ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS VolumeId, -- Unieke ID genereren
    CONVERT(INT, LEFT(Datum, 4) + SUBSTRING(Datum, 6, 2) + SUBSTRING(Datum, 9, 2)) AS DateKey, -- YYYYMMDD
    CONVERT(INT, RIGHT('0000' + CAST(DATEPART(HOUR, Datum_Startuur) AS VARCHAR(2)) + RIGHT('00' + CAST(DATEPART(MINUTE, Datum_Startuur) AS VARCHAR(2)), 2), 4)) AS TimeKey,
    EAN_ID AS UserKey,
    Volume_Afname_kWh AS Volume_decrease,
    Volume_Injectie_kWh AS Volume_injection
FROM #TempGebruikersdata;

DROP TABLE #TempGebruikersdata;




