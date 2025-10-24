# -*- coding: utf-8 -*-
"""
Created on Fri Aug 29 15:06:36 2025

@author: Josephine-
"""

import matplotlib.pyplot as plt
import numpy as np
import math
from datetime import datetime

FMR_Plots_Input  = ''
FMR_Input_Sure = ''
SampleChange = ''
SampleChangeSure = ''
UsedResultsPath = ''
SigCount = 0

while FMR_Input_Sure != 'y':
    FMR_Plots_Input  = str(input('Do you want to output the plots of an FMR-analysis? Enter ´y´if you do, enter ´n´if you don´t:\n')).lower()
    while (FMR_Plots_Input != 'n') and (FMR_Plots_Input != 'y'):
        FMR_Plots_Input  = str(input('Do you want to output the plots of an FMR-analysis? Enter ´y´if you do, enter ´n´if you don´t:\n')).lower()
    FMR_Input_Sure = str(input('Are you sure? (If yes (you didn´t missclick), then input ´y´, if no (you just missclicked), then input ´n´):\n')).lower()
FMR_Input_Sure = ''
if FMR_Plots_Input == 'y':
    ForeFactor = 0      #this part is made to check both formulas and see the resulting graphs
    UsedFormula = ""
    while (ForeFactor != -1) and (ForeFactor != 1):
        ForeFactor = int(input('To check the two, found, formulas please choose, wether you want the forefactor of the real term to be ,-1´ (the forefactor of Woltersdorf´s formula) or ,+1´ (the forefactor of the userguide´s formula):\n'))
        ForeFactor = float(ForeFactor)
        if ForeFactor == 1.0:
            UsedFormula = "Userguide (maybe Härtinger)"
        elif ForeFactor == -1.0:
            UsedFormula = "Woltersdorf"

while FMR_Plots_Input == 'y':
    FMRFilePath = ''
    SetUp = ''
    HField = []
    Curr = []
    Voltage = []
    AgilentCH1 = []
    AgilentCH2 = []
    Meilhaus01 = []
    Meilhaus23 = []
    HallVoltage = []
    HallRef = []
    FieldVoltage = []
    GlobalPhi = []
    LocalPhi = []
    Time = []
    Temperature = []
    HallTemperature = []
    HFieldLin = []
    VoltageFit = []
    ParaPreTup = []
    freq = 0.0
    freqPos = 0
    
    while SampleChangeSure != 'y':
        SampleChange  = str(input('Is this measurement from the same analysis-result than the one before? Enter ´y´if it is, enter ´n´if it is from the same analysis-result:\n')).lower()
        while ((SampleChange != 'n') and (SampleChange != 'y')) or ((UsedResultsPath == '') and (SampleChange != 'n')):
            SampleChange  = str(input('Is this measurement from a different analysis-result than the one before? Enter ´y´if it is, enter ´n´if it is from the same analysis-result:\n')).lower()
        SampleChangeSure = str(input('Are you sure? (If yes (you didn´t missclick), then input ´y´, if no (you just missclicked), then input ´n´):\n')).lower()
    
    if SampleChange == 'n':
        UsedResultsPath = input('Please enter the filepath and name of the FMR-analysis RESULTS that you want to use for the plots:\n')
        ResultsDataFile = open(UsedResultsPath)
        ResultsDataSets = []           #copying the content of the datafile line by line
        for a in ResultsDataFile:
            ResultsDataSets.append(a)
        ResultsDataFile.close()
        SigCount = 0
        LineWidths = []
        Positions = []
        SignalSizes = []
        MixingFactors = []
        Offsets = []
        DampingLineWidthFit = []
        Freq = []
        FMRSignalsData = []
        FMRSignalsErrors = []
        PPData = []
        PPErrors = []
        DataSetsChecked = []
        PPLWData = []
        PPLWFit = []
        
        #This block extracts the results of an anlysis from the file where those results are saved.
        for c in range(2, len(ResultsDataSets)):
            FullDataLine = ResultsDataSets[c].split('|')
            if c == 2:
                SigCount = (len(FullDataLine[1].split(';')) - 1)//4
                for d in range(0, SigCount):
                    LineWidths.append([])
                    Positions.append([])
                    SignalSizes.append([])
                    MixingFactors.append([])
            Freq.append(float(FullDataLine[0]))
            FMRSignalsData.append(FullDataLine[1].split(';'))
            FMRSignalsErrors.append(FullDataLine[2].split(';'))
            PPData.append(FullDataLine[3].split(';'))
            PPErrors.append(FullDataLine[4].split(';'))
            DataSetsChecked.append(FullDataLine[-1])
        for i in range(len(FMRSignalsData)):        #transcribe the values of the mu_0*H_FMR-Fields and the line widths from the results of the previous analysis
            for j in range(0, SigCount):
                LineWidths[j].append(np.float64(FMRSignalsData[i][4*j]))
                Positions[j].append(np.float64(FMRSignalsData[i][(4*j)+1]))
                SignalSizes[j].append(np.float64(FMRSignalsData[i][(4*j)+2]))
                MixingFactors[j].append(np.float64(FMRSignalsData[i][(4*j)+2]))
                if j == 0:
                    Offsets.append(np.float64(FMRSignalsData[i][-1]))
            PPLWData.append(float(PPData[i][2]))
            PPLWFit.append(float(PPData[i][5]))

            
        SampleChange = ''
    SampleChangeSure = 'n'
    
    #The next three blocks set up the extraction of the data for an FMR-scan from the file where it is saved.
    FMRFilePath = input('Please enter the filepath and name of the FMR DATASET that you want to plot out:\n')
    FMRDataFile = open(FMRFilePath)
    FMRDataSets = []           #copying the content of the datafile line by line
    for e in FMRDataFile:
        FMRDataSets.append(e)
    FMRDataFile.close()
    
    NameLine = FMRDataSets[0]          #find the name of the sample in the first line
    FileName = NameLine.split()[1]      #split the first line to single out the sample name

    for Line in FMRDataSets:
        if 'MagneticField(Oe)' in Line:
            Start = FMRDataSets.index(Line) + 1
            if 'Meilhaus01(V)' in Line:
                SetUp = 'RT-FMR'
            elif 'HallVoltage(V)' in Line:
                SetUp = 'Janis2'
            break
    #This block extracts the data of an FMR-scan from the file where it is saved.
    RawDataStr = []     #open a list for the actual data
    for f in range(Start, len(FMRDataSets)):       #enter the actual data line by line
        RawDataStr.append(FMRDataSets[f])
    for x in RawDataStr:    #seperate the data
        X = []       #make an empty list for one line of data
        X = x.split()       #seperate the data in one line and then sort it accordingly
        HField.append(float(X[0])/10.0)
        Curr.append(float(X[6]))
        Voltage.append(float(X[1]))
        AgilentCH1.append(float(X[2]))
        AgilentCH2.append(float(X[3]))
        if SetUp == 'RT-FMR':
            Meilhaus01.append(float(X[4]))
            Meilhaus23.append(float(X[5]))
        elif SetUp == 'Janis2':
            HallVoltage.append(float(X[4]))
            HallRef.append(float(X[5]))
        FieldVoltage.append(float(X[6]))
        GlobalPhi.append(float(X[7]))
        LocalPhi.append((X[8]))
        if SetUp == 'RT-FMR':
            Time.append(str(X[9]))
        elif SetUp == 'Janis2':
            Time.append(str(X[9]) + str(X[10]))
            Temperature.append(float(X[11]))
            HallTemperature.append(float(X[12]))
        HFieldLin.append(np.float64((X[-1]))/10.0)
    #These two lines and the following block extracts the frequency of the FMR-scan.
    freqline = 1
    FreqStr = ''
    
    for g in range(20):
        if 'f = ' in FMRDataSets[g]:
            freqline = g
            break
    Freqlines = FMRDataSets[freqline].split(sep = ';')
    for h in range(len(Freqlines)):
        if 'f = ' in Freqlines[h]:
            FreqStr = Freqlines[h].split()[-1]
            break
    freq = float(FreqStr.split(sep = 'G')[0])
    
    #end of extracting and sorting the FMR data
    
    SaveText = ''       #ask the user wether they wants to save the plots
    while (SaveText != 'n') and (SaveText != 'y'):
        SaveText = (str(input('Do you want to save the plots of this analysis?\n(If yes, then enter ´y´, if no, then enter ´n´):\n'))).lower()
        
    if (SaveText == 'y'):       #if theys want to save the plots, then ask for a place to save them in
        PlotSaveFolder = str(input('Please enter the filepath of the file where you want to save the plots:\n'))
    
    #define the function used to calculate the individual signals for the signal-fit
    def SusceptibilityFit (H0, dH, H_FMR, A = 1.0, EPS = 0.5):
        '''
        This function is used to fit a curve to the given FMR signals datapoints.
        For this is considered a Lorentz curve.
        More accurately the fitted function is assumed to be the scaled derivative, with respect to mu_0*H_0, of a weighed sum of the symmetric imaginary part and the asymmetric real part of the susceptibility Chi_yy.
    
        Parameters
        ----------
        H0      : list of floats, containing the values of the external DC magnetic field mu_0*H_0
        dH      : float, parameter of the function, linewidth of the signal mu_0*dH
        H_FMR   : float, parameter of the function, position of the FMR signal
        A       : float, parameter of the function, sizefactor of the signal
        EPS     : float, parameter of the function, weightfactor between the real and the imaginary part of the susceptibility Chi_yy
        Offset  : float, parameter of the function, offset of the baseline of the signal from 0
    
        Returns y, the fitted function for the signal...hopefully
        ----------
        '''
        #experimental changes:
        #
        
        y = A*(-((2.0*((dH)**1.0)*(H0 - H_FMR)*np.cos((EPS/180.0)*np.pi))/((((H0-H_FMR)**2.0)+((dH)**2.0))**2.0))+(ForeFactor*(((((dH)**2.0)-((H0-H_FMR)**2.0))*np.sin(((EPS)/180.0)*np.pi))/((((H0-H_FMR)**2.0)+((dH)**2.0))**2.0))))
        return y
    
    def Signal(HFieldX, *Para):
        '''
        This function is used to fit a curve to a given FMR signal/it's datapoints.
        Especially under the condition that there are multiple signals within one FMR scan.
        This is achieved by summing up multiple ,,SusceptibilityFit'' functions
    
        Parameters
        ----------
        HFieldX : array of floats, this array contains the linearised HField data, which in this case are the x-data
        Para    : array of floats, this array holds the parameters of every single signal and at the first position the number of signals
    
        Returns y, the fitted function for the signal ... hopefully
        ----------
        '''
        y = []      #initiate a list for the resulting fit data
        if len(Para) == 1:      #to circumvent a problem I encountered when only analysing a single signal
            Para = Para[0]
        for t in range(len(HFieldX)):       #start by adding the offset to every value
            y.append(Para[-1])
        Y = []      #initiate a listfor the fits of the individual signals
        for l in range(SigCount):       #iterate over the individual signals, calculate their data values and then save them as a list in the list Y[]
            Y.append(SusceptibilityFit(HFieldX, Para[(l*4)+0], Para[(l*4)+1], Para[(l*4)+2], Para[(l*4)+3]))
        for T in range(len(HFieldX)):       #double loop to add the values of each individual signals dataponints to the resulting siganl datapoint
            for M in range(SigCount):
                y[T] = y[T] + Y[M][T]
        return y        #return the resulting signal data
    
    
    freqPos = Freq.index(freq)
    
    for k in range(SigCount):
        ParaPreTup.append(LineWidths[k][freqPos])
        ParaPreTup.append(Positions[k][freqPos])
        ParaPreTup.append(SignalSizes[k][freqPos])
        ParaPreTup.append(MixingFactors[k][freqPos])
    ParaPreTup.append(Offsets[freqPos])
    
    ParaTup = tuple(ParaPreTup)     #convert the Parameterlist into a tuple so the function and optimize.curve_fit() can work with them
    
    VoltageFit = Signal(HFieldLin, ParaTup)     #calculate the signal points using the Parameter tuple
    
    Max = max(Voltage)
    MaxField = HFieldLin[Voltage.index(Max)]
    Min = min(Voltage)
    MinField = HFieldLin[Voltage.index(Min)]
    MaxFit = max(VoltageFit)
    MaxFitField = HFieldLin[VoltageFit.index(MaxFit)]
    MinFit = min(VoltageFit)
    MinFitField = HFieldLin[VoltageFit.index(MinFit)]
    
    #first plot to be shown is the linearisation of the H_Field
    plt.title(FileName + '\nField Linearisation')
    plt.xlabel("DAC-Voltage in V")
    plt.ylabel("$\mu_{0}$H-Field in mT")
    plt.grid(True)#many more options, than just true are possible -> see print(plt.grid.__doc__)
    plt.plot(Curr, HField, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$\mu_{0}H-Field_{measured}$")
    plt.plot(Curr, HFieldLin, marker = ".", markersize = 1.5, linewidth = 0.75, color = "cyan", label="$\mu_{0}H-Field_{linearised}$")
    plt.legend(loc='upper left')#endless options are possible, not only different (loc)ations
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + FileName + '_Field_Linearisation.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    #secound plot to be shown is the signal plot with the not linearized H_Field to compare it to the linearized one which comes next
    plt.title(FileName + '\nnot linearised Data')
    plt.xlabel("not linearised $\mu_{0}$H-Field in mT")
    plt.ylabel("Signal [arb. unit]")
    plt.grid(True)
    plt.plot(HField, Voltage, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$\mu_{0}H-Field_{measured}$")
    plt.legend(loc='upper left')#endless options are possible, not only different (loc)ations
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + FileName + '_not_linearised_Data.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    #third plot to be shown is the signal plot with the linearized H_Field to compare it to the not linearized one which came before it
    plt.title(FileName + '\nlinearised Data')
    plt.xlabel("linearised $\mu_{0}$H-Field in mT")
    plt.ylabel("Signal [arb. unit]")
    plt.grid(True)
    plt.plot(HFieldLin, Voltage, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$\mu_{0}H-Field_{linearised}$")
    plt.legend(loc='upper left')#endless options are possible, not only different (loc)ations
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + FileName + '_linearised_Data.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    #fourth plot showing the linearized mu_0*H_Field against the data, as well as the signal fit and the parameters of the individual signals
    plt.title(FileName + '\nlinearised Field with Fit ')
    plt.xlabel("linearised $\mu_{0}$H-Field in mT")
    plt.ylabel("Signal [arb. unit]")
    plt.grid(True)
    plt.plot(HFieldLin, Voltage, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$Signal_{linearised}$")
    plt.plot(HFieldLin, VoltageFit, marker = ".", markersize = 1.5, linewidth = 0.75, color = "cyan", label="$Signal_{fitted}$")
    plt.legend(loc='upper left')#endless options are possible, not only different (loc)ations
    # plt.text(TextX, TextY, s = Text)
    # plt.tight_layout()
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + FileName + '_linearised_Field_with_Fit.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    
    #fifth plot showing the linearized mu_0*H_Field against the data, as well as the signal fit and the two peak to peak linewidths
    plt.title(FileName + '\nlinearised Field with Fit and PP markers')
    plt.xlabel("linearised $\mu_{0}$H-Field in mT")
    plt.ylabel("Signal [arb. unit]")
    plt.grid(True)
    plt.plot(HFieldLin, Voltage, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$Signal_{linearised}$", zorder = 2.02)
    plt.plot(HFieldLin, VoltageFit, marker = ".", markersize = 1.5, linewidth = 0.75, color = "cyan", label="$Signal_{fitted}$", zorder = 2.02)
    plt.scatter([MaxField, MinField], [Max, Min], marker = "+", linewidths = 1.5, color = "red", label="PPLW from data", zorder = 2.03)
    plt.scatter([MaxFitField, MinFitField], [MaxFit, MinFit], marker = "x", linewidths = 1.5, color = "orange", label="PPLW from fit", zorder = 2.03)
    plt.legend(loc='upper left')#endless options are possible, not only different (loc)ations
    # plt.text(TextX, TextY, s = PPLinewidthText)
    # plt.tight_layout()
    XMin, XMax, YMin, YMax = plt.axis()
    plt.plot([MaxField, MaxField], [Max, YMin], linewidth = 0.75, color = "red", zorder = 2.01)
    plt.plot([MinField, MinField], [Min, YMin], linewidth = 0.75, color = "red", zorder = 2.01)
    plt.plot([MaxFitField, MaxFitField], [MaxFit, YMin], linewidth = 0.75, color = "orange", zorder = 2.01)
    plt.plot([MinFitField, MinFitField], [MinFit, YMin], linewidth = 0.75, color = "orange", zorder = 2.01)
    plt.axis([XMin, XMax, YMin, YMax])
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + FileName + '_linearised_Field_with_Fit_' + 'PP.png', bbox_inches = 'tight', dpi = 500)
    plt.show()

    X = []      #initiate two lists for the data for the Controlplot
    YY = []
    
    for m in np.linspace(HFieldLin[0] - (0.5 * (HFieldLin[-1] - HFieldLin[0])), HFieldLin[-1] + (0.5 * (HFieldLin[-1] - HFieldLin[0])), (len(HFieldLin)) * 4):      #fill the H_Field of the controlplot with points using the linearized function
        X.append(m)
    
    for n in range(SigCount):       #get the signal fit as well as the individual signal plots for the control data
        YYFiller = []
        for o in range(len(X)):
            YYFiller.append(SusceptibilityFit(X[o], LineWidths[n][freqPos], Positions[n][freqPos], SignalSizes[n][freqPos], MixingFactors[n][freqPos]))
        YY.append(YYFiller)
    
    #sixth plot is a controlplot to view the individual signals in comparison as well as the final signal fit
    plt.xlabel("fit $\mu_{0}$H-Field in mT")
    plt.ylabel("fit Signal [arb. unit]")
    plt.grid(True)#many more options, than just true are possible -> see print(plt.grid.__doc__)
    for u in range(SigCount):
        plt.plot(X, YY[u], marker = "o", markersize = 1.5, linewidth = 0.75, label = "Signal " + str(u + 1))
    plt.plot(X, Signal(X, ParaTup), marker = "o", markersize = 2, linewidth = 1, label = "Signal_fit")
    plt.legend(loc = 'upper right')#endless options are possible, not only different (loc)ations
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + 'control_of_singular_fits_for_' + FileName + '.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    #seventh plot is a controlplot to view the individual signals in comparison as well as the final signal fit and the the signal data
    plt.xlabel("linearised $\mu_{0}$H-Field in mT")
    plt.ylabel("(fit) Signal [arb. unit]")
    plt.grid(True)#many more options, than just true are possible -> see print(plt.grid.__doc__)
    plt.plot(HFieldLin, Voltage, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$Signal_{linearised}$")
    plt.plot(HFieldLin, VoltageFit, marker = ".", markersize = 1.5, linewidth = 0.75, color = "cyan", label="$Signal_{fitted}$")
    for p in range(SigCount):
        plt.plot(X, YY[p], marker = "o", markersize = 2, linewidth = 1, label = "Signal " + str(p + 1))
    #plt.plot(X, Signal(X, ParaTup), marker = "o", markersize = 2, linewidth = 1, label = "Signal_fit")
    plt.legend(loc = 'upper left')#endless options are possible, not only different (loc)ations
    # plt.text(TextX, TextY, s = Text)
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + 'comparison_of_singular_fits_against_data_for_' + FileName + '.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    FMR_Input_Sure = ''
    while FMR_Input_Sure != 'y':
        FMR_Plots_Input  = str(input('Do you want to output the plots of another FMR-analysis? Enter ´y´if you do, enter ´n´if you don´t:\n')).lower()
        while (FMR_Plots_Input != 'n') and (FMR_Plots_Input != 'y'):
            FMR_Plots_Input  = str(input('Do you want to output the plots of another FMR-analysis? Enter ´y´if you do, enter ´n´if you don´t:\n')).lower()
        FMR_Input_Sure = str(input('Are you sure? (If yes (you didn´t missclick), then input ´y´, if no (you just missclicked), then input ´n´):\n')).lower()



# Datensätze\SID6285a\Gilbert_Kittel\FMR-results from 2025-08-18_19-33-01 for SID6285a.dat
# Datensätze\SID6285a\Gilbert_Kittel\data_with_linearisation\SID6285a_Gilbert_dampening_4.0GHz_-10dBm_1-2--single-1--2023-10-20--1626.dat