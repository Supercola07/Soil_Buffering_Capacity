#%%
import os
import json
import uuid
import shutil
import datetime
import threading
import subprocess
import pandas as pd
from Global_variables import PATH



def Generate(station,lonlat,region,year,density=None,sowdate=None,nt=None,it=None):
    # ++++ soil & soil water ++++
    soil = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\2.Soil\\{lonlat}.csv', header=0)
    soilwater = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\3.Soil_Moisture\\{lonlat}.csv', header=0)
    index = soilwater[(soilwater['year']==year)&(soilwater['month']==1)].index
    sw = list(soilwater.loc[index,'Depth_1':'Depth_8'].values[0])
    sw = [round(i, 3) for i in sw]
    soil['SW'] = sw
    # ++++ APSIMX ++++
    with open(PATH+f'\\1_Chapter1_CV\\1_Standard\\Region{region}.apsimx', 'r', encoding='utf-8') as f:
        data = json.load(f)
    # ++++ Clock ++++
    data['Children'][0]['Children'][0]['Start'] = f'{year}-01-01T00:00:00'
    data['Children'][0]['Children'][0]['End'] = f'{year}-12-31T00:00:00'
    # ++++ Weather ++++
    data['Children'][0]['Children'][2]['FileName'] = f'F:\\APSIM_Database_0.1deg\\1.MET_Station\\History\\{station}.met'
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
    # ++++ SoilReset_Water ++++
    resetdate = datetime.datetime.strptime(sowdate, '%d-%b').replace(year=1948)
    resetdate = resetdate - datetime.timedelta(days=3)
    resetdate = resetdate.strftime('%d-%b')
    para = [{'Key': 'if_reset', 'Value': 'True'},
            {'Key': 'reset_date', 'Value': resetdate},
            {'Key': 'mm_or_pct', 'Value': 'mm'}, 
            {'Key': 'SW1', 'Value': soil.loc[0,'SW']}, 
            {'Key': 'SW2', 'Value': soil.loc[1,'SW']}, 
            {'Key': 'SW3', 'Value': soil.loc[2,'SW']}, 
            {'Key': 'SW4', 'Value': soil.loc[3,'SW']}, 
            {'Key': 'SW5', 'Value': soil.loc[4,'SW']}, 
            {'Key': 'SW6', 'Value': soil.loc[5,'SW']}, 
            {'Key': 'SW7', 'Value': soil.loc[6,'SW']}, 
            {'Key': 'SW8', 'Value': soil.loc[7,'SW']}]
    data['Children'][0]['Children'][5]['Children'][5]['Parameters'] = para
    # ++++ Sow ++++
    sow_fer = nt[0]
    sow_irr = it[0]
    del nt[0],it[0]
    para = [{'Key': 'sow_date', 'Value': sowdate},
            {'Key': 'Maize_Cultivar', 'Value': 'Local'},
            {'Key': 'Sow_Density', 'Value': density},
            {'Key': 'Sow_Depth', 'Value': '50'},
            {'Key': 'Sow_RowSpace', 'Value': 600},
            {'Key': 'Sow_UreaN', 'Value': sow_fer},
            {'Key': 'Sow_UreaN_depth', 'Value': '30'},
            {'Key': 'Sow_Irrigation', 'Value': sow_irr}]
    data['Children'][0]['Children'][5]['Children'][6]['Parameters'] = para
    # ++++ Other mangement ++++
    para = [{'Key':'FertiliserAmounts', 'Value':f'{nt[0]},{nt[1]},{nt[2]},{nt[3]},{nt[4]},{nt[5]},{nt[6]},{nt[7]}'},
            {'Key':'IrrigationAmounts', 'Value':f'{it[0]},{it[1]},{it[2]},{it[3]},{it[4]},{it[5]},{it[6]},{it[7]}'}]
    data['Children'][0]['Children'][5]['Children'][7]['Parameters'] = para

    # d = data['Children'][0]['Children'][5]['Children'][6]['Parameters']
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

