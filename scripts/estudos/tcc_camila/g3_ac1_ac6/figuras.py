"""Figuras estáticas e tabelas subjacentes depois das reconciliações fechadas."""
import argparse
import csv
from collections import Counter
from pathlib import Path
from transformar_para_publicacao import read, write
FAMILIAS=['AC1','AC2','AC3','AC4','AC5','AC6']
def save(path, rows):
    rows=list(rows)
    write(path, rows[0], rows)
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import MaxNLocator,FuncFormatter
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
AREAS=['Norte','Central','Metropolitana','Sul']
NAMES=['Cardiologia intervencionista','Angioplastia coronariana','Revascularização miocárdica','Implante de marcapasso permanente¹','Cirurgia arterial aberta selecionada¹','Procedimentos vasculares endovasculares¹']
NOTE='Fonte: SIH/SUS (RD) e SIGTAP mensais, 2014–2024. AIHs principais por procedimento realizado. AC2 integra AC1. AC4–AC6 seguem as listas de códigos.'
BLUE='#165a75'; ORANGE='#ae4d24';INK='#162d3a'
def thousands(x,p=None):return f'{x:,.0f}'.replace(',','.')
def bsave(fig,name):
    for ext in ['png','svg']:
        opt={'metadata':{'Date':None}} if ext=='svg' else {}
        fig.savefig(PROD/(name+'.'+ext),dpi=165,bbox_inches='tight',pad_inches=.22,**opt)
    plt.close(fig)
def main():
    global PROD
    parser=argparse.ArgumentParser()
    parser.add_argument('produtos',type=Path)
    PROD=parser.parse_args().produtos
    plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'obs-g3-20261201','font.family':'DejaVu Sans','font.size':10,'axes.labelcolor':INK,'text.color':INK,'axes.edgecolor':'#c3d1d5','axes.spines.top':False,'axes.spines.right':False,'xtick.color':INK,'ytick.color':INK})
    annual=[r for r in read(PROD/'AC-T01_serie_estadual.csv') if r['familia'] in FAMILIAS];assert len(annual)==66
    fig,axes=plt.subplots(2,3,figsize=(13,7.7));fig.subplots_adjust(left=.075,right=.985,top=.81,bottom=.16,hspace=.45,wspace=.28)
    fig.text(.075,.95,'AIHs por residência e local de atendimento',size=20,weight='bold');fig.text(.075,.9,'Espírito Santo, competências de 2014 a 2024  •  Escala vertical própria de cada família',size=11)
    for ax,f,label in zip(axes.flat,FAMILIAS,NAMES):
        rr=sorted((r for r in annual if r['familia']==f),key=lambda r:r['ano_processamento']);years=[int(r['ano_processamento']) for r in rr]
        ax.plot(years,[int(r['residentes_es']) for r in rr],color=BLUE,lw=2.3,marker='o',ms=3.2,label='Residentes do ES, em qualquer UF')
        ax.plot(years,[int(r['atendidas_es']) for r in rr],color=ORANGE,lw=1.9,ls='--',marker='s',ms=3,markerfacecolor='white',label='Atendidas no ES, de qualquer origem')
        ax.set_title(f+' · '+label,loc='left',weight='bold',fontsize=8.8);ax.set_ylim(bottom=0);ax.set_xticks([2014,2017,2020,2024]);ax.yaxis.set_major_locator(MaxNLocator(4,integer=True));ax.yaxis.set_major_formatter(FuncFormatter(thousands));ax.grid(axis='y',alpha=.2)
    fig.legend(*axes.flat[0].get_legend_handles_labels(),loc='lower left',bbox_to_anchor=(.067,.055),ncol=2,frameon=False)
    fig.text(.075,.045,NOTE,fontsize=8);fig.text(.075,.018,'¹ AC4 a AC6 usam listas homologadas de procedimentos selecionados.',fontsize=8)
    bsave(fig,'AC-F01_evolucao');save(PROD/'AC-F01_dados.csv',({k:r[k] for k in ['ano_processamento','familia','residentes_es','atendidas_es']} for r in annual))
    fig,axes=plt.subplots(1,2,figsize=(12.7,6.5));fig.subplots_adjust(left=.30,right=.98,top=.79,bottom=.17,wspace=.12)
    fig.text(.055,.95,'Participação das Regiões de Saúde em cada família',size=19,weight='bold')
    fig.text(.055,.895,'Espírito Santo, 2014–2024  •  Percentual das AIHs de cada perspectiva no período completo',size=11)
    cm=LinearSegmentedColormap.from_list('azul',['#f2f8f8','#bddcde','#56969d','#12475d']); out=[];longs=read(PROD/'AC-T04_retencao_evasao_atracao.csv')
    for ax,k,total,title in zip(axes,['atendidas','residentes'],['atendidas_es','residentes_es'],['Local do atendimento','Residência']):
        M=np.zeros((6,4))
        for i,f in enumerate(FAMILIAS):
            n=sum(int(r[total]) for r in annual if r['familia']==f)
            for j,rn in enumerate(AREAS):
                count=sum(int(r[k]) for r in longs if r['familia']==f and r['regiao']==rn);M[i,j]=100*count/n if n else np.nan
                out.append(dict(familia=f,perspectiva=k,regiao=rn,aih=count,denominador=n,pct=round(M[i,j],6)))
        ax.pcolormesh(np.arange(5)-.5,np.arange(7)-.5,M,vmin=0,vmax=100,cmap=cm);ax.invert_yaxis();ax.set_title(title,weight='bold',pad=10)
        ax.set_xticks(range(4),['Norte','Central','Metrop.','Sul']);ax.set_yticks(range(6),[f+'  '+name.rstrip('¹') for f,name in zip(FAMILIAS,NAMES)] if k=='atendidas' else ['']*6)
        for i in range(6):
            for j in range(4):ax.text(j,i,(f'{M[i,j]:.1f}%'.replace('.',',')) if np.isfinite(M[i,j]) else '—',ha='center',va='center',color='white' if M[i,j]>62 else INK,fontsize=10)
        ax.tick_params(length=0);ax.spines[:].set_visible(False)
    fig.text(.055,.085,NOTE,fontsize=8);fig.text(.055,.05,'PDR/ES 2024 fixo. Cada denominador estadual inclui eventuais registros do ES sem região identificada. Percentuais arredondados.',fontsize=8)
    bsave(fig,'AC-F02_distribuicao_territorial');save(PROD/'AC-F02_dados.csv',out)
    pairs=read(PROD/'AC-BASE-03_OD_regional_anual.csv');zones=['Norte','Central','Metropolitana','Sul','Outra UF','ES sem região']
    colors=['#15546b','#4598a1','#e29255','#b75c3c','#735481','#b9c3c4'];out=[];fig,ax=plt.subplots(figsize=(12.4,6.1));fig.subplots_adjust(left=.35,right=.88,bottom=.25,top=.8)
    fig.text(.06,.94,'Onde foram atendidos os residentes da Região Norte',size=19,weight='bold');fig.text(.06,.884,'Distribuição das AIHs por destino, 2014–2024  •  Percentual do total de residentes Norte de cada família',size=10.5)
    for i,(f,label) in enumerate(zip(FAMILIAS,NAMES)):
        ctr=Counter()
        for r in pairs:
            if r['familia']!=f or r['regiao_res']!='Norte':continue
            d=r['regiao_at'];z='Outra UF' if d.startswith('UF_') or d=='Outra UF' else 'ES sem região' if d=='ES_SEM_REGIAO' else d
            assert z in zones;ctr[z]+=int(r['aih'])
        n=sum(ctr.values());left=0
        for z,color in zip(zones,colors):
            pc=100*ctr[z]/n if n else 0
            ax.barh(i,pc,left=left,color=color,height=.58,label=z if i==0 else None)
            if pc>=10:ax.text(left+pc/2,i,f'{pc:.0f}%',ha='center',va='center',color='white' if z in ['Norte','Sul','Outra UF'] else '#102c35',weight='bold',fontsize=9)
            left+=pc;out.append(dict(familia=f,destino=z,aih=ctr[z],den_residentes_norte=n,pct=round(pc,6) if n else ''))
        ax.text(101.5,i,'n = '+thousands(n),va='center',fontsize=9,clip_on=False)
    ax.set_xlim(0,100)
    ax.set_yticks(range(6),[f+'  '+n.rstrip('¹') for f,n in zip(FAMILIAS,NAMES)]);ax.invert_yaxis();ax.set_xticks([0,25,50,75,100],['0%','25%','50%','75%','100%']);ax.tick_params(length=0);ax.spines[:].set_visible(False)
    handles,labels=ax.get_legend_handles_labels();fig.legend(handles,labels,loc='lower left',bbox_to_anchor=(.056,.092),ncol=6,frameon=False,fontsize=9)
    fig.text(.06,.065,NOTE,fontsize=8);fig.text(.06,.028,'Outra UF reúne atendimentos interestaduais. A tabela AC-T05 distingue saídas para outra UF e destinos inter-regionais.',fontsize=8)
    bsave(fig,'AC-F03_fluxos_Norte');save(PROD/'AC-F03_dados.csv',out)
if __name__=='__main__':main()