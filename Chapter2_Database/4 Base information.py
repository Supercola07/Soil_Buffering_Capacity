#%%
import joblib
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from Global_variables import SSP_GCM
from joblib import Parallel, delayed
from Global_variables import creat_file



def Base_table():
    coord = pd.read_excel(PATH+'\\0_Database\\coord.xlsx',sheet_name='Station',header=0)
    stations = coord['Station'].values
    coord.index = stations
    df = coord[['Station','Lon','Lat','Lon_Lat','Region','Region_name']].copy()
    df.index = stations
    for i in stations:
        lon_lat = coord.loc[i,'Lon_Lat']
        maize_df = joblib.load(f'F:\\APSIM_Database_0.1deg\\4.Maize\\3.Sowing_Density\\{lon_lat}.pkl')
        sow_date = maize_df['Sow_date']
        density = maize_df['Density_2019_2023']
        reset_date = '01-Jan'
        df.loc[i,'density'] = density
        df.loc[i,'sow_date'] = sow_date
        df.loc[i,'sow_day'] = pd.to_datetime(sow_date, format='%d-%b').dayofyear
        df.loc[i,'reset_date'] = reset_date
        df.loc[i,'reset_day'] = pd.to_datetime(reset_date+'-1948', format='%d-%b-%Y').dayofyear
    display(df.head(10))
    df.to_csv(PATH + f'\\2_Chapter2_Database\\Base_information.csv', header=True, sep=',', index=False)
def Base_information(Scenario,if_reset):
    creat_file(PATH + f'\\2_Chapter2_Database\\Base_information\\{Scenario}')
    df = pd.read_csv(PATH + f'\\2_Chapter2_Database\\Base_information.csv', header=0)
    stations = df['Station'].values
    df.index = stations
    if Scenario == 'History':
        start = '01/01/1975'
        end = '31/12/2015'
        for i in stations:
            lon = round(df.loc[i, 'Lon'], 3)
            lat = round(df.loc[i, 'Lat'], 3)
            lon_lat = df.loc[i,'Lon_Lat']
            region = df.loc[i, 'Region']
            region_name = df.loc[i, 'Region_name']
            sow_date = df.loc[i, 'sow_date']
            density = df.loc[i, 'density']
            reset_date = df.loc[i, 'reset_date']
            l = {}
            l['Station'] = i
            l['Lon_Lat'] = lon_lat
            l['Lon'] = lon
            l['Lat'] = lat
            l['start'] = start
            l['end'] = end
            l['Region'] = region
            l['Region_name'] = region_name
            l['sow_date'] = sow_date
            l['density'] = density
            l['reset_date'] = reset_date
            l['if_reset'] = if_reset
            joblib.dump(l, PATH + f'\\2_Chapter2_Database\\Base_information\\{Scenario}\\{i}.pkl')
            print(f'finished_{Scenario}_{i}')
    else:
        start = '01/01/1975'
        end =   '31/12/2065'
        ssp,gcm = Scenario.split('_')
        for i in stations:
            lon = round(df.loc[i, 'Lon'], 3)
            lat = round(df.loc[i, 'Lat'], 3)
            lon_lat = df.loc[i,'Lon_Lat']
            region = df.loc[i, 'Region']
            region_name = df.loc[i, 'Region_name']
            sow_date = df.loc[i, 'sow_date']
            density = df.loc[i, 'density']
            reset_date = df.loc[i, 'reset_date']
            l = {}
            l['Station'] = i
            l['Lon_Lat'] = lon_lat
            l['Lon'] = lon
            l['Lat'] = lat
            l['start'] = start
            l['end'] = end
            l['Region'] = region
            l['Region_name'] = region_name
            l['sow_date'] = sow_date
            l['density'] = density
            l['reset_date'] = reset_date
            l['if_reset'] = if_reset
            joblib.dump(l, PATH + f'\\2_Chapter2_Database\\Base_information\\{Scenario}\\{i}.pkl')
            print(f'finished_{Scenario}_{i}')



# ++++++++++++ Base information ++++++++++++
if __name__ == '__main__':
    Base_table()
if __name__ == '__main__':
    IF_RESET = 'True'
    jobs = []
    scenarios = ['History'] + SSP_GCM()
    for scenario in scenarios:
        creat_file(PATH + f'\\2_Chapter2_Database\\Base_information\\{scenario}')
        jobs.append(delayed(Base_information)(scenario,IF_RESET))
    n_workers = 14
    Parallel(n_jobs=n_workers, backend='loky', verbose=1)(jobs)