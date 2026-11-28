#%%
import os
import json
import uuid
import shutil
import joblib
import datetime
import threading
import subprocess
import pandas as pd
from Global_variables import PATH



def Generate(station,scenario=None,soil_ll=None,if_sw='True',if_sn='True',resetdate=None):
    # ++++ base ++++
    if scenario is None: scenario = 'History'
    base = joblib.load(PATH+f'\\2_Chapter2_Database\\Base_information\\{scenario}\\{station}.pkl')
    lonlat = base['Lon_Lat']
    region = base['Region']
    if resetdate is None: resetdate = base['reset_date']
    # ++++ soil ++++
    if soil_ll is None: soil_ll = lonlat
    soil = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\2.Soil\\{soil_ll}.csv', header=0)
    # ++++ soil water ++++
    sw = pd.read_csv(PATH+f'\\2_Chapter2_Database\\Soil_water\\{station}.csv', header=0)
    months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    reset_month = months.index(resetdate.split('-')[1]) + 1
    sw = list(sw[f'month{reset_month}'])
    sw = [min(max(v, a), s) for v, a, s in zip(sw, soil['AirDry(mm/mm)'].values, soil['SAT(mm/mm)'].values)]
    sw = [round(i, 3) for i in sw]
    # ++++ APSIMX ++++
    with open(PATH+f'\\0_Database\\Standard_NG\\Region{region}.apsimx', 'r', encoding='utf-8') as f:
        data = json.load(f)
    # ++++ Clock ++++
    if scenario == 'History':
        year_st,year_ed = 1975,2020
    else:
        year_st,year_ed = 1975,2065
    data['Children'][0]['Children'][0]['Start'] = f'{year_st}-01-01T00:00:00'
    data['Children'][0]['Children'][0]['End'] = f'{year_ed}-01-01T00:00:00'
    # ++++ Weather ++++
    if scenario == 'History':
        data['Children'][0]['Children'][2]['FileName']= f'F:\\APSIM_Database_0.1deg\\1.MET_Station\\History\\{station}.met'
    else:
        ssp, gcm = scenario.split('_')
        data['Children'][0]['Children'][2]['FileName']= f'F:\\APSIM_Database_0.1deg\\1.MET_Station\\{ssp}\\{gcm}\\{station}.met'
    # ++++ Soil ++++
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['ParticleSizeSand'] = [round(i,3) for i in soil['Sand(%)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['ParticleSizeSilt'] = [round(i,3) for i in soil['Silt(%)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['ParticleSizeClay'] = [round(i,3) for i in soil['Clay(%)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['BD'] = [round(i,3) for i in soil['BD(g/cm3)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['AirDry'] = [round(i,3) for i in soil['LL(mm/mm)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['LL15'] = [round(i,3) for i in soil['LL(mm/mm)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['DUL'] = [round(i,3) for i in soil['DUL(mm/mm)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['SAT'] = [round(i,3) for i in soil['SAT(mm/mm)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['KS'] = [round(i,3) for i in soil['KS(mm/day)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][0]['Children'][0]['LL'] = [round(i,3) for i in soil['LL(mm/mm)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][2]['Carbon'] = [round(i,3) for i in soil['SOC(%)'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][2]['SoilCNRatio'] = [round(i,3) for i in soil['CN'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][3]['PH'] = [round(i,2) for i in soil['pH'].values]
    data['Children'][0]['Children'][5]['Children'][0]['Children'][4]['InitialValues'] = sw
    # ++++ Climate_control ++++
    if scenario == 'History':
        data['Children'][0]['Children'][5]['Children'][6]['Parameters']=[{'Key':'climate_control','Value': 'False'}]
    else:
        ssp, gcm = scenario.split('_')
        with open(f'F:\\APSIM_Database_0.1deg\\1.Tav_Amp\\{ssp}\\{gcm}\\{station}.txt', 'r', encoding='utf-8') as f:
            Climate_control = f.read()
        data['Children'][0]['Children'][5]['Children'][6]['CodeArray'] = [Climate_control]
    # ++++ SoilReset_Water ++++
    para = [{'Key': 'if_reset', 'Value': 'True'}, 
            {'Key': 'reset_date', 'Value': base['reset_date']}, 
            {'Key': 'mm_or_pct', 'Value': 'mm'}, 
            {'Key': 'SW', 'Value': sw}]
    data['Children'][0]['Children'][5]['Children'][7]['Parameters'] = para
    # ++++ SoilReset_Nutrient ++++
    para = [{'Key': 'if_reset_Nutrient', 'Value': if_sn},
            {'Key': 'if_reset_SurfaceOM', 'Value': if_sn},
            {'Key': 'reset_date', 'Value': resetdate},
            {'Key': 'reset_start_year', 'Value': year_st},
            {'Key': 'reset_end_year', 'Value': year_ed}]
    data['Children'][0]['Children'][5]['Children'][8]['Parameters'] = para
    # ++++ Sow_Hav ++++
    fer = 150
    para = [{'Key': 'sow_date', 'Value':base['sow_date']},
            {'Key': 'Maize_Cultivar', 'Value':'Local'}, 
            {'Key': 'Sow_Density', 'Value':base['density']}, 
            {'Key': 'Sow_Depth', 'Value': '50'}, 
            {'Key': 'Sow_RowSpace', 'Value': '600'}, 
            {'Key': 'Sow_UreaN', 'Value':fer}, 
            {'Key': 'Sow_UreaN_depth', 'Value': '30'}, 
            {'Key': 'Sow_Irrigation', 'Value': '10'},
            {'Key': 'manureDM', 'Value':'0'}, 
            {'Key': 'Sow_ManureNConc', 'Value':'0.02'}, 
            {'Key': 'Sow_ManurePConc', 'Value':'0'},
            {'Key': 'Sow_Manure_IncoprateFract', 'Value': '0.5'}, 
            {'Key': 'Sow_Manure_IncoprateDepth', 'Value': '10'}, 
            {'Key': 'if_runoff_irrigation', 'Value': 'False'}]
    data['Children'][0]['Children'][5]['Children'][9]['Parameters'] = para

    # d = data['Children'][0]['Children'][5]['Children'][7]['Parameters']
    # try:print(d.keys())
    # except:print(d)

    return data



def _log_failure(fail_root, pathway, reason, output=None):
    FAIL_LOCK = threading.Lock()
    detail = ''
    if output:
        if isinstance(output, bytes):
            detail = output.decode('utf-8', 'ignore')
        else:
            detail = str(output)
        detail = detail[-4000:]
    try:
        os.makedirs(fail_root, exist_ok=True)
        with FAIL_LOCK:
            with open(os.path.join(fail_root, 'failed_runs.log'), 'a', encoding='utf-8') as f:
                f.write(f'===== {datetime.datetime.now():%Y-%m-%d %H:%M:%S} | {pathway} | {reason} =====\n')
                if detail:
                    f.write(detail.rstrip() + '\n')
                f.write('\n')
    except Exception:
        pass

def Run(pathway):
    root = 'F:\\Temp'
    exe = 'D:\\Software\\APSIM_NG\\Install\\APSIM2026.6.8057.0\\bin\\Models.exe'
    temp_dir = os.path.join(root, uuid.uuid4().hex)
    os.makedirs(temp_dir, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k.upper() not in ('TEMP', 'TMP')}
    env['TEMP'] = temp_dir 
    env['TMP'] = temp_dir
    env['DOTNET_gcServer'] = '0'
    env['DOTNET_EnableDiagnostics'] = '0'
    base = os.path.splitext(pathway)[0]
    try:
        subprocess.run([exe, pathway, '--csv'],
                       check=True, env=env,
                       stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
        return True
    except subprocess.CalledProcessError as e:
        _log_failure(root, pathway, f'exit={e.returncode}', e.stdout)
        return False
    except OSError as e:
        _log_failure(root, pathway, f'OSError: {e}', None)
        return False
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
        for ext in ['.db', '.db-shm', '.db-wal']:
            try:
                os.remove(base + ext)
            except (FileNotFoundError, PermissionError):
                pass

