#%%
import numpy as np
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from Global_variables import SSP_GCM
from Global_variables import creat_file
from scipy.optimize import linear_sum_assignment


def Sample(region, seed=42):
    scenarios = SSP_GCM()
    coord = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name='Station', header=0)
    coord = coord[coord['Region']==region].reset_index(drop=True)
    df = coord[['Station','Lon_Lat','Region']].copy()
    display(df.shape)
    df = df.loc[df.index.repeat(len(scenarios))].reset_index(drop=True)
    df['Scenario'] = scenarios * len(coord)
    display(df.shape)
    stations = coord['Station'].values
    soils = coord['Lon_Lat'].values
    n_station = len(stations)
    n_soil = len(soils)
    n_scen = len(scenarios)
    if n_station != n_soil:
        raise ValueError(f'Region{region}: stations ({n_station}) != soils ({n_soil})')
    if n_soil < n_scen:
        raise ValueError(f'Region{region}: {n_soil} soils < {n_scen} scenarios; '
                         'cannot give every station a different soil in every scenario.')
    rng = np.random.default_rng(seed + region)
    used = np.zeros((n_station, n_soil), dtype=bool)
    np.fill_diagonal(used, True)  
    assign = np.empty((n_scen, n_station), dtype=object)
    for s in range(n_scen):
        cost = rng.random((n_station, n_soil))
        cost[used] = 1e6
        rows, cols = linear_sum_assignment(cost)
        if cost[rows, cols].max() >= 1e6:
            raise RuntimeError(f'Region{region}: no feasible assignment at {scenarios[s]}')
        assign[s, rows] = soils[cols]
        used[rows, cols] = True
    assign_df = pd.DataFrame([
        {'Scenario': scenarios[s], 'Station': stations[i], 'Soil': assign[s, i]}
        for s in range(n_scen) for i in range(n_station)
    ])
    df = df.merge(assign_df, on=['Scenario', 'Station'], how='left', validate='one_to_one')
    df['SSP'] = df['Scenario'].str.extract(r'SSP(\d+)_')[0].astype(int)
    df['GCM'] = df['Scenario'].str.split('_', n=1).str[1]
    df.insert(0, 'Index', range(len(df)))
    df = df[['Index', 'Station', 'Lon_Lat', 'Soil', 'Region', 'Scenario', 'SSP', 'GCM']]
    if (df.groupby('Station')['Soil'].nunique() != n_scen).any():
        raise RuntimeError(f'Region{region}: some stations have repeated soils across scenarios.')
    if (df['Soil'] == df['Lon_Lat']).any():
        raise RuntimeError(f'Region{region}: some rows kept the original soil.')
    if df.duplicated(['Station', 'Soil']).any():
        raise RuntimeError(f'Region{region}: some station×soil combinations are repeated.')
    creat_file(PATH + '\\3_Chapter3_Samples')
    out = PATH + f'\\3_Chapter3_Samples\\Region{region}_samples.csv'
    df.to_csv(out, header=True, sep=',', index=False)
    print(f'Region{region}: {len(df)}')



# ++++++++++++ Samples ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        Sample(region)