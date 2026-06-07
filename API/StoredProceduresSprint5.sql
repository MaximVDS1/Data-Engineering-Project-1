--  Stored procedures
-------------------------------------------------------------------------
-- Operatie 1: Ophalen van het totale verbruik en totale injectie voorde 
-- gegeven maand vooreen bepaalde gebruiker met opgave van EANIDen maand 
-- (bijv. 202205 voor de maand mei)
CREATE OR ALTER PROCEDURE GetMonthlyUsageAndInjection
    @EANID NVARCHAR(50),
    @Maand INT 
AS
BEGIN
    SET NOCOUNT ON;

    SELECT
        SUM(ISNULL(fmv.MonthVolumeUsage, 0)) AS TotaalVerbruik,
        SUM(ISNULL(fmv.MonthVolumeInjection, 0)) AS TotaalInjectie
    FROM FactMonthlyVolume fmv
    INNER JOIN DimUser du ON fmv.UserKey = du.UserKey
    WHERE du.EAN_ID = @EANID
      AND LEFT(CAST(fmv.StartDateKey AS VARCHAR), 6) = CAST(@Maand AS NVARCHAR(6));
END;
---------------------------------------------------------------------------------------
-- Toont lijst met alle mogelijke opties
SELECT 
    du.EAN_ID,
    LEFT(CAST(fmv.StartDateKey AS VARCHAR), 6) AS Maand
FROM FactMonthlyVolume fmv
JOIN DimUser du ON fmv.UserKey = du.UserKey
GROUP BY du.EAN_ID, LEFT(CAST(fmv.StartDateKey AS VARCHAR), 6)
ORDER BY du.EAN_ID, Maand;
-------------------------------------------------------------------
-- Test operatie 1
EXEC GetMonthlyUsageAndInjection 
    @EANID = '1008', 
    @Maand = 202203;
--------------------------------------------------------------------
-----------------------------------------------------------------------------------------
-- Operatie 2: Ophalen van het gemiddelde aantal uren zon per dag gedurende 
-- de afgelopen 31 dagen bij een bepaald meetstation met opgave van het id van 
-- het station.

CREATE OR ALTER PROCEDURE GetSunHoursLast31Days
    @StationId NVARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @WeatherStationKey INT;

-- Zoek de sleutel op basis van het ID (zoals gevraagd in de opgave)
    SELECT @WeatherStationKey = WeatherStationKey
    FROM DimWeatherStation
    WHERE WeatherStationId = @StationId;

    IF @WeatherStationKey IS NULL
    BEGIN
        RAISERROR ('Ongeldige StationId', 16, 1);
        RETURN;
    END;

    -- Haal de laatste 31 dagen met geldige zonuren op
    ;WITH LaatsteZonuren AS (
        SELECT TOP 31 Sun_Duration
        FROM FactWeather
        WHERE WeatherStationKey = @WeatherStationKey
          AND Sun_Duration IS NOT NULL
        ORDER BY DateKey DESC
    )
    SELECT 
        AVG(CAST(Sun_Duration AS FLOAT) / 60.0) AS GemiddeldZonurenPerDag
    FROM LaatsteZonuren;
END;
---------------------------------------------------------------------------------
--Ophalen lijst van mogelijke WeatherStationId's met hun WeatherStationName om te testen
SELECT 
    WeatherStationId,
    WeatherStationName
FROM DimWeatherStation
ORDER BY WeatherStationName;
---------------------------------------------------------------------------------
-- Test operatie 2 (Ophalen van het gemiddelde aantal uren zon per dag gedurende 
-- de afgelopen 31 dagen bij het station "DOURBES")
EXEC GetSunHoursLast31Days @StationId = '6455';
-----------------------------------------------------
-----------------------------------------------------
-- Operatie 3: Toevoegen van een bepaalde Belpex-waarde voor een bepaald moment, 
-- met opgave van het soort Belpex-waarde en de timestamp.
CREATE PROCEDURE AddBelpexValue
    @soort NVARCHAR(50),
    @timestamp DATETIME,
    @waarde FLOAT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @DateKey INT = CONVERT(INT, FORMAT(@timestamp, 'yyyyMMdd'));
    DECLARE @TimeKey INT = DATEPART(HOUR, @timestamp) * 100;

    IF @soort NOT IN ('BelpexPrice', 'Belpex_RLP_MPrice')
    BEGIN
        RAISERROR('Ongeldige soort. Gebruik BelpexPrice of Belpex_RLP_MPrice.', 16, 1);
        RETURN;
    END

    IF EXISTS (
        SELECT 1 FROM FactBelpex WHERE DateKey = @DateKey AND TimeKey = @TimeKey
    )
    BEGIN
        DECLARE @sql NVARCHAR(MAX) = '
            UPDATE FactBelpex
            SET ' + QUOTENAME(@soort) + ' = @waarde
            WHERE DateKey = @DateKey AND TimeKey = @TimeKey';
        
        EXEC sp_executesql @sql, 
            N'@waarde FLOAT, @DateKey INT, @TimeKey INT',
            @waarde, @DateKey, @TimeKey;
    END
    ELSE
    BEGIN
        IF @soort = 'BelpexPrice'
        BEGIN
            INSERT INTO FactBelpex (DateKey, TimeKey, BelpexPrice, Belpex_RLP_MPrice)
            VALUES (@DateKey, @TimeKey, @waarde, NULL);
        END
        ELSE
        BEGIN
            INSERT INTO FactBelpex (DateKey, TimeKey, BelpexPrice, Belpex_RLP_MPrice)
            VALUES (@DateKey, @TimeKey, NULL, @waarde);
        END
    END
END;
----------------------------------------------------------------------------------------
-- Test operatie 3 (doet een update, dus voegt een waarde toe):
EXEC AddBelpexValue
    @soort = 'BelpexPrice',
    @timestamp = '2025-01-23 15:00:00',
    @waarde = 123.45;
--------------------------------------------
-- Kijken of de waarde in de DB komt
SELECT * FROM FactBelpex
WHERE DateKey = 20250123 AND TimeKey = 1500;
----------------------------------------------
-- UNDO de UPDATE
DELETE FROM FactBelpex
WHERE DateKey = 20250123 AND TimeKey = 1500;



