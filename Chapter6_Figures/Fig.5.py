#%%
import os
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import pearsonr
from Global_variables import PATH
from IPython.display import display
from Global_variables import creat_file
from matplotlib.colorbar import ColorbarBase
from matplotlib.colors import LinearSegmentedColormap, Normalize
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 5



def Plot_of_PCA():
    def subpic(width=6.69, height=1.5):
        def set_aspect(w, x=width, y=height):
            h = (x * w) / y
            return h
        fig = plt.figure(figsize=[width, height], dpi=600)
        w = 0.164
        h = set_aspect(w)
        left = 0.04
        sw = 0.032
        down = 0.15
        ax1 = plt.axes([left,            down, w, h], facecolor='whitesmoke')
        ax2 = plt.axes([left + 1*(w+sw), down, w, h], facecolor='whitesmoke')
        ax3 = plt.axes([left + 2*(w+sw), down, w, h], facecolor='whitesmoke')
        ax4 = plt.axes([left + 3*(w+sw), down, w, h], facecolor='whitesmoke')
        ax5 = plt.axes([left + 4*(w+sw), down, w, h], facecolor='whitesmoke')
        return ax1, ax2, ax3, ax4, ax5, fig
    def Note(region,ax):
        size = 4
        if region==1:
            ax.text( 0.122, 0.400, 'SOC',ha='center', va='center', color='black', size=size)
            ax.text( 0.070, 0.450,  'AN',ha='center', va='center', color='black', size=size)
            ax.text( 0.033,-0.046,  'CN',ha='center', va='center', color='black', size=size)
            ax.text(-0.085,-0.342,  'pH',ha='center', va='center', color='black', size=size)
            ax.text(-0.098,-0.198,  'BD',ha='center', va='center', color='black', size=size)
            ax.text( 0.228,-0.164,  'LL',ha='center', va='center', color='black', size=size)
            ax.text( 0.237,-0.097, 'DUL',ha='center', va='center', color='black', size=size)
            ax.text(-0.220, 0.038,  'KS',ha='center', va='center', color='black', size=size)
            ax.text( 0.213,-0.218,'Clay',ha='center', va='center', color='black', size=size)
            ax.text(-0.227, 0.109,'Sand',ha='center', va='center', color='black', size=size)
            ax.set_xlim([-0.4,0.4])
            ax.set_ylim([-0.43,0.48])
        elif region==2:
            ax.text( 0.140,-0.320, 'SOC',ha='center', va='center', color='black', size=size)
            ax.text( 0.080,-0.280,  'AN',ha='center', va='center', color='black', size=size)
            ax.text( 0.131,-0.238,  'CN',ha='center', va='center', color='black', size=size)
            ax.text(-0.092, 0.422,  'pH',ha='center', va='center', color='black', size=size)
            ax.text( 0.043,-0.216,  'BD',ha='center', va='center', color='black', size=size)
            ax.text( 0.220, 0.050,  'LL',ha='center', va='center', color='black', size=size)
            ax.text( 0.216, 0.171, 'DUL',ha='center', va='center', color='black', size=size)
            ax.text(-0.203,-0.163,  'KS',ha='center', va='center', color='black', size=size)
            ax.text( 0.217, 0.087,'Clay',ha='center', va='center', color='black', size=size)
            ax.text(-0.188,-0.282,'Sand',ha='center', va='center', color='black', size=size)
            ax.set_xlim([-0.45,0.55])
            ax.set_ylim([-0.5,0.5])
        elif region==3:
            ax.text( 0.071, 0.410, 'SOC',ha='center', va='center', color='black', size=size)
            ax.text( 0.090, 0.380,  'AN',ha='center', va='center', color='black', size=size)
            ax.text(-0.005, 0.367,  'CN',ha='center', va='center', color='black', size=size)
            ax.text(-0.099,-0.297,  'pH',ha='center', va='center', color='black', size=size)
            ax.text( 0.090, 0.231,  'BD',ha='center', va='center', color='black', size=size)
            ax.text( 0.236,-0.06,  'LL',ha='center', va='center', color='black', size=size)
            ax.text( 0.238,-0.140, 'DUL',ha='center', va='center', color='black', size=size)
            ax.text(-0.221, 0.061,  'KS',ha='center', va='center', color='black', size=size)
            ax.text( 0.260,-0.100,'Clay',ha='center', va='center', color='black', size=size)
            ax.text(-0.221, 0.167,'Sand',ha='center', va='center', color='black', size=size)
            ax.set_xlim([-0.35,0.35])
            ax.set_ylim([-0.4,0.45])
        elif region==4:
            ax.text( 0.140, 0.367, 'SOC',ha='center', va='center', color='black', size=size)
            ax.text( 0.142, 0.316,  'AN',ha='center', va='center', color='black', size=size)
            ax.text( 0.044, 0.334,  'CN',ha='center', va='center', color='black', size=size)
            ax.text(-0.130,-0.261,  'pH',ha='center', va='center', color='black', size=size)
            ax.text(-0.145,-0.315,  'BD',ha='center', va='center', color='black', size=size)
            ax.text( 0.160,-0.159,  'LL',ha='center', va='center', color='black', size=size)
            ax.text( 0.210,-0.164, 'DUL',ha='center', va='center', color='black', size=size)
            ax.text(-0.156, 0.294,  'KS',ha='center', va='center', color='black', size=size)
            ax.text( 0.200,-0.120,'Clay',ha='center', va='center', color='black', size=size)
            ax.text(-0.182, 0.269,'Sand',ha='center', va='center', color='black', size=size)
            ax.set_xlim([-0.3,0.3])
            ax.set_ylim([-0.45,0.45])
        elif region==5:
            ax.text( 0.110, 0.450, 'SOC',ha='center', va='center', color='black', size=size)
            ax.text( 0.039, 0.410,  'AN',ha='center', va='center', color='black', size=size)
            ax.text( 0.070, 0.360,  'CN',ha='center', va='center', color='black', size=size)
            ax.text(-0.128,-0.044,  'pH',ha='center', va='center', color='black', size=size)
            ax.text(-0.076,-0.275,  'BD',ha='center', va='center', color='black', size=size)
            ax.text( 0.232,-0.118,  'LL',ha='center', va='center', color='black', size=size)
            ax.text( 0.235,-0.080, 'DUL',ha='center', va='center', color='black', size=size)
            ax.text(-0.205, 0.157,  'KS',ha='center', va='center', color='black', size=size)
            ax.text( 0.227,-0.160,'Clay',ha='center', va='center', color='black', size=size)
            ax.text(-0.206, 0.121,'Sand',ha='center', va='center', color='black', size=size)
            ax.set_xlim([-0.3,0.4])
            ax.set_ylim([-0.4,0.5])
    def plot(region,ax):
        colors = {'SOC':'#FD8D3C','AN':'#FD8D3C','CN':'#FD8D3C','pH':'#FD8D3C','BD':'#FD8D3C',
                  'LL':'#3288BD','DUL':'#3288BD','KS':'#3288BD','Sand':'#3288BD','Clay':'#3288BD'}
        data = pd.read_csv(PATH+f'\\4_Chapter4_Driving\\1_PCA\\Region{region}_loading.csv',header=0)
        var = data['Var'].values
        data.index = var
        for i in var:
            color = colors[i]
            ax.quiver([0],[0],[data.loc[i,'SWI']],[data.loc[i,'SNI']],angles='xy', scale_units='xy', scale=1, color=color)
        Note(r,ax)
        text1 = f"PC1: {data['PCA1_explain'].values[0]*100:.1f}%"
        text2 = f"PC2: {data['PCA2_explain'].values[0]*100:.1f}%"
        text3 = f"Total PC: {data['PCA1_explain'].values[0]*100+data['PCA2_explain'].values[0]*100:.1f}%"
        ax.text(0.98,0.17,text1,ha='right',va='center',color='black',size=5,transform=ax.transAxes)
        ax.text(0.98,0.1,text2,ha='right',va='center',color='black',size=5,transform=ax.transAxes)
        ax.text(0.98,0.03,text3,ha='right', va='center', color='black', size=5,transform=ax.transAxes)
        ax.spines['top'].set_linewidth(0.5)
        ax.spines['right'].set_linewidth(0.5)
        ax.spines['left'].set_linewidth(0.5)
        ax.spines['bottom'].set_linewidth(0.5)
        ax.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
        ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
        ax.tick_params(axis='x', length=2, width=0.5, pad=1, direction='out')
        ax.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
        ax.set_xlabel('PC1', size=6, labelpad=2)
        if r == 1:
            ax.set_ylabel('PC2', size=6, labelpad=1)

    ax1,ax2,ax3,ax4,ax5,fig = subpic()
    for r in [1,2,3,4,5]:
        plot(r, eval(f'ax{r}'))
    creat_file(PATH + f'\\Figures\\Fig.5')
    plt.savefig(PATH+'\\Figures\\Fig.5\\PCA.jpg', dpi=700)
    os.startfile(PATH+'\\Figures\\Fig.5\\PCA.jpg')
    plt.close('all')
def Plot_of_heatmap():
    def subpic(width, height):
        fig = plt.figure(figsize=[width, height], dpi=600)
        left = 0.13
        down = 0.08
        w = 0.85
        h1 = 0.36
        sh1 = 0.03
        h2 = 0.02
        sh2 = 0.075
        ax = plt.axes([left, down+h2+sh2+h1+sh1, w, h1], facecolor='whitesmoke')
        bx = plt.axes([left, down+h2+sh2,        w, h1], facecolor='whitesmoke')
        cx = plt.axes([left, down,               w, h2], facecolor='whitesmoke')
        return ax, bx, cx, fig
    def get_dataframe(var):
        indexs = [f'{s}_{v}' for s in ['hist','ssp245','ssp585'] for v in ['ed','md']]
        df   = pd.DataFrame(index=indexs,columns=[1,2,3,4,5])
        df_p = pd.DataFrame(index=indexs,columns=[1,2,3,4,5])
        for region in [1,2,3,4,5]:
            data = pd.read_csv(PATH + f'\\4_Chapter4_Driving\\1_PCA\\Region{region}.csv',header=0)
            for scenario in ['hist','ssp245','ssp585']:
                for v in ['ed','md']:
                    name1 = {'hist':'SSP585_hist','ssp245':'SSP245_futu','ssp585':'SSP585_futu'}[scenario]
                    name2 = {'ed':'ed','md':'md','drt':'drt'}[v]
                    name = f'{name1}_{name2}'
                    corr, p = pearsonr(data[name], data[var])
                    df.loc[f'{scenario}_{v}',region] = corr
                    df_p.loc[f'{scenario}_{v}', region] = p
        for v in df.columns:
            df[v] = pd.to_numeric(df[v], errors='coerce')
        for r in df_p.columns:
            for i in df_p.index:
                if df_p.loc[i,r] < 0.05:
                    df_p.loc[i,r] = '*'
                else:
                    df_p.loc[i, r] = 'ns'
        return df,df_p
    def norm_cmap():
        color = ["#4D619E","#777EB4","#E2D1B5","#EED7AB","#FADDA1","#FFDC84","#FDC86B","#B08600","#967200","#7A5D00","#7A5D00"]
        tmd = 50
        alpha_int = int(round((tmd/100) * 255))
        alpha_hex = f"{alpha_int:02X}"
        color = [c + alpha_hex for c in color]
        cmap = LinearSegmentedColormap.from_list("Fangzheng",[(i/10,color[i]) for i in range(0,11)])
        return cmap
    def heatmap(df1,df2,ax,if_xtick=True):
        cmap = norm_cmap()
        annot = False
        ax = sns.heatmap(df1,ax=ax,cmap=cmap,vmin=0,vmax=0.6,cbar=False, annot=annot,annot_kws={"size": 6,"color": "gray"})
        indexs = df2.index.values
        columns = df2.columns.values
        for x in range(0,columns.shape[0]):
            for y in range(0,indexs.shape[0]):
                text = df2.loc[indexs[y],columns[x]]
                ax.text(x+0.5,y+0.5,text,size=6,ha='center',va='center',color='black')
        ax.plot((2,2),(0,5),'-',linewidth=0.5,color='black')
        ax.plot((4,4),(0,5),'-',linewidth=0.5,color='black')
        if if_xtick is False:
            ax.text(1,-0.5,'History',size=7,fontweight='bold',ha='center',va='center',color='black')
            ax.text(3,-0.5,'SSP245',size=7,fontweight='bold',ha='center',va='center',color='black')
            ax.text(5,-0.5,'SSP585',size=7,fontweight='bold',ha='center',va='center',color='black')
            ax.text(-0.14,0.5,'SWI',size=7,fontweight='bold',ha='left',va='center',rotation=90,transform=ax.transAxes)
        else:
            ax.text(-0.14,0.5,'SNI',size=7,fontweight='bold',ha='left',va='center',rotation=90,transform=ax.transAxes)
        for d in ['top','right','left','bottom']:
            ax.spines[d].set_visible(True)
            ax.spines[d].set_linewidth(0.5)
        ax.tick_params(axis='y', pad=1, width=0.5, length=2)
        ax.tick_params(axis='x', pad=1, width=0.5, length=2)
        ax.set_xlim([0,6])
        ax.set_ylim([5,0])
        if if_xtick is True:
            ax.set_xticks([0.5,1.5,2.5,3.5,4.5,5.5])
            ax.set_xticklabels(labels=[f'{v}' for s in ['History','SSP245','SSP585'] for v in ['ED', 'MD']], size=6,rotation=0)
        else:
            ax.set_xticklabels(labels=[], size=5, rotation=0)
        ax.set_yticks([0.5,1.5,2.5,3.5,4.5])
        ax.set_yticklabels(labels=['NEC','NWC','NCP','SWC','SEC'], size=6, rotation=0)
    def legend(ax):
        cmap = norm_cmap()
        norm = Normalize(vmin=0, vmax=0.6)
        cbar = ColorbarBase(ax, cmap=cmap, norm=norm, orientation='horizontal')
        cbar.outline.set_linewidth(0.3)
        cbar.ax.tick_params(axis='x', length=2, width=0.3, pad=1, direction='out')
        cbar.ax.tick_params(axis='y', length=2, width=0.3, pad=1, direction='out')
        ax.set_yticks([])
        ax.set_xlim([0,0.6])
        ax.set_xticks([0.1,0.2,0.3,0.4,0.5])
        ax.set_xticklabels([0.1,0.2,0.3,0.4,0.5],size=6,rotation=0)
        ax.text(0.5,-2.5, 'Pearson correlation coefficient', size=6, ha='center', va='top', rotation=0,transform=ax.transAxes)

    ax, bx, cx, fig = subpic(width=2.87, height=2.36)
    w, w_p = get_dataframe('SWI')
    n, n_p = get_dataframe('SNI')
    w, w_p, n, n_p = w.T, w_p.T, n.T, n_p.T
    display(w)
    display(n)
    heatmap(w, w_p, ax, if_xtick=False)
    heatmap(n, n_p, bx, if_xtick=True)
    legend(cx)
    plt.savefig(PATH + '\\Figures\\Fig.5\\Corr.jpg', dpi=1200)
    os.startfile(PATH+'\\Figures\\Fig.5\\Corr.jpg')
    plt.close('all')



# +++++++++++ Fig.5 +++++++++++
if __name__ == '__main__':
    Plot_of_PCA()
if __name__ == '__main__':
    Plot_of_heatmap()