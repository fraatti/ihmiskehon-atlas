# From body composition to shape: which gains the fields need so that the girths of the model meet NHANES. -> mh/taulu.json
from mitta import *;from kentta import *;import sys
from reg import pred,O as RG
from scipy.optimize import lsq_linear
AGE=40.;FB,LB,=4.5,20.5;K3=(HT/1.78)**3
# Störchle 2018 table 5: mean thickness by region of 10 men, and SAT volume / skin area
SV=np.array([3.49,4.05,5.23,6.73,6.16,6.45,10.70,9.45,9.75,13.42]);SA=np.array([1.83,1.78,1.90,2.25,1.83,1.75,2.22,2.15,2.11,2.18]);TB=SV/SA
ST=dict(neck=[.50,1.20,1.51,1.19,2.09,2.45,.67,.79,3.14,1.43],front=[1.98,3.19,4.13,2.90,4.14,4.84,5.27,6.40,6.12,7.98],back=[2.66,2.03,3.56,3.20,2.84,4.04,3.86,4.54,4.99,5.91],arm=[.97,2.19,2.02,2.74,3.29,2.65,3.49,2.90,4.19,5.53],fore=[.52,.58,1.37,.63,.99,1.30,1.61,.73,2.41,1.37],butt=[7.71,8.10,7.92,12.62,10.83,12.85,16.99,17.93,11.08,14.36],thigh=[2.57,3.28,3.80,4.58,4.25,4.52,8.49,7.06,7.59,11.08])
SL={k:np.polyfit(TB,np.array(v),1) for k,v in ST.items()}
if __name__=='__main__': print('mean mm',TB.round(1));print({k:v.round(2) for k,v in SL.items()})
# visceral fat, litres at 1.78 m: NAKO mean by BMI class, BMI turned into FMI at the lean mass of the same men
import numpy as np
def vat178(F): # men 52 y
    bm=np.array([23.1,27.3,32.0,36.9,42.4]);v=np.array([2.8,5.0,7.0,8.7,9.7]);return np.interp(F,FMIB,v,left=None) if F>=FMIB[0] else max(.4,2.8+(F-FMIB[0])*(5.0-2.8)/(FMIB[1]-FMIB[0]))
_R=np.load('../data/nh.npy');_h=_R[:,3]/100;_F=_R[:,10]/1000/_h**2;_b=_R[:,4];_o=np.isfinite(_F)&np.isfinite(_b)&(_R[:,1]>0)&(_R[:,0]>40)
_q=np.polyfit(_b[_o],_F[_o],2,w=np.sqrt(_R[_o,1]));FMIB=np.polyval(_q,[23.1,27.3,32.0,36.9,42.4])
if __name__=='__main__': print('FMI at the BMI classes',FMIB.round(2),{F:round(float(vat178(F)),2) for F in(2,3,4.5,6,8,11,15)})
def vat178(F): return 2.8*(F/FMIB[0])**1.5 if F<FMIB[0] else float(np.interp(F,FMIB,[2.8,5.0,7.0,8.7,9.7]))
def musc(L): return .148*(L-LB) if L>LB else .081*(L-LB)
def sm(L): return .48*(L if L<LB else LB*(1+.6*.148*(L-LB)))     # skeletal muscle, kg/m2
