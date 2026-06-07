import pandas as pd
import sqlalchemy

engine = sqlalchemy.create_engine("mssql+pyodbc://SA:Groep12!@localhost/DigitalMeterDWH?driver=ODBC+Driver+17+for+SQL+Server")
table_name = "FactWeather"
database = "DigitalMeterDWH"
weather_df = pd.read_csv("/home/vicuser/data-disk/weerdata/aws.csv")

with engine.connect() as conn:
    max_key = conn.execute(sqlalchemy.text("SELECT ISNULL(MAX(WeatherKey), 0) FROM FactWeather")).scalar()
weather_df['WeatherKey'] = range(max_key + 1, max_key + 1 + len(weather_df))
weather_df['timestamp'] = pd.to_datetime(weather_df['timestamp'], errors='coerce')
weather_df['DateKey'] = weather_df['timestamp'].dt.strftime('%Y%m%d').astype(int)
weather_df['TimeKey'] = weather_df['timestamp'].dt.strftime('%H%M').astype(int)

with engine.connect() as conn:
    query = "SELECT WeatherStationKey, weatherstationId FROM DimWeatherStation"
    dim_weather_station_df = pd.read_sql(query, conn)

weather_df['code'] = pd.to_numeric(weather_df['code'], errors='coerce')
dim_weather_station_df['weatherstationId'] = pd.to_numeric(dim_weather_station_df['weatherstationId'], errors='coerce')

# Nu de merge uitvoeren
merged_df = pd.merge(weather_df, dim_weather_station_df, left_on='code', right_on='weatherstationId', how='left')

# kolommen hernoemen
fact_weather_df = merged_df.rename(columns={
    'precip_quantity': 'PrecipQuantity',
    'temp_avg': 'TempAvg',
    'temp_max': 'TempMax',
    'temp_min': 'TempMin',
    'temp_grass_pt100_avg': 'TempGrassPt100Avg',
    'temp_soil_avg': 'TempSoilAvg',
    'temp_soil_avg_5cm': 'TempSoilAvg5cm',
    'temp_soil_avg_10cm': 'TempSoilTempSoilAvg10cm',
    'temp_soil_avg_20cm': 'TempSoilTempSoilAvg20cm',
    'wind_speed_10m': 'WindSpeed10m',
    'wind_speed_avg_30m': 'WindSpeedAvg30m',
    'wind_gusts_speed': 'WindGustSpeed',
    'humidity_rel_shelter_avg': 'HumidityRelShelterAvg',
    'pressure': 'Pressure',
    'sun_duration': 'Sun_Duration',
    'short_wave_from_sky_avg': 'ShortWaveFromSkyAvg',
    'sun_int_avg': 'Sun_IntAvg'
})

# Relevante kolommen selecteren
fact_weather_df = fact_weather_df[['WeatherKey', 'DateKey', 'TimeKey', 'WeatherStationKey', 'PrecipQuantity', 'TempAvg', 
                                   'TempMax', 'TempMin', 'TempGrassPt100Avg', 'TempSoilAvg', 'TempSoilAvg5cm', 
                                   'TempSoilTempSoilAvg10cm', 'TempSoilTempSoilAvg20cm', 'WindSpeed10m', 
                                   'WindSpeedAvg30m', 'WindGustSpeed', 'HumidityRelShelterAvg', 'Pressure', 
                                   'Sun_Duration', 'ShortWaveFromSkyAvg', 'Sun_IntAvg']]

# Controleer of er geen null-waarden zijn in de kolommen voor invoeging
fact_weather_df = fact_weather_df.where(pd.notnull(fact_weather_df), None)

# Vul de tabel in SQL Server als er nieuwe gegevens zijn
fact_weather_df.to_sql('FactWeather', engine, if_exists="append", index=False)
print(f"{table_name} succesvol geëxporteerd naar {database} in SQL Server.")
