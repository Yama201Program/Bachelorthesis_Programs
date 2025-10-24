# -*- coding: utf-8 -*-
"""
Created on Thu Mar 13 15:49:32 2025

@author: erik-
"""

import matplotlib.pyplot as plt
import numpy as np
import math
from scipy import constants
from scipy import optimize
from datetime import datetime

alpha = 0.0 #initialize the Gilbert damping factor
SampleMagnetization = 0.0 #initialize the Magnetization of the sample
SampleGyroMagOverTwoPi = 0.0 #initialize the GyroMagnetic Factor divided by 2pi of the sample
InhomoBroad = 0.0 #initialize the inhomogeneous broadening of the sample

def ResFreq(H_fmr, GyroMagOverTwoPi, Magnetization):
    '''
    This function calculates the frequency at which FMR occurs in an in-plane configuration with given mu_0*H-Field, mu_0*Magnetization and gyromagnetic factor over 2pi

    Parameters
    ----------
    H_fmr           : list of floats, this is a list of mu_0*fields at which the ferromagnetic resonance occurs
    GyroMagOverTwoPi: float, this is the gyromagnetic factor of the sample divided by 2pi
    Magnetization   : float, this is mu_0*magnetization of the sample

    Returns f_fmr, the frequency at which FMR should occur for a given mu_0*magnetic field, 
    magnetic factor divided by 2pi and mu_0*magnetization
    ----------
    '''
    #this function uses the in-plane resonance condition from the userguide, a similar formula can be derived from Woltersdorfs work but will contain more terms in the squareroot
    f_fmr = GyroMagOverTwoPi*(np.sqrt(H_fmr*(H_fmr+Magnetization)))
    return f_fmr

def DampingHWHM(ResFreqDamp, Gilbert, dH_0):
    '''
    This function calculates the broadening of the linewidth (HWHM) in dependence on the frequency at which resonance occurs

    Parameters
    ----------
    ResFreqDamp :   float or list of floats, this is/are the frequencies at which resonance occurs
    Gilbert     :   float, this is the Gilbert damping constant
    dH_0        :   float, this is the inhomogeneous broadening for HWHM

    Returns mu_0*dH, the HWHM linewidth of the signal at this frequency
    ----------
    '''
    dH_Damp = (1.0/SampleGyroMagOverTwoPi)*Gilbert*ResFreqDamp + dH_0
    return dH_Damp

def DampingPP(ResFreqDamp, Gilbert, dH_0_PP):
    '''
    This function calculates the broadening of the linewidth (PP) in dependence on the frequency at which resonance occurs

    Parameters
    ----------
    ResFreqDamp :   float or list of floats, this is/are the frequencies at which resonance occurs
    Gilbert     :   float, this is the Gilbert damping constant
    dH_0_PP     :   float, this is the inhomogeneous broadening

    Returns mu_0*dH_PP, the PP linewidth of the signal at this frequency
    ----------
    '''
    dH_Damp_PP = (1.0/SampleGyroMagOverTwoPi)*(2.0/(np.sqrt(3.0)))*Gilbert*ResFreqDamp + dH_0_PP
    return dH_Damp_PP

SigCount = 0                #initiate an integer count for the number of signals
FMR_Fields = []             #initiate a list for the values of mu_0*H_FMR
InPlaneErrors = []          #initiate a list for the errors of the variables of the ResFreq fit (so mu_0*M and gamma)
FMR_FieldFit = []           #initiate a list for the fit mu_0*H_FMR of the ResFreq funtion
FMR_FreqFit = []            #initiate a list for the fit frequencies of the ResFreq funtion
FMR_LineWidths = []         #initiate a list for the line widths of the signals
PPLWData = []               #initiate a list for the peak to peak linewidths from the data
PPLWFit = []                #initiate a list for the peak to peak linewidths from the fit
DampingErrors = []          #initiate a list for the Errors of the Gilbert damping factor and the inhomogeneous broadening of the linewidths gathered from the fits
DampingPPDataErrors = []    #initiate a list for the Errors of the Gilbert damping factor and the inhomogeneous broadening of the peak to peak linewidths gathered from the data
DampingPPFitErrors = []     #initiate a list for the Errors of the Gilbert damping factor and the inhomogeneous broadening of the peak to peak linewidths gathered from the fits
DampingFreqFit = []         #initiate a list for the fit frequencies of the Damping function
DampingLineWidthFit = []    #initaite a list for the fit linewidths of the Damping function for the linewidths obtained from the fits
DampingFitPPLWData = []     #initaite a list for the fit linewidths of the Damping function for the peak to peak linewidths obtained from the data
DampingFitPPLWFit = []      #initaite a list for the fit linewidths of the Damping function for the peak to peak linewidths obtained from the fits
Freq = []                   #initiate a list for the frequncies of the data
FullDataLine = []           #initiate a list for the contents of a single line of data
FMRSignalsData = []         #initiate a list to write the results of the previous analysis into
FMRSignalsErrors = []       #initiate a list to write the errors of the results of the previous analysis into
DataSetsChecked = []        #initiate a list for the filepaths of the analysed DataSets
PPData = []                 #initiate a list for the peak to peak data
PPErrors = []               #initiate a list for the errors of the peak to peak data
Parameters_Damping = []     #initiate a list for the parameters for the damping fits
CoMa_Damping = []           # initiat a list for the covariance matrices for the damping fits
SID = ''                    #initiate a String for the name of the sample
PlotSaveFolder = ''         #initiate a String for the filepath where the graphs are to be saved if they are to be saved
Text = ''                   #initiate a String for the text that holds the gathered information about the relevant sample
TextX = 0.0                 #initiate a float for the X-coordinate of the text next to the plots
TextY = 0.0                 #initiate a float for the Y-coordinate of the text next to the plots

SaveText = ''       #ask the user wether they wants to save the plots
while (SaveText != 'n') and (SaveText != 'y'):
    SaveText = (str(input('Do you want to save the plots of this analysis?\n(If yes, then enter ´y´, if no, then enter ´n´):\n'))).lower()

if (SaveText == 'y'):       #if theys want to save the plots, then ask for a place to save them in
    PlotSaveFolder = str(input('Please enter the filepath of the file where you want to save the plots:\n'))

DataFileName = input('Please write down/copypaste the path that holds the dataset' + '.\nOr if the dataset and this Pythonprogram are in the same folder then please write down/copypaste the name of the file that contains the data set:\n')
DataFile = open(DataFileName)
DataSets = []           #copying the content of the datafile line by line
for a in DataFile:
    DataSets.append(a)
DataFile.close()

SID = DataSets[0].split()[0] + '_from_' + DataSets[0].split()[1]

for b in range(2, len(DataSets)):
    FullDataLine = DataSets[b].split('|')
    if b == 2:
        SigCount = (len(FullDataLine[1].split(';')) - 1)//4
        for k in range(0, SigCount):
            FMR_LineWidths.append([])
            DampingLineWidthFit.append([])
    Freq.append(float(FullDataLine[0]))
    FMRSignalsData.append(FullDataLine[1].split(';'))
    FMRSignalsErrors.append(FullDataLine[2].split(';'))
    PPData.append(FullDataLine[3].split(';'))
    PPErrors.append(FullDataLine[4].split(';'))
    DataSetsChecked.append(FullDataLine[-1])
    
for c in range(len(FMRSignalsData)):        #transcribe the values of the mu_0*H_FMR-Fields and the line widths from the results of the previous analysis
    FMR_Fields.append(float(FMRSignalsData[c][1]))
    for l in range(0, SigCount):
        FMR_LineWidths[l].append(float(FMRSignalsData[c][4*l]))
    PPLWData.append(float(PPData[c][2]))
    PPLWFit.append(float(PPData[c][5]))
    
print('Frequencies in GHz: ' + str(Freq))
print('mu_0*H_FMR: ' + str(FMR_Fields))
print('FMR Line Widths mu_0*dH: ' + str(FMR_LineWidths))
print('mu_0 = ' + str(constants.mu_0))

#the actual fit to the ResFreq function
Parameters_InPlane, CoMa_InPlane = optimize.curve_fit(ResFreq, FMR_Fields, Freq, p0 = [2.0, 100.0], bounds = ([0.0, 1.0], [np.inf, np.inf]), maxfev = 100000)

for d in range(len(Parameters_InPlane)):
    InPlaneErrors.append(np.sqrt(CoMa_InPlane[d][d]))
Text = '$\\frac{\gamma}{2\pi}$ = ' + str(round((Parameters_InPlane[0] * 1000.0), 5)) + ' \u00B1' + str(round((InPlaneErrors[0] * 1000.0), 5)) + ' GHz/T\n'
Text = Text + '$\mu_{0} M$ = ' + str(round(Parameters_InPlane[1], 5)) + ' \u00B1' + str(round(InPlaneErrors[1], 5)) + ' mT\n'

print(Text)   #print the text

SampleGyroMagOverTwoPi = Parameters_InPlane[0]
SampleMagnetization = Parameters_InPlane[1]

for m in range(0, SigCount):
    ParaDamp, CoMaDamp = optimize.curve_fit(DampingHWHM, Freq, FMR_LineWidths[m], maxfev = 100000)
    Parameters_Damping.append(ParaDamp)
    CoMa_Damping.append(CoMaDamp)
Parameters_Damping_PPData, CoMa_Damping_PPData = optimize.curve_fit(DampingPP, Freq, PPLWData, maxfev = 100000)
Parameters_Damping_PPFit, CoMa_Damping_PPFit = optimize.curve_fit(DampingPP, Freq, PPLWFit, maxfev = 100000)

for n in range(0, SigCount):
    DampErr = []
    for e in range(len(Parameters_Damping[n])):
        DampErr.append(np.sqrt(CoMa_Damping[n][e][e]))
    DampingErrors.append(DampErr)
    Text = Text + '$\\alpha_' + str(n+1) + '$ = ' + str(round(Parameters_Damping[n][0], 5)) + ' \u00B1' + str(round(DampingErrors[n][0], 5)) + '\n'
    Text = Text + '$\mu_{0} dH_{0;' + str(n+1) + '}$ = ' + str(round(Parameters_Damping[n][1], 5)) + ' \u00B1' + str(round(DampingErrors[n][1], 5)) + ' mT\n'

for f in range(len(Parameters_Damping_PPData)):
    DampingPPDataErrors.append(np.sqrt(CoMa_Damping_PPData[f][f]))
Text = Text + '$\\alpha_{PPData}$ = ' + str(round(Parameters_Damping_PPData[0], 5)) + ' \u00B1' + str(round(DampingPPDataErrors[0], 5)) + '\n'
Text = Text + '$\mu_{0} dH_{0\_PPData}$ = ' + str(round(Parameters_Damping_PPData[1], 5)) + ' \u00B1' + str(round(DampingPPDataErrors[1], 5)) + ' mT\n'

for g in range(len(Parameters_Damping_PPFit)):
    DampingPPFitErrors.append(np.sqrt(CoMa_Damping_PPFit[g][g]))
Text = Text + '$\\alpha_{PPFit}$ = ' + str(round(Parameters_Damping_PPFit[0], 5)) + ' \u00B1' + str(round(DampingPPFitErrors[0], 5)) + '\n'
Text = Text + '$\mu_{0} dH_{0\_PPFit}$ = ' + str(round(Parameters_Damping_PPFit[1], 5)) + ' \u00B1' + str(round(DampingPPFitErrors[1], 5)) + ' mT'

# alpha = Parameters_Damping[0]
# InhomoBroad = Parameters_Damping[1]
alphaPPData = Parameters_Damping_PPData[0]
InhomoBroadPPData = Parameters_Damping_PPData[1]
alphaPPFit = Parameters_Damping_PPFit[0]
InhomoBroadPPFit = Parameters_Damping_PPFit[1]

print(Text)

for h in np.linspace(0.0, max(FMR_Fields) + 20.0, (len(FMR_Fields)) * 50):
    FMR_FieldFit.append(h)  #create a bunch of linspace points to have mu_0*H_FMR-Field values for the fit to ResFreq
    FMR_FreqFit.append(ResFreq(h, Parameters_InPlane[0], Parameters_InPlane[1]))    #from the linspace points and the fit parameters calculate the corresponding fit frequency

for i in np.linspace(0.0, max(Freq) + 0.5, (len(Freq)) * 20):
    DampingFreqFit.append(i)
    for o in range(0, SigCount):
        DampingLineWidthFit[o].append(DampingHWHM(i, Parameters_Damping[o][0], Parameters_Damping[o][1]))
    DampingFitPPLWData.append(DampingPP(i, alphaPPData, InhomoBroadPPData))
    DampingFitPPLWFit.append(DampingPP(i, alphaPPFit, InhomoBroadPPFit))

TextX = 1.075 * max(FMR_FieldFit)
TextY = -0.025 * max(FMR_FreqFit)

plt.title(SID + '\nKittel formula with fit')
plt.xlabel("$\mu_{0}H_{FMR}$ in mT")
plt.ylabel("freqency f in GHz")
plt.grid(True)
plt.plot(FMR_Fields, Freq, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="measured $\mu_{0}H_{FMR}$ and frequencies")
plt.plot(FMR_FieldFit, FMR_FreqFit, marker = ".", markersize = 0.7, linewidth = 0.5, color = "cyan", label="ResFreq fit to the measured data")
plt.legend(loc = 'upper left')#endless options are possible, not only different (loc)ations
plt.text(TextX, TextY, Text)
if (SaveText == 'y'):
    plt.savefig(PlotSaveFolder + SID + 'Kittel Formula with fit', bbox_inches = 'tight', dpi = 500)
plt.show()

TextX = 1.075 * max(DampingFreqFit)
for p in range(0, SigCount):
    TextY = min(DampingLineWidthFit[p]) -0.025 * (max(DampingLineWidthFit[p]) - min(DampingLineWidthFit[p]))

    plt.title(SID + '\nDamping formula with fit for signal ' + str(p+1))
    plt.xlabel("frequency f in GHz")
    plt.ylabel("linewidth $\mu_{0}$dH in mT")
    plt.grid(True)
    plt.plot(Freq, FMR_LineWidths[p], marker = "o", markersize = 2, linewidth = 1, color = "blue", label="measured linewidths and frequencies")
    plt.plot(DampingFreqFit, DampingLineWidthFit[p], marker = ".", markersize = 1, linewidth = 0.5, color = "cyan", label="Damping fit to the measured data")
    plt.legend(loc = 'upper left')#endless options are possible, not only different (loc)ations
    plt.text(TextX, TextY, s = Text)
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + SID + 'Damping_formula_with_fit_signal' + str(p), bbox_inches = 'tight', dpi = 500)
    plt.show()

TextY = min(DampingFitPPLWData) -0.025 * (max(DampingFitPPLWData) - min(DampingFitPPLWData))

plt.title(SID + '\nDamping formula with fit for PPLW from data')
plt.xlabel("frequency f in GHz")
plt.ylabel("peak to peak linewidth $\mu_{0}$dH in mT")
plt.grid(True)
plt.plot(Freq, PPLWData, marker = "o", markersize = 2, linewidth = 1, color = "blue", label = "$PPLW_{data}$ and frequencies")
plt.plot(DampingFreqFit, DampingFitPPLWData, marker = ".", markersize = 1, linewidth = 0.5, color = "cyan", label = "Damping fit to the PPLW form data")
plt.legend(loc = 'upper left')#endless options are possible, not only different (loc)ations
plt.text(TextX, TextY, s = Text)
if (SaveText == 'y'):
    plt.savefig(PlotSaveFolder + SID + 'Damping_formula_fit_on_PPLW_from_data', bbox_inches = 'tight', dpi = 500)
plt.show()

TextY = min(DampingFitPPLWFit) -0.025 * (max(DampingFitPPLWFit) - min(DampingFitPPLWFit))

plt.title(SID + '\nDamping formula with fit for PPLW from fits')
plt.xlabel("frequency f in GHz")
plt.ylabel("peak to peak linewidth $\mu_{0}$dH in mT")
plt.grid(True)
plt.plot(Freq, PPLWFit, marker = "o", markersize = 2, linewidth = 1, color = "blue", label = "$PPLW_{fits}$ and frequencies")
plt.plot(DampingFreqFit, DampingFitPPLWFit, marker = ".", markersize = 1, linewidth = 0.5, color = "cyan", label = "Damping fit to the PPLW from the fits")
plt.legend(loc = 'upper left')#endless options are possible, not only different (loc)ations
plt.text(TextX, TextY, s = Text)
if (SaveText == 'y'):
    plt.savefig(PlotSaveFolder + SID + 'Damping_formula_with_fit_on_PPLW_from_fits', bbox_inches = 'tight', dpi = 500)
plt.show()

AbsMax = max([max(DampingFitPPLWData), max(DampingFitPPLWFit)])
AbsMin = min([min(DampingFitPPLWData), min(DampingFitPPLWFit)])
for r in range(0, SigCount):
    AbsMax = max([AbsMax, max(DampingLineWidthFit[r])])
    AbsMin = min([AbsMin, min(DampingLineWidthFit[r])])
TextY = AbsMin - 0.025 * (AbsMax - AbsMin)

plt.title(SID + '\nDamping formula with fit comparison')
plt.xlabel("frequency f in GHz")
plt.ylabel("linewidth $\mu_{0}$dH in mT")
plt.grid(True)
plt.plot(Freq, PPLWData, marker = "o", markersize = 2, linewidth = 1, color = "blue", label = "$PPLW_{data}$ and frequencies")
plt.plot(DampingFreqFit, DampingFitPPLWData, marker = ".", markersize = 1, linewidth = 0.5, color = "cyan", label = "Damping fit to the PPLW form data")
plt.plot(Freq, PPLWFit, marker = "o", markersize = 2, linewidth = 1, color = "green", label = "$PPLW_{fits}$ and frequencies")
plt.plot(DampingFreqFit, DampingFitPPLWFit, marker = ".", markersize = 1, linewidth = 0.5, color = "lime", label = "Damping fit to the PPLW from the fits")
for s in range(0, SigCount):
    plt.plot(Freq, FMR_LineWidths[s], marker = "o", markersize = 2, linewidth = 1, label="measured linewidths and frequencies for signal " + str(s+1))
    plt.plot(DampingFreqFit, DampingLineWidthFit[s], marker = ".", markersize = 1, linewidth = 0.5, label="Damping fit to the measured data for signal" + str(s+1))
plt.legend(loc = (1.025, 0.025))#endless options are possible, not only different (loc)ations
# plt.text(TextX, TextY, s = Text)
if (SaveText == 'y'):
    plt.savefig(PlotSaveFolder + SID + 'Damping_formula_wiht_fit_comparison', bbox_inches = 'tight', dpi = 500)
plt.show()

SaveData = ''       #ask the user wether they wants to save the results of the analysis with the data
while (SaveData != 'n') and (SaveData != 'y'):
    SaveData = (str(input('Do you want to save the results of this analysis?\n(If yes, then enter ´y´, if no, then enter ´n´):\n'))).lower()
if SaveData == 'y':
    SampleName = DataSets[0].split()[0]
    SafeLoc = input('Where shall the results of this analysis be saved?\n')
    now = datetime.now()
    ResultsSafe  = open(SafeLoc + 'Gilbert_Kittel_Results from ' + now.strftime('%Y-%m-%d_%H-%M-%S') + ' for ' + SampleName + '.dat', 'w')
    for j in range(len(DataSets)):
        ResultsSafe.write(DataSets[j])
    ResultsSafe.write('\n')
    ResultsSafe.write(SampleName + ' Gilbert-Kittel-Results_from ' + now.strftime('%Y-%m-%d_%H-%M-%S') + '\n')
    ResultsSafe.write('gamma = ' + str(Parameters_InPlane[0] * 1000.0) + ' \u00B1' + str(InPlaneErrors[0] * 1000.0) + ' GHz/T\n')
    ResultsSafe.write('mu_0 M = ' + str(Parameters_InPlane[1]) + ' \u00B1' + str(InPlaneErrors[1]) + ' mT\n')
    for q in range(0, SigCount):
        ResultsSafe.write('alpha_' + str(q+1) + ' = ' + str(Parameters_Damping[q][0]) + ' \u00B1' + str(DampingErrors[q][0]) + '\n')
        ResultsSafe.write('mu_0 dH_0_' + str(q+1) + ' = ' + str(Parameters_Damping[q][1]) + ' \u00B1' + str(DampingErrors[q][1]) + ' mT\n')
    ResultsSafe.write('alpha_PPData = ' + str(Parameters_Damping_PPData[0]) + ' \u00B1' + str(DampingPPDataErrors[0]) + '\n')
    ResultsSafe.write('mu_0 dH_0_PPData = ' + str(Parameters_Damping_PPData[1]) + ' \u00B1' + str(DampingPPDataErrors[1]) + ' mT\n')
    ResultsSafe.write('alpha_PPFit = ' + str(Parameters_Damping_PPFit[0]) + ' \u00B1' + str(DampingPPFitErrors[0]) + '\n')
    ResultsSafe.write('mu_0 dH_0_PPFit = ' + str(Parameters_Damping_PPFit[1]) + ' \u00B1' + str(DampingPPFitErrors[1]) + ' mT')
    ResultsSafe.close()

# SID6285a
    # RT-FMR
        # one signal
            # Datensätze\SID6285a\Gilbert_Kittel\FMR-results from 2025-08-18_19-33-01 for SID6285a.dat
            # Plots o.ä\SID6285a\Gilbert_Kittel\
    # Datensätze\SID6285a\Gilbert_Kittel\

# SID6285b
    # RT-FMR
        # bAn
            # one signal
                # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\FMR-results from 2025-08-20_17-55-52 for SID6285b.dat
                # Plots o.ä\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\
                # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\
        # aAn
            # one signal
                # Datensätze\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\FMR-results from 2025-08-20_20-59-41 for Sid6285b_aAn.dat
                # Plots o.ä\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\
                # Datensätze\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\

# SID6285c
    # Gilbert_Kittel
        # before Titanium and before annealing
            # Datensätze\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\FMR-results from 2025-09-02_18-52-03 for SID6285c_bTi_bAn.dat
            # Plots o.ä\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\
            # Datensätze\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\

        # after Titanium and before annealing
            # Datensätze\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\FMR-results from 2025-09-02_14-47-21 for SID6285c_aTi_bAn.dat
            # Plots o.ä\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\
            # Datensätze\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\

        # after Titanium and after annealing
            # Datensätze\SID6285c\aTi_aAn\SID6285c_aTi_aAn_Gilbert_damping\
            # Plots o.ä\SID6285c\aTi_aAn\SID6285c_aTi_aAn_Gilbert_damping\
            # Datensätze\SID6285c\aTi_aAn\SID6285c_aTi_aAn_Gilbert_damping\
    
# SID6682a
    # Janis2
        # one signal
            # Datensätze\SID6682a\Janis2\Gilbert_Kittel\FMR-results from 2025-05-07_16-09-20 for SID6682a.dat     before implementing PPLW
            # Datensätze\SID6682a\Janis2\Gilbert_Kittel\FMR-results from 2025-08-07_18-35-44 for SID6682a_one_signal.dat     after PPLW one signal
            # Plots o.ä\SID6682a\Janis2\Gilbert_Kittel\one_signal\
        # two signals
            # Datensätze\SID6682a\Janis2\Gilbert_Kittel\FMR-results from 2025-08-07_21-27-33 for SID6682a_two_signals.dat     after PPLW two signals
            # Plots o.ä\SID6682a\Janis2\Gilbert_Kittel\two_signals\
    # Datensätze\SID6682a\Janis2\Gilbert_Kittel\
    
# SID6682b
    # Janis2
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\FMR-results from 2025-07-30_17-29-49 for SID6682b.dat
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\FMR-results from 2025-07-30_17-29-49 for SID6682b_without9p6GHz.dat
        # Plots o.ä\SID6682b\Janis2\Gilbert_Kittel\
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\

# SID6682c
    # Janis2
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\FMR-results from 2025-09-02_19-20-32 for SID6682c.dat
        # Plots o.ä\SID6682c\Janis2\Gilbert_Kittel\
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\

# Datensätze\SID6682b\Janis2\Gilbert_Kittel\FMR-results from 2025-07-10_18-21-40 for SID6682b.dat
# Plots o.ä\SID6682b\Janis2\Gilbert_Kittel\
# Datensätze\SID6682b\Janis2\Gilbert_Kittel\

# Datensätze\SID6682b\Janis2\Gilbert_Kittel\FMR-results from 2025-07-30_17-29-49 for SID6682b.dat
# 
# 