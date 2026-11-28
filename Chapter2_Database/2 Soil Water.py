#%%
import pandas as pd
from Global_variables import PATH
from Global_variables import creat_file


def Soil_water():
    coord = pd.read_excel(PATH+'\\0_Database\\coord.xlsx',sheet_name='Station',header=0)
    stations = coord['Station'].values
    coord.index = stations
    base = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\2.Soil\\73.6_39.3.csv',header=0)
    base = base[['Depth(cm)']]
    for i in stations:
        lonlat = coord.loc[i,'Lon_Lat']
        df = base.copy()
        data = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\3.Soil_Moisture\\{lonlat}.csv',header=0)
        for month in range(1,13):
            d = data[data['month']==month]
            d = d.mean(axis=0)
            for depth in range(0,8):
                df.loc[depth,f'month{month}'] = d[f'Depth_{depth+1}']
        df.to_csv(PATH+f'\\2_Chapter2_Database\\Soil_water\\{i}.csv', header=True, sep=',', index=False)
        print(f'finished_{i}')



# ++++++++++++ Soil Water ++++++++++++
if __name__ == '__main__':
    creat_file(PATH+f'\\2_Chapter2_Database\\Soil_water')
    Soil_water()