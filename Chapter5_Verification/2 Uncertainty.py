#%%
import numpy as np
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from joblib import Parallel, delayed
from Global_variables import SSP_GCM
from Global_variables import creat_file
from sklearn.ensemble import RandomForestRegressor


def Performance():
    regions = [1,2,3,4,5]
    droughts = ['ed','md']
    B = 300
    def One_boot(region, drought, boot):
        soilvars = ['SOC','AN','CN','pH','Sand','Silt','Clay','BD','LL','DUL','SAT','KS']
        features = ['SSP','Period','density','maxt','mint','radn','rain'] + soilvars
        def R2(y, p):
            return 1 - ((y-p)**2).sum()/((y-y.mean())**2).sum()
        def RMSE(y, p):
            return np.sqrt(((y-p)**2).mean())
        df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Region{region}_{drought}.csv', header=0)
        df.dropna(inplace=True)
        x = df[features].values
        y = df['yield'].values/1000
        rng = np.random.default_rng(10000*region + boot)
        idx = rng.integers(0, len(df), len(df))
        inb = np.zeros(len(df), bool)
        inb[np.unique(idx)] = True
        model = RandomForestRegressor(random_state=23+boot,
                                      n_estimators=200,
                                      max_depth=20,
                                      min_samples_leaf=5,
                                      max_features={1:0.4,2:0.4,3:0.3,4:0.6,5:0.6}[region],
                                      n_jobs=8)
        model.fit(x[idx], y[idx])
        p_train = model.predict(x[idx])
        p_val = model.predict(x[~inb])
        return {'Region':region, 'Drought':drought, 'Boot':boot,
                'n_train':len(idx), 'n_val':int((~inb).sum()),
                'R2_train':R2(y[idx], p_train), 'RMSE_train':RMSE(y[idx], p_train),
                'R2_val':R2(y[~inb], p_val), 'RMSE_val':RMSE(y[~inb], p_val)}
    jobs = []
    for region in regions:
        for drought in droughts:
            for boot in range(B):
                jobs.append(delayed(One_boot)(region, drought, boot))
    res = Parallel(n_jobs=10, backend='loky', verbose=5)(jobs)
    val = pd.DataFrame(res)
    rows = []
    for (region, drought), g in val.groupby(['Region','Drought']):
        rows.append({'Region':region, 'Drought':drought,
                     'R2_train':g['R2_train'].mean(),
                     'R2_val':g['R2_val'].mean(),
                     'R2_val_p5':np.percentile(g['R2_val'],5),
                     'R2_val_p95':np.percentile(g['R2_val'],95),
                     'R2_val_min':g['R2_val'].min(),
                     'R2_val_max':g['R2_val'].max(),
                     'RMSE_train':g['RMSE_train'].mean(),
                     'RMSE_val':g['RMSE_val'].mean(),
                     'n_boot':len(g)})
    summary = pd.DataFrame(rows)
    creat_file(PATH + '\\5_Chapter5_Verification\\2_Uncertainty')
    val.to_csv(PATH + '\\5_Chapter5_Verification\\2_Uncertainty\\Performance_boot.csv',header=True, sep=',', index=False, encoding='utf-8-sig')
    summary.to_csv(PATH + '\\5_Chapter5_Verification\\2_Uncertainty\\Performance_summary.csv',header=True, sep=',', index=False, encoding='utf-8-sig')
    display(summary)
    print(summary.shape, val.shape)


def Bootstrap():
    regions = [1,2,3,4,5]
    B = 300
    def One_boot(region, boot):
        droughts = ['ed','md','drt']
        soilcols = ['SOC(%)','AN(ppm)','CN','pH','Sand(%)','Silt(%)','Clay(%)','BD(g/cm3)','LL(mm/mm)','DUL(mm/mm)','SAT(mm/mm)','KS(mm/day)']
        soilvars = ['SOC','AN','CN','pH','Sand','Silt','Clay','BD','LL','DUL','SAT','KS']
        features = ['SSP','Period','density','maxt','mint','radn','rain'] + soilvars
        rng = np.random.default_rng(10000*region + boot)
        models = {}
        for drought in droughts:
            df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Region{region}_{drought}.csv', header=0)
            df.dropna(inplace=True)
            x = df[features].values
            y = df['yield'].values/1000
            idx = rng.integers(0, len(df), len(df))
            model = RandomForestRegressor(random_state=23+boot,
                                          n_estimators=200,
                                          max_depth=20,
                                          min_samples_leaf=5,
                                          max_features={1:0.4,2:0.4,3:0.3,4:0.6,5:0.6}[region],
                                          n_jobs=8)
            model.fit(x[idx], y[idx])
            models[drought] = model
        coord = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name='Station', header=0)
        c = coord[coord['Region']==region].reset_index(drop=True)
        stations = c['Station'].astype(int).values
        soils = c['Lon_Lat'].values
        n = len(c)
        soil = pd.read_csv(PATH + '\\2_Chapter2_Database\\Soil_1m.csv', header=0).set_index('Lon_Lat')
        soil_feat = soil.loc[soils, soilcols].values
        base = pd.read_csv(PATH + '\\2_Chapter2_Database\\Base_information.csv',
                           usecols=['Station','density']).set_index('Station')
        dens = base.loc[stations, 'density'].values
        clim = {}
        def Delta(scenario, var, period, drought):
            key = (scenario, var)
            if key not in clim:
                clim[key] = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\3_Drought\\{scenario}\\{var}.csv',
                                        header=0).set_index('Station')
            d = clim[key]
            name = {'ed':'ed','md':'md','drt':'drought'}[drought]
            return d[f'{period}_{name}'] - d[f'{period}_no']
        curves = {}
        x = np.empty((n*n, len(features)))
        x[:,2] = np.repeat(dens, n)
        x[:,7:] = np.tile(soil_feat, (n, 1))
        for drought in droughts:
            model = models[drought]
            for scenario in SSP_GCM():
                ssp = int(scenario.split('_')[0][3:])
                for period in ['hist','futu']:
                    x[:,0] = ssp
                    x[:,1] = {'hist':0,'futu':1}[period]
                    cl = np.column_stack([Delta(scenario, var, period, drought).reindex(stations).values
                                          for var in ['maxt','mint','radn','rain']])
                    x[:,3:7] = np.repeat(cl, n, axis=0)
                    pred = model.predict(x).reshape(n, n).mean(axis=0).round(4)
                    curves[(ssp,period,drought)] = curves.get((ssp,period,drought), 0) + pred
        for key in curves:
            curves[key] = curves[key]/26

        tab = pd.DataFrame({f'SSP{s}_{p}_{d}': curves[(s,p,d)]
                            for s in [245,585] for p in ['hist','futu'] for d in droughts})
        order = np.argsort(tab['SSP585_futu_drt'].values, kind='stable')
        tab = tab.iloc[order].reset_index(drop=True)
        box = pd.qcut(np.arange(len(tab)), 10, labels=False) + 1
        sbc_rows = []
        for drought in ['ed','md']:
            for stage, pref in [('hist','SSP585_hist'), ('ssp245','SSP245_futu'), ('ssp585','SSP585_futu')]:
                col = f'{pref}_{drought}'
                sbc = tab[col].values[box==10].mean() - tab[col].values[box==1].mean()
                sbc_rows.append({'Region':region, 'Drought':drought, 'Stage':stage,
                                 'Boot':boot, 'SBC':sbc})
        return pd.DataFrame(sbc_rows)
    res = Parallel(n_jobs=10, backend='loky', verbose=5)(delayed(One_boot)(region, boot) for region in regions for boot in range(B))
    sbc = pd.concat(res, ignore_index=True)

    rows = []
    for (region, drought, stage), g in sbc.groupby(['Region','Drought','Stage']):
        s = g['SBC'].values
        rows.append({'Region':region, 'Drought':drought, 'Stage':stage,
                     'SBC_sd':s.std(ddof=1),
                     'SBC_p5':np.percentile(s,5), 'SBC_p95':np.percentile(s,95),
                     'SBC_min':s.min(), 'SBC_max':s.max(), 'n_boot':len(s)})
    summary = pd.DataFrame(rows)
    point = []
    for region in regions:
        info = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\ALL\\Region{region}_information.csv',
                           header=0).set_index('col')
        for drought in ['ed','md']:
            for stage, pref in [('hist','SSP585_hist'), ('ssp245','SSP245_futu'), ('ssp585','SSP585_futu')]:
                point.append({'Region':region, 'Drought':drought, 'Stage':stage,
                              'SBC_point':info.loc[f'{pref}_{drought}','Buffer']})
    summary = summary.merge(pd.DataFrame(point), on=['Region','Drought','Stage'], how='left')
    summary['SBC_mean'] = summary['SBC_point']
    summary = summary[['Region','Drought','Stage','SBC_mean','SBC_sd','SBC_p5','SBC_p95',
                       'SBC_min','SBC_max','SBC_point','n_boot']]

    creat_file(PATH + '\\5_Chapter5_Verification\\2_Uncertainty')
    summary.to_csv(PATH + '\\5_Chapter5_Verification\\2_Uncertainty\\SBC_Uncertainty.csv',header=True, sep=',', index=False, encoding='utf-8-sig')
    sbc.to_csv(PATH + '\\5_Chapter5_Verification\\2_Uncertainty\\SBC_Replicates.csv',header=True, sep=',', index=False, encoding='utf-8-sig')
    display(summary)
    print(summary.shape, sbc.shape)


# ++++++++++++ RF uncertainty bootstrap ++++++++++++
if __name__ == '__main__':
    Performance()
if __name__ == '__main__':
    Bootstrap()
