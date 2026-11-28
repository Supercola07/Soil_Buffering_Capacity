#%%
import numpy as np
import pandas as pd
from Global_variables import PATH
from sklearn.neighbors import BallTree


def Match_LonLat():
    df = pd.read_excel(PATH+'\\1_Chapter1_CV\\1_Standard\\C&V_Table.xlsx', sheet_name='Data', header=0)
    df = df[['SID','Lon','Lat']]
    df.index = df['SID'].values
    total_sample = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv', header=0)
    grid_coords_rad = np.radians(total_sample[['Lat','Lon']].values) 
    point_coords_rad = np.radians(df[['Lat', 'Lon']].values)
    tree = BallTree(grid_coords_rad, metric='haversine')
    distances_rad, indices = tree.query(point_coords_rad, k=1)
    distances_km = distances_rad * 6371.0
    df['Lon_Lat'] = total_sample.iloc[indices.flatten()]['Lon_Lat'].values
    df['Match_Distance_km'] = distances_km.flatten()
    print(df.head(50))
    df.to_csv(f'C:\\Users\\74930\\Desktop\\CV.csv', header=True, sep=',', index=False)
def Match_Station():
    df = pd.read_excel(PATH+'\\1_Chapter1_CV\\1_Standard\\C&V_Table.xlsx', sheet_name='Data', header=0)
    df = df[['SID','Lon','Lat']]
    df.index = df['SID'].values
    total_station = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name='Station', header=0)
    total_station = total_station[['Station','Lon','Lat']]
    grid_coords_rad = np.radians(total_station[['Lat','Lon']].values) 
    point_coords_rad = np.radians(df[['Lat', 'Lon']].values)
    tree = BallTree(grid_coords_rad, metric='haversine')
    distances_rad, indices = tree.query(point_coords_rad, k=1) 
    distances_km = distances_rad * 6371.0 
    df['Station'] = total_station.iloc[indices.flatten()]['Station'].values
    df['Match_Distance_km'] = distances_km.flatten()
    print(df.head(10))
    df.to_csv(f'C:\\Users\\74930\\Desktop\\CV.csv', header=True, sep=',', index=False)


if __name__ == '__main__':
    Match_LonLat()
if __name__ == '__main__':
    Match_Station()