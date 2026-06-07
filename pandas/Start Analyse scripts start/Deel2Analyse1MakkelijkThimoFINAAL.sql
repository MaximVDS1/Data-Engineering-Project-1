--  Deel 2

CREATE TABLE FactMonthlyVolume (
    UserKey INT,
    Year INT,
    Month INT,
    StartDateKey INT,
    StartDate DATE,
    MonthVolumeUsage FLOAT,
    MonthVolumeInjection FLOAT,
    MonthPeek FLOAT,
    MonthVolumeUsageDay FLOAT,
    MonthVolumeInjectionDay FLOAT,
    MonthVolumeUsageNight FLOAT,
    MonthVolumeInjectionNight FLOAT
);

WITH VolumeData AS (
    SELECT 
    fv.UserKey,
    d.Year,
    MONTH(d.FullDate) AS Month,
    d.DateKey,
    d.FullDate,
    d.NameDayDutch,
    fv.TimeKey,
    fv.Volume_decrease,
    fv.Volume_injection,
    CASE 
    WHEN (fv.TimeKey < 700 OR fv.TimeKey >= 2200) 
                 OR (d.NameDayDutch = 'Vrijdag' AND fv.TimeKey >= 2200) 
                 OR (d.NameDayDutch IN ('Zaterdag', 'Zondag')) 
                 OR (d.NameDayDutch = 'Maandag' AND fv.TimeKey < 700) 
            THEN 1 ELSE 0 
        END AS IsNachtTarief
    FROM FactVolume fv
    JOIN DimDate d ON fv.DateKey = d.DateKey
    WHERE d.NumberQuarter BETWEEN 1 AND 4
),
SamengevoegdeData AS (
    SELECT 
    UserKey,
    Year,
    Month,
    MIN(DateKey) AS StartDateKey,
    MIN(FullDate) AS StartDate,
    SUM(Volume_decrease) AS MonthVolumeUsage,
    SUM(Volume_injection) AS MonthVolumeInjection,
    MAX(Volume_decrease) * 4 AS MonthPeek,
    SUM(CASE WHEN IsNachtTarief = 0 THEN Volume_decrease ELSE 0 END) AS MonthVolumeUsageDay,
    SUM(CASE WHEN IsNachtTarief = 0 THEN Volume_injection ELSE 0 END) AS MonthVolumeInjectionDay,
    SUM(CASE WHEN IsNachtTarief = 1 THEN Volume_decrease ELSE 0 END) AS MonthVolumeUsageNight,
    SUM(CASE WHEN IsNachtTarief = 1 THEN Volume_injection ELSE 0 END) AS MonthVolumeInjectionNight
    FROM VolumeData
    GROUP BY UserKey, Year, Month
)

INSERT INTO FactMonthlyVolume 
(UserKey, Year, Month, StartDateKey, StartDate, 
 MonthVolumeUsage, MonthVolumeInjection, MonthPeek, 
 MonthVolumeUsageDay, MonthVolumeInjectionDay, 
 MonthVolumeUsageNight, MonthVolumeInjectionNight)
SELECT * FROM SamengevoegdeData;

-- Controle queries
--1. Controle om te kijken of alle gebruikers en maanden correct zijn geinsert
SELECT DISTINCT UserKey, Year, Month 
FROM FactMonthlyVolume
ORDER BY UserKey, Year, Month;

--2. Controle om te kijken of MonthVolumeUsage en MonthVolumeInjection overeenkomen met de opgetelde waarden in FactVolume
SELECT 
    fm.UserKey, fm.Year, fm.Month, 
    fm.MonthVolumeUsage, SUM(fv.Volume_decrease) AS BerekendVerbruik,
    fm.MonthVolumeInjection, SUM(fv.Volume_injection) AS BerekendeInjectie
FROM FactMonthlyVolume fm
JOIN FactVolume fv ON fm.UserKey = fv.UserKey
JOIN DimDate d ON fv.DateKey = d.DateKey
WHERE d.Year = fm.Year AND MONTH(d.FullDate) = fm.Month
GROUP BY fm.UserKey, fm.Year, fm.Month, fm.MonthVolumeUsage, fm.MonthVolumeInjection;

--3. Nagaan of MonthPeek correct berekend is: 4 keer de hoogste Volume_decrease waarde in die maand (controle piekberekening)
SELECT 
    fm.UserKey, fm.Year, fm.Month, 
    fm.MonthPeek, 
    MAX(fv.Volume_decrease) * 4 AS BerekendePiekwaarde
FROM FactMonthlyVolume fm
JOIN FactVolume fv ON fm.UserKey = fv.UserKey
JOIN DimDate d ON fv.DateKey = d.DateKey
WHERE d.Year = fm.Year AND MONTH(d.FullDate) = fm.Month
GROUP BY fm.UserKey, fm.Year, fm.Month, fm.MonthPeek;