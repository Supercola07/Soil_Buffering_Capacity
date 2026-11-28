#%%
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
import matplotlib.colors as mcolors
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6


def subpic1(width, height):
    fig = plt.figure(figsize=[width, height], dpi=600)
    w = 0.164
    h = 0.215
    left = 0.05
    sw = 0.03
    down = 0.05
    sh = 0.015
    fc = 'whitesmoke'
    ax1 = plt.axes([left,            down+3*(h+sh), w, h], facecolor=fc)
    ax2 = plt.axes([left + 1*(w+sw), down+3*(h+sh), w, h], facecolor=fc)
    ax3 = plt.axes([left + 2*(w+sw), down+3*(h+sh), w, h], facecolor=fc)
    ax4 = plt.axes([left + 3*(w+sw), down+3*(h+sh), w, h], facecolor=fc)
    ax5 = plt.axes([left + 4*(w+sw), down+3*(h+sh), w, h], facecolor=fc)
    bx1 = plt.axes([left,            down+2*(h+sh), w, h], facecolor=fc)
    bx2 = plt.axes([left + 1*(w+sw), down+2*(h+sh), w, h], facecolor=fc)
    bx3 = plt.axes([left + 2*(w+sw), down+2*(h+sh), w, h], facecolor=fc)
    bx4 = plt.axes([left + 3*(w+sw), down+2*(h+sh), w, h], facecolor=fc)
    bx5 = plt.axes([left + 4*(w+sw), down+2*(h+sh), w, h], facecolor=fc)
    cx1 = plt.axes([left,            down+h+sh, w, h], facecolor=fc)
    cx2 = plt.axes([left + 1*(w+sw), down+h+sh, w, h], facecolor=fc)
    cx3 = plt.axes([left + 2*(w+sw), down+h+sh, w, h], facecolor=fc)
    cx4 = plt.axes([left + 3*(w+sw), down+h+sh, w, h], facecolor=fc)
    cx5 = plt.axes([left + 4*(w+sw), down+h+sh, w, h], facecolor=fc)
    dx1 = plt.axes([left,            down, w, h], facecolor=fc)
    dx2 = plt.axes([left + 1*(w+sw), down, w, h], facecolor=fc)
    dx3 = plt.axes([left + 2*(w+sw), down, w, h], facecolor=fc)
    dx4 = plt.axes([left + 3*(w+sw), down, w, h], facecolor=fc)
    dx5 = plt.axes([left + 4*(w+sw), down, w, h], facecolor=fc)
    l = {}
    for region in [1,2,3,4,5]:
        for i in [0,1,2,3]:
            var = ['maxt','mint','rain','radn'][i]
            text = ['ax','bx','cx','dx'][i]
            l[f'Region{region}_{var}'] = eval(f'{text}{region}')
    return l
def Plot_time(var,region,ax):
    for t in [0,1]:
        ssp = [245,585][t]
        data = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\4_Time\\SSP{ssp}\\Region{region}_{var}.csv',header=0)
        data.index = data['year'].values
        data = data[(data['year']>=1976)&(data['year']<=2065)]
        x = data['year'].values
        y0 =      data['mean'].values
        y =       data['sliding_mean'].values
        y_lower = data['sliding_c3_lower'].values
        y_upper = data['sliding_c3_upper'].values
        c1 = ['#3DA199','#FBD385'][t]
        c2 = ['#DBEFED','#FDF1CE'][t]
        ax.fill_between(x, y_lower, y_upper, color=c2,edgecolor='none',alpha=0.6)
        ax.plot(x, y0, '-', color=c1, linewidth=0.1)
        ax.plot(x, y, '-', color=c1, linewidth=0.8)
def Plot_time_opt(var, region, ax):
    def legend(ax,y,h,x1,x2,c1,c2,text):
        linewidth = 0.5
        s = 0.1
        ax.fill_between((x1+s*(x2-x1),x2-s*(x2-x1)), (y-1*h,y-1*h), (y+1*h,y+1*h), color=c2, edgecolor='none', alpha=1)
        ax.plot((x1,x2), (y,y), '-', color=c1, linewidth=linewidth)
        text_s = 0.1
        ax.text(x2+text_s*(x2-x1), y, text, size=6, ha='left', va='center', rotation=0)

    lw = 0.6
    ax.set_xlim([1974, 2067])
    ax.set_xticks([1976,1995,2015,2025,2045,2065])
    if var == 'radn':
        ax.set_xticklabels(labels=[1976, 1995, 2015, 2025, 2045, 2065], rotation=45)
    else:
        ax.set_xticklabels(labels=[], rotation=0)
    ylim = {'maxt':[24,37],'mint':[12,28],'rain':[250,850],'radn':[13.5,21]}[var]
    ytick = {'maxt':[25,27,29,31,33,35,37],
             'mint':[14,16,18,20,22,24,26],
             'rain':[300,400,500,600,700,800],
             'radn':[14,15,16,17,18,19,20,21]}[var]
    ax.set_ylim(ylim)
    ax.set_yticks(ytick)
    ax.set_yticklabels(labels=ytick, rotation=0)
    ax.spines['top'].set_linewidth(lw)
    ax.spines['right'].set_linewidth(lw)
    ax.spines['left'].set_linewidth(lw)
    ax.spines['bottom'].set_linewidth(lw)
    ax.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
    ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax.tick_params(axis='x', length=3, width=lw, pad=-1, direction='out')
    ax.tick_params(axis='y', length=2, width=lw, pad=1, direction='out')
    if region == 1:
        text = {'maxt':'GMaxT (℃)','mint':'GMinT (℃)','rain':'GMP (mm)','radn':r'GMR (MJ $\mathregular{m^{-2}}$ $\mathregular{day^{-1}}$)'}[var]
        ax.text(-0.18,0.5,text,size=7,va='center',ha='right',rotation=90,fontweight='bold',transform=ax.transAxes)
    else:pass
    if var == 'maxt':
        text = {1:'NEC',2:'NWC',3:'NCP',4:'SWC',5:'SEC'}[region]
        ax.text(0.5,1.1,text,size=8,va='center',ha='center',rotation=0,fontweight='bold',transform=ax.transAxes)
    else:pass
    if region == 1 and var == 'maxt':
        y_top = 35
        delta = 1.3
        h = 0.3
        legend(ax,y_top-1*delta,h,1980, 1995,'#3DA199','#DBEFED','SSP245')
        legend(ax,y_top-2*delta,h,1980, 1995,'#FBD385','#FDF1CE','SSP585')
    else:pass
def subpic2(width, height):
    fig = plt.figure(figsize=[width, height], dpi=600)
    w = 0.164
    h = 0.215
    left = 0.05
    sw = 0.03
    down = 0.08
    sh = 0.005
    fc = None
    ax1 = plt.axes([left,            down+3*(h+sh), w, h], facecolor=fc)
    ax2 = plt.axes([left + 1*(w+sw), down+3*(h+sh), w, h], facecolor=fc)
    ax3 = plt.axes([left + 2*(w+sw), down+3*(h+sh), w, h], facecolor=fc)
    ax4 = plt.axes([left + 3*(w+sw), down+3*(h+sh), w, h], facecolor=fc)
    ax5 = plt.axes([left + 4*(w+sw), down+3*(h+sh), w, h], facecolor=fc)
    bx1 = plt.axes([left,            down+2*(h+sh), w, h], facecolor=fc)
    bx2 = plt.axes([left + 1*(w+sw), down+2*(h+sh), w, h], facecolor=fc)
    bx3 = plt.axes([left + 2*(w+sw), down+2*(h+sh), w, h], facecolor=fc)
    bx4 = plt.axes([left + 3*(w+sw), down+2*(h+sh), w, h], facecolor=fc)
    bx5 = plt.axes([left + 4*(w+sw), down+2*(h+sh), w, h], facecolor=fc)
    cx1 = plt.axes([left,            down+h+sh, w, h], facecolor=fc)
    cx2 = plt.axes([left + 1*(w+sw), down+h+sh, w, h], facecolor=fc)
    cx3 = plt.axes([left + 2*(w+sw), down+h+sh, w, h], facecolor=fc)
    cx4 = plt.axes([left + 3*(w+sw), down+h+sh, w, h], facecolor=fc)
    cx5 = plt.axes([left + 4*(w+sw), down+h+sh, w, h], facecolor=fc)
    dx1 = plt.axes([left,            down, w, h], facecolor=fc)
    dx2 = plt.axes([left + 1*(w+sw), down, w, h], facecolor=fc)
    dx3 = plt.axes([left + 2*(w+sw), down, w, h], facecolor=fc)
    dx4 = plt.axes([left + 3*(w+sw), down, w, h], facecolor=fc)
    dx5 = plt.axes([left + 4*(w+sw), down, w, h], facecolor=fc)
    l = {}
    for region in [1,2,3,4,5]:
        for i in [0,1,2,3]:
            var = ['maxt','mint','rain','radn'][i]
            text = ['ax','bx','cx','dx'][i]
            l[f'Region{region}_{var}'] = eval(f'{text}{region}')
    return l
def Plot_histogram_lim(var, region, ax):
    lw = 0.6
    ax.set_xlim([0.5, 9.5])
    ax.set_xticks([])
    ylim = {'maxt':[20,36],'mint':[8,28],'rain':[0,1000],'radn':[10,21.5]}[var]
    ytick = {'maxt':[23,25,27,29,31,33,35],
             'mint':[12,14,16,18,20,22,24,26],
             'rain':[100,200,300,400,500,600,700,800,900],
             'radn':[12,13,14,15,16,17,18,19,20,21]}[var]
    ax.set_ylim(ylim)
    ax.set_yticks(ytick)
    ax.set_yticklabels(labels=ytick, size=6, rotation=0)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_visible(False)
    ax.spines['left'].set_linewidth(lw)
    ax.spines['left'].set_bounds(ytick[0], ytick[-1])
    ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax.tick_params(axis='y', length=2, width=lw, pad=1, direction='out')
    if region == 1:
        text = {'maxt':'GMaxT (℃)','mint':'GMinT (℃)','rain':'GMP (mm)','radn':r'GMR (MJ $\mathregular{m^{-2}}$ $\mathregular{day^{-1}}$)'}[var]
        ax.text(-0.18,0.5,text,size=7,va='center',ha='right',rotation=90,fontweight='bold',transform=ax.transAxes)
    else:pass
    if var == 'maxt':
        text = {1:'NEC',2:'NWC',3:'NCP',4:'SWC',5:'SEC'}[region]
        ax.text(0.5,1.1,text,size=8,va='center',ha='center',rotation=0,fontweight='bold',transform=ax.transAxes)
    else:pass
    return ylim
def Plot_histogram(var, region, ylim, ax):
    def get_data(var,period,region,drought_scenario):
        if period=='hist':
            ssp245 = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\SSP245\\{var}.csv',header=0)
            ssp585 = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\SSP585\\{var}.csv',header=0)
            df = (ssp245+ssp585)/2
            df = df[df['Region']==region]
            col = f'hist_{drought_scenario}'
            values = df[col].values
        else:
            df = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\SSP{period}\\{var}.csv',header=0)
            df = df[df['Region']==region]
            col = f'futu_{drought_scenario}'
            values = df[col].values
        values = values[~np.isnan(values)] 
        return values
    def plot_gradient_bar(ax, x, ymin, ymax, color, width):
        def gradient_color(color, n):
            base_color = mcolors.to_rgba(color)
            colors = []
            for i in range(n):
                alpha = i / n
                colors.append((*base_color[:3], alpha))
            return colors
        n = 50
        colors = gradient_color(color, n)
        y = ymin
        for j in range(0,len(colors)):
            ax.bar(x, width=width, bottom=y, height=(ymax-ymin)/n,color=colors[j], edgecolor='none')
            y = y+(ymax-ymin)/n
    def x_tick(ax,ylim):
        def tick_lenth(var,k,ylim):
            lenth = float(ylim[1]) - float(ylim[0])
            ticklenth = k*lenth
            return ticklenth

        linewidth = 0.6
        k = 0.05
        lenth = tick_lenth(var,k,ylim)
        ax.set_ylim(ylim[0]-lenth,ylim[1])
        y_base = ylim[0]
        for i in [1,2,3]:
            tick = [[1,2,3],[4,5,6],[7,8,9]][i-1]
            ax.plot([tick[0], tick[-1]],[y_base,       y_base], '-', color='black', linewidth=linewidth)
            ax.plot([tick[0], tick[0]], [y_base-lenth, y_base], '-', color='black', linewidth=linewidth)
            ax.plot([tick[1], tick[1]], [y_base-lenth, y_base], '-', color='black', linewidth=linewidth)
            ax.plot([tick[2], tick[2]], [y_base-lenth, y_base], '-', color='black', linewidth=linewidth)
        if var == 'radn':
            size = 6
            text = ['Drought', 'Non-drought', 'Average']
            text = text + text + text
            for i in range(0, 9):
                ax.text(i+1.5,ylim[0]-lenth, text[i],size=size,ha='right',va='top',rotation=45)
            ax.text(2,ylim[0], 'History',size=size,ha='center',va='bottom',rotation=0)
            ax.text(5,ylim[0], 'SSP245',size=size,ha='center',va='bottom',rotation=0)
            ax.text(8,ylim[0], 'SSP585',size=size,ha='center',va='bottom',rotation=0)
        else:pass

    p = 1
    bottom = ylim[0]
    x_tick(ax, ylim)
    color = '#A7C0DE'
    for period in ['hist','245','585']:
        for ds in ['drought','no','mean']:
            values = get_data(var,period,region,ds)
            mean, std = np.nanmean(values), np.nanstd(values)
            plot_gradient_bar(ax, p, bottom, mean, color, 0.5)
            ax.errorbar([p], mean, yerr=std, fmt='o',
                        capsize=1,capthick=0.3,linewidth = 0.3,ecolor = 'black',
                        markersize = 0.5,color = 'black')
            p = p+1




# ++++++++++++ Plot Time ++++++++++++
if __name__ == '__main__':
    l = subpic1(6.69, 4)
    for var in ['maxt','mint','rain','radn']:
        for region in [1,2,3,4,5]:
            ax = l[f'Region{region}_{var}']
            Plot_time(var, region, ax)
            Plot_time_opt(var, region, ax)
    plt.savefig(PATH + f'\\Figures\\Fig.S_Climate_time.jpg', dpi=700)
    os.startfile(PATH + f'\\Figures\\Fig.S_Climate_time.jpg')
    plt.close('all')



# ++++++++++++ Plot Histogram ++++++++++++
if __name__ == '__main__':
    l = subpic2(6.69, 4)
    for var in ['maxt','mint','rain','radn']:
        for region in [1,2,3,4,5]:
            ax = l[f'Region{region}_{var}']
            ylim = Plot_histogram_lim(var, region, ax)
            Plot_histogram(var, region, ylim, ax)
    plt.savefig(PATH + f'\\Figures\\Fig.S_Climate_histogram.jpg', dpi=700)
    os.startfile(PATH + f'\\Figures\\Fig.S_Climate_histogram.jpg')
    plt.close('all')
