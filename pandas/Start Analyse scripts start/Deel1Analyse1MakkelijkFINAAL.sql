-- Analyse 1 makkelijk Thimo

-- Deel 1
-- Nieuwe kolom 'User_Type' toevoegen aan DimUser
ALTER TABLE DimUser
ADD User_Type VARCHAR(50) NULL;

-- Vul de kolom 'User_Type' met de juiste gebruikerscategorie
UPDATE DimUser
SET User_Type = 
  CASE 
    WHEN PV_Installation_Indicator = 1 AND Heat_pump_indicator = 0 AND Electric_Vehicle_Indicator = 0 THEN 'Met zonnepanelen'
    WHEN PV_Installation_Indicator = 0 AND Heat_pump_indicator = 0 AND Electric_Vehicle_Indicator = 0 THEN 'Zonder zonnepanelen'
    WHEN PV_Installation_Indicator = 1 AND Heat_pump_indicator = 1 AND Electric_Vehicle_Indicator = 0 THEN 'Met warmtepomp en met zonnepanelen'
    WHEN PV_Installation_Indicator = 1 AND Heat_pump_indicator = 0 AND Electric_Vehicle_Indicator = 1 THEN 'Met zonnepanelen en een thuisopladend EV'
    WHEN PV_Installation_Indicator = 0 AND Heat_pump_indicator = 0 AND Electric_Vehicle_Indicator = 1 THEN 'Zonder zonnepanelen en met een thuisopladend EV'
    ELSE 'Onbekend'
  END;

 -- Controleren of de juiste gebruikerscategorie is toegevoegd aan DimUser
 SELECT * FROM DimUser;
