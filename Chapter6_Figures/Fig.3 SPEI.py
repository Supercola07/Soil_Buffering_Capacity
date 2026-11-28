#%%
import os
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
from Global_variables import SSP_GCM
from matplotlib.patches import Polygon
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6


def Tables(ssp):
    df = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\2_Sum\\SSP245_ACC1\\SPEI.csv',header=0)
    df = df[['Station','Lon_Lat','Lon','Lat','Region']].copy()
    l = SSP_GCM(ssp=ssp)
    years_hist = [str(y) for y in range(1975, 2015)]
    years_futu = [str(y) for y in range(2025, 2065)]
    cols = {}
    for s in l:
        d = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\2_Sum\\{s}\\SPEI.csv',header=0)
        d.index = d['Station'].values
        hist = d.loc[df['Station'].values, years_hist]
        futu = d.loc[df['Station'].values, years_futu]
        cols[f'Int_hist_{s}'] = hist.mask(hist >= -0.5).mean(axis=1).values
        cols[f'Int_futu_{s}'] = futu.mask(futu >= -0.5).mean(axis=1).values
        cols[f'Fre_hist_{s}'] = (hist < -0.5).sum(axis=1).values
        cols[f'Fre_futu_{s}'] = (futu < -0.5).sum(axis=1).values
    new = pd.DataFrame(cols)
    for v in ['Int_hist', 'Int_futu', 'Fre_hist', 'Fre_futu']:
        new[f'{v}'] = new[[f'{v}_{s}' for s in l]].mean(axis=1)
    df = pd.concat([df, new], axis=1)
    df = df[['Station','Lon_Lat','Lon','Lat','Region','Int_hist','Int_futu','Fre_hist','Fre_futu']]
    df.to_csv(PATH + f'\\Figures\\Fig.3\\SPEI_SSP{ssp}.csv', header=True, sep=',', index=False)


def subpic(width,height):
    fig = plt.figure(figsize=[width,height], dpi=700)
    left = 0.1
    down = 0.08
    w1 = 0.37
    w2 = 0.08
    h = 0.43
    sw = 0.02
    sh = 0.03
    ax1 = plt.axes([left, down + sh + h, w1, h])
    ax2 = plt.axes([left + w1 + sw, down + sh + h, w1, h])
    bx1 = plt.axes([left, down, w1, h])
    bx2 = plt.axes([left + w1 + sw, down, w1, h])
    l_sw = 0.03
    legend = plt.axes([left + 2 * (w1 + sw) + l_sw, down, w2, h * 2 + sh])
    return ax1,ax2,bx1,bx2,legend
def Plot_frequency_intensity(ssp,ax1,ax2):
    def Boxplot(position,values_hist,values_futu,ax):
        boxwidth = 0.2
        lw = 0.2
        mean_lw = 0.5
        boxprops = dict(linewidth=lw, color='black')
        meanprops1 = dict(color='#4D619E', linewidth=mean_lw,linestyle='-')
        meanprops3 = dict(color='#FD8D3C', linewidth=mean_lw, linestyle='-')
        whiskerprops = dict(color='black', linewidth=lw)
        capprops = dict(color='black', linewidth=lw)
        move = 0.15
        box1 = ax.boxplot(values_hist, positions=[position - move], whis=[10, 90], showfliers=False, vert=True,
                          patch_artist=True, widths=boxwidth, boxprops=boxprops,
                          showmeans=True, meanline=True, meanprops=meanprops1, medianprops={'linestyle': 'None'},
                          whiskerprops=whiskerprops, capprops=capprops)
        box3 = ax.boxplot(values_futu, positions=[position + move], whis=[10, 90], showfliers=False, vert=True,
                          patch_artist=True, widths=boxwidth, boxprops=boxprops,
                          showmeans=True, meanline=True, meanprops=meanprops3, medianprops={'linestyle': 'None'},
                          whiskerprops=whiskerprops, capprops=capprops)
        box1['boxes'][0].set_facecolor('#9CBBFF')
        box3['boxes'][0].set_facecolor('#FDE725')
        ax.set_xlim([0.5, 5.5])
        ax.set_xticks([1,2,3,4,5])

    for region in [1,2,3,4,5]:
        df = pd.read_csv(PATH + f'\\Figures\\Fig.3\\SPEI_SSP{ssp}.csv', header=0)
        df = df[df['Region']==region]
        df.dropna(inplace=True)
        Boxplot(region,df['Fre_hist'].values,df['Fre_futu'].values,ax1)
        Boxplot(region,df['Int_hist'].values,df['Int_futu'].values,ax2)
    ax1.spines['top'].set_linewidth(0.5)
    ax1.spines['right'].set_linewidth(0.5)
    ax1.spines['left'].set_linewidth(0.5)
    ax1.spines['bottom'].set_linewidth(0.5)
    ax1.tick_params(axis='x', which='both', bottom=True, labelbottom=False, top=False, labeltop=False)
    ax1.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax1.tick_params(axis='x', length=2, width=0.5, pad=1, direction='in')
    ax1.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax2.spines['top'].set_linewidth(0.5)
    ax2.spines['right'].set_linewidth(0.5)
    ax2.spines['left'].set_linewidth(0.5)
    ax2.spines['bottom'].set_linewidth(0.5)
    ax2.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
    ax2.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax2.tick_params(axis='x', length=2, width=0.5, pad=1, direction='out')
    ax2.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax2.set_xticklabels(labels=['NEC', 'NWC', 'NCP', 'SWC', 'SEC'],size=5)
    ax1.set_ylim([9.5, 14.1])
    ax2.set_ylim([-0.87, -1.23])
    ax1.text(0.05, 0.06, f'SSP{ssp}', ha='left', va='bottom', transform=ax1.transAxes)
    ax2.text(0.05, 0.06, f'SSP{ssp}', ha='left', va='bottom', transform=ax2.transAxes)
    ax1.set_yticks([11,12,13,14])
    ax2.set_yticks([-1.0,-1.1,-1.2])
    if ssp==585:
        ax1.text(1.03, 0.52, 'Frequency of drought', ha='left', va='center', rotation=270, transform=ax1.transAxes)
        ax2.text(1.03, 0.45, 'Intensity of drought', ha='left', va='center', rotation=270, transform=ax2.transAxes)
        ax1.set_yticklabels(labels=[])
        ax2.set_yticklabels(labels=[])
    else:
        ax1.set_yticklabels(labels=[11,12,13,14])
        ax2.set_yticklabels(labels=[-1.0,-1.1,-1.2])
def Plot_more_serious_drought(ax):
    def arrow(x,y_start,y_end,Ax):
        colors = ['white','#C04F15']
        n_bins = 100
        cmap_name = 'my_cmap'
        cmap = LinearSegmentedColormap.from_list(cmap_name, colors, N=n_bins)
        for i in range(n_bins):
            Ax.fill_between([x - 0.05, x + 0.05],
                            y_start + (y_end - y_start) * i / n_bins,
                            y_start + (y_end - y_start) * (i + 1) / n_bins,
                            color=cmap(i / n_bins))
        if y_end>y_start:
            triangle = [[x-0.2,y_end], [x,y_end+0.5], [x+0.2,y_end]]
        else:
            triangle = [[x-0.2,y_end], [x,y_end-0.5], [x+0.2,y_end]]
        triangle_shape = Polygon(triangle, closed=True, edgecolor=None, facecolor='#C04F15')
        Ax.add_patch(triangle_shape)
    ax.set_ylim([0,10])
    ax.set_xlim([0,1])
    arrow(0.3,5,9.5,ax)
    arrow(0.3,0,4.5,ax)
    ax.text(0.5, 0.5, 'More serious drought',rotation=270,ha='left',va='center',transform=ax.transAxes)
    ax.spines['top'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.spines['bottom'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(which='both',left=False,labelleft=False,bottom=False, labelbottom=False)


# ++++++++++++ Tables ++++++++++++
if __name__ == '__main__':
    Tables(245)
    Tables(585)


# ++++++++++++ Plots of droughts box ++++++++++++
if __name__ == '__main__':
    ax1,ax2,bx1,bx2,legend = subpic(2.22,1.5)
    Plot_frequency_intensity(245,ax1,bx1)
    Plot_frequency_intensity(585,ax2,bx2)
    Plot_more_serious_drought(legend)
    plt.savefig(PATH + f'\\Figures\\Fig.3\\frequency_intensity.jpg', dpi=700)
    os.startfile(PATH + f'\\Figures\\Fig.3\\frequency_intensity.jpg')
    plt.close('all')

