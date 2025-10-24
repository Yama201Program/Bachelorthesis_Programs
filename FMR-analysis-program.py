# -*- coding: utf-8 -*-
"""
Created on Mon Aug 21 17:11:30 2023

@author: erik-
"""

import matplotlib.pyplot as plt
import numpy as np
import math
import os
from scipy import constants
from scipy import optimize
from datetime import datetime

# housekeeping notes:
# 1.) This program uses file paths.
#   If you are using a Windows OS and the following error appears quote:
#       FileNotFoundError: [Errno 2] No such file or directory: 'example_path\\example.png'
#   unquote, without giving any more infos, then you might have overstepped the maximum length for
#   filepaths that Windows allows. This length is 260 characters, consisting of the following:
#   1 char representing the used drive;
#   2 chars for :\;
#   max 256chars for the filepath, including the file's name and file type (see above: 'example_path\example.png');
#   1 char for <NUL>, where "<NUL>" represents the invisible terminating null character for the current system codepage.
#   so 1 + 2 + max256 + 1 == 260
#   In this case you should do one of the following
#   a) shorten the name of your sample, filepath or filename
#   b) allow for longer filepaths on your Windows OS, I used: press 'Win' + 'r'; input 'regedit'; pressed 'ok'; allowed it to make changes; opened 'Computer\HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem\LongPathsEnabled'; changed the value from 0 to 1 closed everything and restarted the computer. If this does not work for you look it up online.
#   c) allow for Python to use longer filepaths (this can be done when installing Python, look up how to online)

SetUp = ''
ForeFactor = 0      #this part is made to check both formulas and see the resulting graphs
UsedFormula = ""
while (ForeFactor != -1) and (ForeFactor != 1):
    ForeFactor = int(input('To check the two, found, formulas please choose, wether you want the forefactor of the real term to be ,-1´ (the forefactor of Woltersdorf´s formula) or ,+1´ (the forefactor of the userguide´s formula):\n'))
ForeFactor = float(ForeFactor)
if ForeFactor == 1.0:
    UsedFormula = "Userguide (maybe Härtinger)"
elif ForeFactor == -1.0:
    UsedFormula = "Woltersdorf"



#if multiple sets of data are to be analysed for a followup analysis, which written down below
DataSetNum = int(input('How many Datasets do you want to have analysed?:\n'))

if type(DataSetNum) != type(1):     #make sure that the user input makes sense (here: that the number of datasets to be analyised is an integer)
    5.0/0

DampKittel = ''     #ask the user wether they want to do a followup analysis
while (DampKittel != 'n') and (DampKittel != 'y'):
    DampKittel = (str(input('Do you want to do a follow up analysis of your results? So Kittelformula fit and damping formula fit.\n(If yes, then enter ´y´, if no, then enter ´n´):\n'))).lower()
if DampKittel == 'y':
    SampleName = input('What is the ID of the sample:\n')
    SafeLoc = input('Where shall the results of this analysis be saved?\n')
    now = datetime.now()
    Follow = open(SafeLoc + 'FMR-results from ' + now.strftime('%Y-%m-%d_%H-%M-%S') + ' for ' + SampleName + '.dat', 'w')
    Follow.write(SampleName + ' ' + now.strftime('%Y-%m-%d_%H-%M-%S') + '\n')

DataSetsChecked = []    #in this list the file paths and names of the individual datasets are stored
FitParaResults = []     #in this list the results of the individual analysies will be saved for the followup analysis
FitParaErrors = []      #in this list the errors of the results of the individual analysies will be saved for the follow up analysis
Freq = []               #in this list the frequency of each measurement is saved for the followup analysis
UnitLine = True

# START OF LOOPING STANDARD ANALYSIS

while len(DataSetsChecked) < DataSetNum:
    
    # START OF STANDARD ANALYSIS
    
    #initialising the dataset holding lists
    HField =  []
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
    freq = 0.0
    
    SaveText = ''       #ask the user wether they wants to save the plots
    while (SaveText != 'n') and (SaveText != 'y'):
        SaveText = (str(input('Do you want to save the plots of this analysis?\n(If yes, then enter ´y´, if no, then enter ´n´):\n'))).lower()
        
    if (SaveText == 'y'):       #if theys want to save the plots, then ask for a place to save them in
        PlotSaveFolder = str(input('Please enter the filepath of the file where you want to save the plots:\n'))
    
    #opening the file that contains the data
    DataFileName = input('Please write down/copypaste the path that holds the dataset number ' + str(len(DataSetsChecked) + 1) + '.\nOr if the dataset and this Pythonprogram are in the same folder then please write down/copypaste the name of the file that contains the data set:\n')
    while DataFileName in DataSetsChecked:
        print('This dataset has already been checked, please select a different set.\n')
        DataFileName = input('Please write down/copypaste the path that holds the dataset number ' + str(len(DataSetsChecked) + 1) + '.\nOr if the dataset and this Pythonprogram are in the same folder then please write down/copypaste the name of the file that contains the data set:\n')
    DataFile = open(DataFileName)
    DataSets = []           #copying the content of the datafile line by line
    for m in DataFile:
        DataSets.append(m)
    
    NameLine = DataSets[0]          #find the name of the sample in the first line
    FileName = NameLine.split()[1]      #split the first line to single out the sample name

    for Line in DataSets:
        if 'Magnetic Field (Oe)' in Line:
            Start = DataSets.index(Line) + 1
            if 'Meilhaus 01' in Line:
                SetUp = 'RT-FMR'
            elif 'Hall Voltage (V)' in Line:
                SetUp = 'Janis2'
            break
    
    RawDataStr = []     #open a list for the actual data
    for p in range(Start, len(DataSets)):       #enter the actual data line by line
        RawDataStr.append(DataSets[p])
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
    
    freqline = 1
    FreqStr = ''
    
    for f in range(20):
        if 'f = ' in DataSets[f]:
            freqline = f
            break
    # print(str(freqline))
    Freqlines = DataSets[freqline].split(sep = ';')
    # print(Freqlines)
    for g in range(len(Freqlines)):
        if 'f = ' in Freqlines[g]:
            FreqStr = Freqlines[g].split()[-1]
            break
    # print(FreqStr)
    freq = float(FreqStr.split(sep = 'G')[0])
    # print(str(freq) + str(type(freq)))
    
    DataFile.close()        #end of sorting the data
    
    
    lin1, V1 = np.polyfit(Curr, HField, 1, cov = True)      #linearize the H_Field via polyfit
    model_fn1 = np.poly1d(lin1)
    
    HFieldLin = []      #open a list for the linearized H_Field
    for i in range(len(Curr)):      #using the linear fit for the H_Field we now calculate the linearized H_Field and save it in the according list
        HFieldLin.append((lin1[0]*Curr[i])+(lin1[1]))
    
    Overwrite = ''
    OverwriteSure = ''
    LinSafeLocPath = ''
    LinSafeLoc = DataFileName.split('\\')
    for n in range(len(LinSafeLoc) - 1):
        LinSafeLocPath = LinSafeLocPath + str(LinSafeLoc[n]) + '\\'
    LinSafeLocPath = LinSafeLocPath + 'data_with_linearisation\\' + LinSafeLoc[-1]
        
    if os.path.exists(LinSafeLocPath):
        while OverwriteSure != 'y':
            Overwrite = (str(input('This dataset has been linearised before. Do you want to overwrite the results of it´s linearisation or not?\n Enter ´y´ to overwrite the results. Enter ´n´ to not overwrite the results and keep the old one:\n'))).lower()
            OverwriteSure = (str(input('Are you sure? (If yes (you didn´t missclick), then input ´y´, if no (you just missclicked), then input ´n´):\n'))).lower()
    if os.path.exists(LinSafeLocPath) == False or Overwrite == 'y':
        LinDatSafe = open(LinSafeLocPath, 'w')
        for q in range(0, Start - 1):
            LinDatSafe.write(DataSets[q])
        if SetUp == 'RT-FMR':
            LinDatSafe.write('MagneticField(Oe) FMR(arb.u.) AgilentCH1(mV) AgilentCH2(mV) Meilhaus01(V) Meilhaus23(V) Field_Voltage(V) globalPhi(deg) localPhi(deg) time Curr(V) LinearisedMagneticField(mT)\n')
            for r in range(0, len(HField)):
                LinDatSafe.write(str(HField[r]*10.0) + ' ' + str(Voltage[r]) + ' ' + str(AgilentCH1[r]) + ' ' + str(AgilentCH2[r]) + ' ' + str(Meilhaus01[r]) + ' ' + str(Meilhaus23[r]) + ' ' + str(FieldVoltage[r]) + ' ' + str(GlobalPhi[r]) + ' ' + str(LocalPhi[r]) + ' ' + str(Time[r]) + ' ' + str(Curr[r]) + ' ' + str(HFieldLin[r] * 10.0) + '\n')
        elif SetUp == 'Janis2':
            LinDatSafe.write('MagneticField(Oe) FMR(arb.u.) AgilentCH1(mV) AgilentCH2(mV) HallVoltage(V) HallRef(V) Field_Voltage(V) globalPhi(deg) localPhi(deg) time temperature(K) hallTemperature(K) Curr(V) LinearisedMagneticField(mT)\n')
            for s in range(0, len(HField)):
                LinDatSafe.write(str(HField[s]*10.0) + ' ' + str(Voltage[s]) + ' ' + str(AgilentCH1[s]) + ' ' + str(AgilentCH2[s]) + ' ' + str(HallVoltage[s]) + ' ' + str(HallRef[s]) + ' ' + str(FieldVoltage[s]) + ' ' + str(GlobalPhi[s]) + ' ' + str(LocalPhi[s]) + ' ' + str(Time[s]) + ' ' + str(Temperature[s]) + ' ' + str(HallTemperature[s]) + ' ' + str(Curr[s]) + ' ' + str(HFieldLin[s] * 10.0) + '\n')
        LinDatSafe.close()
    
    Min = Voltage[0]        #finding the position of the minimum in measured voltage. This will we used to properly position the text holding the results the the individual signals.
    Max = Voltage[0]        #finding the position of the maximum in measured voltage. This will we used to properly position the text holding the results the the individual signals.
    TextX = HFieldLin[0] + (1.075 * (HFieldLin[-1] - HFieldLin[0]))
    Max = max(Voltage)
    MaxField = HFieldLin[Voltage.index(Max)]
    Min = min(Voltage)
    MinField = HFieldLin[Voltage.index(Min)]
    TextY = Min - (0.025 * (Max - Min))
    PPDataLinewidth = abs(MaxField - MinField)
    PPDataLinewidthError = HFieldLin[2] - HFieldLin[0]
    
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
    
    SigCount = int(input('How many signals do you expect there to be?\n'))      #ask the user how many signals they expect and use that many for the fit
    if (UnitLine == True) and (DampKittel == 'y'):
        Follow.write('f in GHz|mu_0*dH_1 in mT; mu_0*H_FMR_1 in mT; A_1(signal size) in arb.unit; Eps_1(mixing/weighing factor) in °')
        if SigCount > 1:
            for v in range(1, SigCount):
                Follow.write('; mu_0*dH_' + str(v+1) + ' in mT; mu_0*H_FMR_' + str(v+1) + ' in mT; A_' + str(v+1) + '(signal size) in arb.unit; Eps_' + str(v+1) + '(mixing/weighing factor) in °')
        Follow.write('; Offset in arb.unit|u(mu_0*dH_1) in mT; u(mu_0*H_FMR_1) in mT; u(A_1)(signal size) in arb.unit; u(Eps_1)(mixing/weighing factor) in °')
        if SigCount > 1:
            for w in range(1, SigCount):
                Follow.write('; u(mu_0*dH_' + str(w+1) + ') in mT; u(mu_0*H_FMR_' + str(w+1) + ') in mT; u(A_' + str(w+1) + ')(signal size) in arb.unit; u(Eps_' + str(w+1) + ')(mixing/weighing factor) in °')
        Follow.write('; u(Offset) in arb.unit|mu_0*H(max(Signal_data)) in mT; mu_0*H(min(Signal_data)) in mT; mu_0*dH_PPLW_data in mT; mu_0*H(max(Signal_fit)) in mT; mu_0*H(min(Signal_fit)) in mT; mu_0*dH_PPLW_fit in mT|u(PPLW_data); u(PPLW_fit)|filepath of the dataset used\n')
        UnitLine = False
            
    
    P0 = None   #the default is that no guesses are made, then we ask the user if they want to make guesses for the individual signal parameters, and recommend that, because it will ease the process for the used fit program (optimize.curve_fit with the here written functions)
    Guess = input('Do you want to guess the parameters of the function? If so, then please input: y, if not then please input: n:\nIt is recommended that you do this!\n').lower()
    
    if Guess == 'y':    #if the user decides to guess the initial parameters, have them guess the parameters for the individual signals, as well as the overall offset
        P0 = []     #initialize a list that will hold the inital guesses for the parameters
        for k in range(SigCount):       #ask for the initial guesses for the individual signals
            print('\n!!!\nPlease put in your guess for the following parameters for signal ' + str(k+1) + ' in that order: dH, H_FMR, A, EPS\n!!!')
            dHGuess = float(input('please enter your guess for the line width mu_0*dH (this should be (sqr(3.0)/2.0)*mu_0*dH_pp == 0.866*mu_0*dH_pp with mu_0*dH_pp the difference in mu_0*H_0 between the two peeks:\n'))
            P0.append(dHGuess)
            H_FMRGuess = float(input('please enter your guess for the position of the FMR signal (the value of mu_0*H_0 at which the signal line intersects with the Offset or zeroline):\n'))
            P0.append(H_FMRGuess)
            AGuess = float(input('please enter your guess for the size of the signal (go with 1.0 if nothing else comes to mind and adjust if the results are unsatisfying):\n'))
            P0.append(AGuess)
            EPSGuess = float(input('please enter your guess for the weighing factor for the symmatricality (0.0 = perfectly antisymmetrical, 90 = perfectly symmetrical (this is pi/2.0)):\n'))
            P0.append(EPSGuess)
        OffsetGuess = float(input('please enter your guess for the Offset:\n'))     #finally we ask for the initial guess for the overall offset
        P0.append(OffsetGuess)      #append the initial offset guess to the list of initial parameter guesses
    
        PTup = tuple(P0)        #convert the list of initial guesses into a tuple such that the optimize.curve_fit function can work with them
    
    if Guess == 'n':        #as of now guessing is mandatory, I will have to change that later.
        print('This version of the program does not support not guessing. This feauture will be added later. Please try again with guessing.')
        z = 5.0/0
    
    if Guess != 'n' and Guess != 'y':       #proper input is expected from the user here, I will have to edit this part later.
        print('Note to myself: Please write out an Errorcode. Only use n/N or y/Y at this input.')
        z = 5.0/0
    
    #the following function is meant to assemble the actual signal fit funtion from the offset and the individual signals.
    def Signal(HFieldX, *Para):
        '''
        This function is used to fit a curve to a given FMR signal/it's datapoints.
        Especially under the condition that there are multiple signals within one FMR scan.
        This is achieved by summing up multiple ,,SusceptibilityFit'' functions
    
        Parameters
        ----------
        HFieldX : array of floats, this array contains the linearised HField data, which in this case are the x-data
        Para    : array of floats, this array holds the parameters of every single signal and at the first postion the number of signals
    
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
    
    PreLowerBound = []
    PreUpperBound = []
    
    for d in range(SigCount):
        PreLowerBound.append(0.0)       #Lower bound for mu_0*dH is 0.0, since negative linewidths don't make physical sense
        PreLowerBound.append(0.0)       #Lower bound for mu_0*H_FMR is 0.0, since negative mu_0*H_FMR doesn't make pysical sense in this context
        PreLowerBound.append(-np.inf)   #Lower bound for A is -np.inf, since apparently the function must be able to invert through scaling
        PreLowerBound.append(0.0)       #Lower bound for EPS is 0.0 since the angle/weighing factor is periodic
        PreUpperBound.append(np.inf)    #Upper bound for mu_0*dH is np.inf, since I don't want an upper bound for mu_0*dH
        PreUpperBound.append(np.inf)    #Upper bound for mu_0*H_FMR is np.inf, since I don't want an upper bound for mu_0*H_FMR
        PreUpperBound.append(np.inf)    #Upper bound for A is np.inf, since I don't want an upper bound for A
        PreUpperBound.append(180.0)     #Upper bound for EPS is probably np.pi = 180° though I am here to test that
    
    PreLowerBound.append(-np.inf)       #Lower bound for the Offset is -np.inf, since I want the Offset to be unrestricted
    PreUpperBound.append(np.inf)       #Upper bound for the Offset is np.inf, since I want the Offset to be unrestricted
    
    BoundsTup = (PreLowerBound, PreUpperBound)  #initialize a tuple to give optimize.curve_fit the bounds for the function
    
    #this thing is a blackbox to me that searches for the optimal Parametervalues of the individual signals
    Parameters, CoMa = optimize.curve_fit(Signal, HFieldLin, Voltage, p0 = PTup, bounds = BoundsTup, maxfev = 100000)
    
    Errors = []     #initiate a list for the calculated errors from optimize.curve_fit()
    
    for e in range(len(Parameters)):
        Errors.append(np.sqrt(CoMa[e][e]))
    
    Text = ''       #a String to contain all parameter values and their errors for display and integration into the plots
    for o in range(SigCount):       #display and then enter the parameters of the individual signals and their errors into the String
        print('\nParameters of Signal '+ str(o+1) + '\nmu_0*dH = ' + str(Parameters[(o*4)+0]) + 'mT \u00B1' + str(Errors[(o*4)+0]) + 'mT\nmu_0*H_FMR = ' + str(Parameters[(o*4)+1]) + 'mT \u00B1' + str(Errors[(o*4)+1]) + 'mT\nA = ' + str(Parameters[(o*4)+2]) + 'arb.unit \u00B1' + str(Errors[(o*4)+2]) + 'arb.unit\nEPS = ' + str(Parameters[(o*4)+3]) + '° \u00B1' + str(Errors[(o*4)+3]) + '°\n')
        Text = Text + '\n\nParameters of Signal '+ str(o+1) + '\n$\mu_0$dH = ' + str(round(Parameters[(o*4)+0], 5)) + 'mT \u00B1' + str(round(Errors[(o*4)+0], 5)) + 'mT\n$\mu_0$H_FMR = ' + str(round(Parameters[(o*4)+1], 5)) + 'mT \u00B1' + str(round(Errors[(o*4)+1], 5)) + 'mT\nA = ' + str(round(Parameters[(o*4)+2], 5)) + 'arb.unit \u00B1' + str(round(Errors[(o*4)+2], 5)) + 'arb.unit\nEPS = ' + str(round(Parameters[(o*4)+3], 5)) + '° \u00B1' + str(round(Errors[(o*4)+3], 5)) + '°\n'
    
    print('Offset = ' + str(Parameters[-1]) + 'arb.unit \u00B1' + str(Errors[-1]) + 'arb.unit')       #display and then enter the Offset and its error into the String
    Text = Text + '\nOffset = ' + str(round(Parameters[-1], 5)) + 'arb.unit \u00B1' + str(round(Errors[-1], 5)) + 'arb.unit'
    
    ParaPreTup = []     #initiate a list for the Parameters for the plots
    for q in range(len(Parameters)):    #fill the list with the parameters
        ParaPreTup.append(Parameters[q])
    
    ParaTup = tuple(ParaPreTup)     #convert the Parameterlist into a tuple so the function and optimize.curve_fit() can work with them
    
    VoltageFit = Signal(HFieldLin, ParaTup)     #calculate the signal points using the Parameter tuple
    
    MaxFit = max(VoltageFit)
    MaxFitField = HFieldLin[VoltageFit.index(MaxFit)]
    MinFit = min(VoltageFit)
    MinFitField = HFieldLin[VoltageFit.index(MinFit)]
    PPFitLinewidth = abs(MaxFitField - MinFitField)
    PPFitLinewidthError = HFieldLin[2] - HFieldLin[0]
    
    #fourth plot showing the linearized mu_0*H_Field against the data, as well as the signal fit and the parameters of the individual signals
    plt.title(FileName + '\nlinearised Field with Fit ' + UsedFormula)
    plt.xlabel("linearised $\mu_{0}$H-Field in mT")
    plt.ylabel("Signal [arb. unit]")
    plt.grid(True)
    plt.plot(HFieldLin, Voltage, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$Signal_{linearised}$")
    plt.plot(HFieldLin, VoltageFit, marker = ".", markersize = 1.5, linewidth = 0.75, color = "cyan", label="$Signal_{fitted}$")
    plt.legend(loc='upper left')#endless options are possible, not only different (loc)ations
    plt.text(TextX, TextY, s = Text)
    # plt.tight_layout()
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + FileName + '_linearised_Field_with_Fit_' + UsedFormula + '_formula.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    PPLinewidthText = '$PPLW_{Data}$ = ' + str(round(PPDataLinewidth, 5)) + 'mT \u00B1' + str(round(PPDataLinewidthError, 5)) + 'mT\n'
    PPLinewidthText = PPLinewidthText + '$PPLW_{Fit}$ = ' + str(round(PPFitLinewidth, 5)) + 'mT \u00B1' + str(round(PPFitLinewidthError, 5)) + 'mT'
    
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
    plt.text(TextX, TextY, s = PPLinewidthText)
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
    
    for a in np.linspace(HFieldLin[0] - (0.5 * (HFieldLin[-1] - HFieldLin[0])), HFieldLin[-1] + (0.5 * (HFieldLin[-1] - HFieldLin[0])), (len(HFieldLin)) * 4):      #fill the H_Field of the controlplot with points using the linearized function
        X.append(a)
    TextX = HFieldLin[0] - (0.5 * (HFieldLin[-1] - HFieldLin[0])) + (1.075 * ((HFieldLin[-1] + (0.5 * (HFieldLin[-1] - HFieldLin[0]))) - (HFieldLin[0] - (0.5 * (HFieldLin[-1] - HFieldLin[0])))))
    
    for b in range(SigCount):       #get the signal fit as well as the individual signal plots for the control data
        YYFiller = []
        for c in range(len(X)):
            YYFiller.append(SusceptibilityFit(X[c], Parameters[(b*4)+0], Parameters[(b*4)+1], Parameters[(b*4)+2], Parameters[(b*4)+3]))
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
        plt.savefig(PlotSaveFolder + 'control_of_singular_fits_with_' + UsedFormula + '_for_' + FileName + '.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    #seventh plot is a controlplot to view the individual signals in comparison as well as the final signal fit and the the signal data
    plt.xlabel("linearised $\mu_{0}$H-Field in mT")
    plt.ylabel("(fit) Signal [arb. unit]")
    plt.grid(True)#many more options, than just true are possible -> see print(plt.grid.__doc__)
    plt.plot(HFieldLin, Voltage, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$Signal_{linearised}$")
    plt.plot(HFieldLin, VoltageFit, marker = ".", markersize = 1.5, linewidth = 0.75, color = "cyan", label="$Signal_{fitted}$")
    for u in range(SigCount):
        plt.plot(X, YY[u], marker = "o", markersize = 2, linewidth = 1, label = "Signal " + str(u + 1))
    #plt.plot(X, Signal(X, ParaTup), marker = "o", markersize = 2, linewidth = 1, label = "Signal_fit")
    plt.legend(loc = 'upper left')#endless options are possible, not only different (loc)ations
    plt.text(TextX, TextY, s = Text)
    if (SaveText == 'y'):
        plt.savefig(PlotSaveFolder + 'comparison_of_singular_fits_against_data_for_' + FileName + '.png', bbox_inches = 'tight', dpi = 500)
    plt.show()
    
    # END OF STANDARD ANALYSIS
    
    # REPEAT/NEXT LOOP OF STANDARD ANALYSIS 
    
    sure = 'n'      #ask the user if they made a mistake when entering the inital parameter guesses and would like to repeat the analysis or would like to continues with the next part of the analysis
    repeat = 'n'
    while sure != 'y':      #if the user is not sure then they made a mistake in saying wether they want to repeat, so just ask again
        repeat = (str(input('Do you want to repeat the analysis of the most recent signal?\n(For example if you have made a mistake in it´s analysis.):\n\nIf yes, then input ´y´, if no, then input ´n´\n'))).lower()
        sure = (str(input('Are you sure? (If yes (you didn´t missclick), then input ´y´, if no (you just missclicked), then input ´n´):\n'))).lower()
    
    if (repeat != 'n') and (repeat != 'y'):     #proper user input is expected here
        5/0
    if repeat == 'n':       #if the user says they didn't make a mistake then save the frequency of this dataset, its data and which Dataset has been checked and go on with the next step of the analysis.
        DataSetsChecked.append(DataFileName)
        FitParaResults.append(ParaTup)
        FitParaErrors.append(Errors)
        Freq.append(freq)
        if DampKittel == 'y':
            Follow.write(str(freq) + '|')
            for h in range(len(ParaPreTup)):
                Follow.write(str(ParaPreTup[h]))
                if h < (len(ParaPreTup) - 1):
                    Follow.write(';')
            Follow.write('|')
            for j in range(len(Errors)):
                Follow.write(str(Errors[j]))
                if j < (len(Errors) - 1):
                    Follow.write(';')
            Follow.write('|')
            Follow.write(str(MaxField) + ';' + str(MinField) + ';' + str(PPDataLinewidth) + ';'+ str(MaxFitField) + ';' + str(MinFitField) + ';' + str(PPFitLinewidth) + '|' + str(PPDataLinewidthError) + ';' + str(PPFitLinewidthError))
            Follow.write('|' + str(DataFileName))
            Follow.write('\n')

if DampKittel == 'y':
    Follow.close()

# SID6285a
    # Power scans
        # Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_5dBm_1-2--single-1--2023-10-05--1557.dat
        # Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_0dBm_1-8--single-1--2023-08-17--1151.dat
        # Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_-5dBm_1-2--single-1--2023-08-17--1304.dat
        # Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_-10dBm_1-2--single-1--2023-08-17--1442.dat
        # Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_-15dBm_1-4--single-1--2023-08-17--1614.dat
        # Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_-20dBm_1-2--single-1--2023-08-18--1016.dat

    # orientation and location
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-1--single-1--2023-10-04--1533.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-2--single-1--2023-10-05--1128.dat
        # THIS DATASET HAS BEEN RENDERED USELESS DUE TO AN UNKNOWN SAVEFILE ERROR IN WHICH THE NAME HAS BEEN SAVED WRONGLY, THEREFOR I DO NOT KNOW WETHER THIS WAS MEASURED AT 0° OR 45° TO THE CLAMP: Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-3--single-1--2023-10-05--1151.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-4--single-1--2023-10-05--1458.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-5--single-1--2023-10-05--1506.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-6--single-1--2023-10-05--1516.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-7--single-1--2023-10-05--1525.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-8--single-1--2023-10-05--1536.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_22.5°to_clamp_1-1--single-1--2023-10-05--1245.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_22.5°to_clamp_1-2--single-1--2023-10-05--1255.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_22.5°to_clamp_1-3--single-1--2023-10-05--1304.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_22.5°to_clamp_1-4--single-1--2023-10-05--1433.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_45°to_clamp_1-1--single-1--2023-10-04--1544.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_45°to_clamp_1-2--single-1--2023-10-05--1210.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_45°to_clamp_1-3--single-1--2023-10-05--1219.dat
        # Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_90°to_clamp_1-1--single-1--2023-10-04--1557.dat

    # Gilbert_Kittel
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_9.6GHz_-10dBm_1-2--single-1--2023-10-18--1621.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_9.0GHz_-10dBm_1-2--single-1--2023-10-18--1710.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_8.5GHz_-10dBm_1-2--single-1--2023-10-19--1325.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_8.0GHz_-10dBm_1-2--single-1--2023-10-19--1440.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_7.5GHz_-10dBm_1-2--single-1--2023-10-19--1530.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_7.0GHz_-10dBm_1-2--single-1--2023-10-19--1622.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_6.5GHz_-10dBm_1-2--single-1--2023-10-19--1712.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_6.0GHz_-10dBm_1-2--single-1--2023-10-20--1312.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_5.5GHz_-10dBm_1-2--single-1--2023-10-20--1351.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_5.0GHz_-10dBm_1-2--single-1--2023-10-20--1433.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_5.0GHz_-10dBm_1-3--single-1--2023-10-20--1455.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_4.5GHz_-10dBm_1-3--single-1--2023-10-20--1549.dat
        # Datensätze\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_4.0GHz_-10dBm_1-2--single-1--2023-10-20--1626.dat
        # Plots o.ä\SID6285a\Gilbert_Kittel\SID6285a_Gilbert_dampening_8.0GHz_-10dBm_1-2\
        # Datensätze\SID6285a\Gilbert_Kittel\
    


# SID6285b
    # before annealing
        # Gilbert_Kittel
            # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\SID6285b_bAn_Gilbert_dampening_9.6GHz_0.0dBm_centering_1-26--single-1--2023-10-24--2345.dat
            # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\SID6285b_bAn_Gilbert_dampening_9.6GHz_0.0dBm_centering_1-1--single-1--2023-10-24--1901.dat
            # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\SID6285b_bAn_Gilbert_dampening_9.6GHz_-10.0dBm_1-2--single-1--2023-10-25--0924.dat
            # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\SID6285b_bAn_Gilbert_dampening_8.0GHz_-10.0dBm_1-2--single-1--2023-10-25--1131.dat
            # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\SID6285b_bAn_Gilbert_dampening_6.0GHz_-10.0dBm_1-2--single-1--2023-10-25--1053.dat
            # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\SID6285b_bAn_Gilbert_dampening_4.0GHz_-10.0dBm_1-3--single-1--2023-10-25--1017.dat
            # Plots o.ä\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\SID6285b_bAn_Gilbert_dampening_4.0GHz_-10.0dBm_1-3\
            # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\
    # after annealing
        # Gilbert_Kittel
            # Datensätze\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\SID6285b_aAn_Gilbert_dampening_4.0GHz_-10.0dBm_1-2--single-1--2023-10-26--2350.dat
            # Datensätze\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\SID6285b_aAn_Gilbert_dampening_6.0GHz_-10.0dBm_1-2--single-1--2023-10-27--0035.dat
            # Datensätze\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\SID6285b_aAn_Gilbert_dampening_8.0GHz_-10.0dBm_1-2--single-1--2023-10-27--0116.dat
            # Datensätze\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\SID6285b_aAn_Gilbert_dampening_9.6GHz_-10.0dBm_1-2--single-1--2023-10-26--2309.dat
            # Plots o.ä\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\SID6285b_aAn_Gilbert_dampening_9.6GHz_-10.0dBm_1-2\
            # Datensätze\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\

# SID6285c
    # Gilbert_Kittel
        # before Titanium and before annealing
        # Datensätze\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\SID6285c_bTi_bAn_Gilbert_dampening_9.6GHz_-10.0dBm_1-2--single-1--2023-10-25--2130.dat
        # Datensätze\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\SID6285c_bTi_bAn_Gilbert_dampening_8.0GHz_-10.0dBm_1-2--single-1--2023-10-25--2359.dat
        # Datensätze\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\SID6285c_bTi_bAn_Gilbert_dampening_6.0GHz_-10.0dBm_1-2--single-1--2023-10-25--2316.dat
        # Datensätze\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\SID6285c_bTi_bAn_Gilbert_dampening_4.0GHz_-10.0dBm_1-3--single-1--2023-10-25--2237.dat
        # Plots o.ä\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\SID6285c_bTi_bAn_Gilbert_dampening_4.0GHz_-10.0dBm_1-3\
        # Datensätze\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\

        # after Titanium and before annealing
        # Datensätze\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\SID6285c_a10nmTi_bAn_Gilbert_dampening_4.0GHz_0.0dBm_1-2--single-1--2023-10-26--1939.dat
        # Datensätze\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\SID6285c_a10nmTi_bAn_Gilbert_dampening_6.0GHz_0.0dBm_1-2--single-1--2023-10-26--2022.dat
        # Datensätze\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\SID6285c_a10nmTi_bAn_Gilbert_dampening_8.0GHz_0.0dBm_1-4--single-1--2023-10-26--2115.dat
        # Datensätze\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\SID6285c_a10nmTi_bAn_Gilbert_dampening_9.6GHz_0.0dBm_1-2--single-1--2023-10-26--1849.dat
        # Plots o.ä\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\SID6285c_a10nmTi_bAn_Gilbert_dampening_9.6GHz_0.0dBm_1-2\
        # Datensätze\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\

        # after Titanium and after annealing
        # Datensätze\SID6285c\aTi_aAn\SID6285c_aTi_aAn_Gilbert_damping\SID6285c_aTi_aAn_Gilbert_dampening_4.0GHz_10.0dBm_long_scan_1-1--single-1--2023-10-30--1428.dat
        # Plots o.ä\SID6285c\aTi_aAn\SID6285c_aTi_aAn_Gilbert_damping\SID6285c_aTi_aAn_Gilbert_dampening_4.0GHz_10.0dBm_long_scan_1-1\
        # Datensätze\SID6285c\aTi_aAn\SID6285c_aTi_aAn_Gilbert_damping\

# SID6682a
    # RT-FMR
        # position scan
        # Datensätze\SID6682a\position_scans\SID6682a_position_scan_9p6GHz_0.0dBm_1-1--single-1--2025-04-16--1228.dat
        # Datensätze\SID6682a\position_scans\SID6682a_position_scan_9p6GHz_0.0dBm_1-2--single-1--2025-04-16--1343.dat
        # Datensätze\SID6682a\position_scans\SID6682a_position_scan_9p6GHz_0.0dBm_1-3--single-1--2025-04-16--1509.dat
        # Datensätze\SID6682a\position_scans\SID6682a_position_scan_9p6GHz_0.0dBm_1-4--single-1--2025-04-16--1552.dat
        # Datensätze\SID6682a\position_scans\SID6682a_position_scan_9p6GHz_0.0dBm_1-5--single-1--2025-04-16--1631.dat
        # Plots o.ä\SID6682a\position_scans\SID6682a_position_scan_9p6GHz_0.0dBm_1-1\

        # Power scans
        # Datensätze\SID6682a\P low at 9p6GHz\SID6682a_position_scan_9p6GHz_0.0dBm_1-5--single-1--2025-04-16--1631.dat
        # Datensätze\SID6682a\P_low_at_9p6GHz\SID6682a_power_scan_9p6GHz_-5.0dBm_1-2--single-1--2025-04-16--2040.dat
        # Datensätze\SID6682a\P_low_at_9p6GHz\SID6682a_power_scan_9p6GHz_-10.0dBm_1-2--single-1--2025-04-16--1802.dat
        # 

    # Janis2
        # Diff/50Ohm scans
        # Datensätze\SID6682a\Janis2\SID6682a_9p6GHz_0dBm_test--single-1--2025-04-24--1133.dat
        # Datensätze\SID6682a\Janis2\SID6682a_Diff_50Ohm_9p6GHz_0.0dBm_1-3--single-1--2025-04-24--1653.dat
        # Datensätze\SID6682a\Janis2\SID6682a_Diff_50Ohm_9p6GHz_0.0dBm_2-1--single-1--2025-04-24--1703.dat
        # Datensätze\SID6682a\Janis2\SID6682a_Diff_50Ohm_9p6GHz_0.0dBm_3-1--single-1--2025-04-24--1714.dat
        # Datensätze\SID6682a\Janis2\SID6682a_Diff_50Ohm_9p6GHz_0.0dBm_4-2--single-1--2025-04-24--2026.dat
        # Datensätze\SID6682a\Janis2\SID6682a_9p6GHz_0dBm_signal_check_2025_04_28_1-1--single-1--2025-04-28--1037.dat
        # Datensätze\SID6682a\Janis2\SID6682a_9p6GHz_0dBm_signal_check_2025_04_28_1-2--single-1--2025-04-28--1101.dat
        # Datensätze\SID6682a\Janis2\SID6682a_9p6GHz_0dBm_signal_check_2025_04_28_1-3--single-1--2025-04-28--1124.dat
        # Datensätze\SID6682a\Janis2\SID6682a_9p6GHz_0dBm_signal_check_2025_04_28_1-4--single-1--2025-04-28--1152.dat
        # Plots o.ä\SID6682a\Janis2\Diff_50Ohm\SID6682a_9p6GHz_0dBm_signal_check_2025_04_28_1-4\

        # Power scans
        # Datensätze\SID6682a\Janis2\Power\SID6682a_9p6GHz_0dBm_power_scan_1-2--single-1--2025-04-29--1234.dat
        # Datensätze\SID6682a\Janis2\Power\SID6682a_9p6GHz_-5.0dBm_power_scan_1-2--single-1--2025-04-29--1452.dat
        # Datensätze\SID6682a\Janis2\Power\SID6682a_9p6GHz_-10.0dBm_power_scan_1-3--single-1--2025-04-29--1414.dat
        # Datensätze\SID6682a\Janis2\Power\SID6682a_9p6GHz_5.0dBm_power_scan_1-2--single-1--2025-04-30--1432.dat
        # Plots o.ä\SID6682a\Janis2\Power\SID6682a_9p6GHz_5.0dBm_power_scan_1-2\

        # Gilbert_Kittel
        # Datensätze\SID6682a\Janis2\Gilbert_Kittel\SID6682a_4p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-04-30--1541.dat
        # Datensätze\SID6682a\Janis2\Gilbert_Kittel\SID6682a_5p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-04-30--1623.dat
        # Datensätze\SID6682a\Janis2\Gilbert_Kittel\SID6682a_6p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-05-02--1327.dat
        # Datensätze\SID6682a\Janis2\Gilbert_Kittel\SID6682a_7p0GHz_0p0dBm_Gilbert_Kittel_1-3--single-1--2025-05-02--1404.dat
        # Datensätze\SID6682a\Janis2\Gilbert_Kittel\SID6682a_8p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-05-02--1440.dat
        # Datensätze\SID6682a\Janis2\Gilbert_Kittel\SID6682a_9p6GHz_0p0dBm_power_scan_1-2--single-1--2025-04-29--1234.dat
        # Plots o.ä\SID6682a\Janis2\Gilbert_Kittel\two_signals\SID6682a_9p6GHz_0p0dBm_power_scan_1-2\
        # Datensätze\SID6682a\Janis2\Gilbert_Kittel\

        # modulation field strength
        # Datensätze\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_0.2Vpp_Mod_Field_1-2--single-1--2025-05-08--1334.dat
        # Datensätze\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_0.4Vpp_Mod_Field_1-2--single-1--2025-05-09--1506.dat
        # Datensätze\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_0.8Vpp_Mod_Field_1-2--single-1--2025-05-08--1646.dat
        # Datensätze\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_1.0Vpp_Mod_Field_1-2--single-1--2025-05-13--1532.dat
        # Datensätze\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_1.5Vpp_Mod_Field_1-2--single-1--2025-05-08--1536.dat
        # Datensätze\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_2.0Vpp_Mod_Field_1-2--single-1--2025-05-13--1611.dat
        # Datensätze\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_2.5Vpp_Mod_Field_1-3--single-1--2025-05-14--1720.dat
        # Datensätze\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_3.0Vpp_Mod_Field_1-3--single-1--2025-05-08--1450.dat
        # Plots o.ä\SID6682a\Janis2\Mod_Field\SID6682a_9p6GHz_0.0dBm_2.5Vpp_Mod_Field_1-3\

# SID6682b
    # Janis2
        # signal search
        # Datensätze\SID6682b\Janis2\signal_search\SID6682b_9p6GHz_0.0dBm_signal_search_1-2--single-1--2025-05-19--1532.dat
        # Datensätze\SID6682b\Janis2\signal_search\SID6682b_9p6GHz_0.0dBm_signal_search_1-4--single-1--2025-05-19--1651.dat
        # Datensätze\SID6682b\Janis2\signal_search\SID6682b_9p6GHz_0.0dBm_signal_search_1-6--single-1--2025-05-19--1738.dat
        # Datensätze\SID6682b\Janis2\signal_search\SID6682b_9p6GHz_0.0dBm_signal_search_1-7--single-1--2025-05-19--1814.dat
        # Datensätze\SID6682b\Janis2\signal_search\SID6682b_9p6GHz_0.0dBm_signal_search_1-9--single-1--2025-05-21--1758.dat
        # Datensätze\SID6682b\Janis2\signal_search\SID6682b_9p6GHz_0p0dBm_signal_search_1-11--single-1--2025-05-22--1546.dat
        # Plots o.ä.\SID6682b\Janis2\signal_search\SID6682b_9p6GHz_0p0dBm_signal_search_1-11\
    
        # Gilbert_Kittel
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\SID6682b_4p0GHz_0p0dBm_signal_search_1-3--single-1--2025-05-26--1539.dat
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\SID6682b_5p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-05-26--1828.dat
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\SID6682b_6p0GHz_0p0dBm_Gilbert_Kittel_1-4--single-1--2025-05-27--1335.dat
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\SID6682b_7p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-05-27--1515.dat
        # this scan has a garbage accuracy for a fine scan # Datensätze\SID6682b\Janis2\Gilbert_Kittel\SID6682b_8p0GHz_0p0dBm_Gilbert_Kittel_1-4--single-1--2025-05-28--1647.dat
        # used this one -># Datensätze\SID6682b\Janis2\Gilbert_Kittel\SID6682b_8p0GHz_0p0dBm_Gilbert_Kittel_1-5--single-1--2025-05-28--1718.dat
        # in this ine the signal is moved far to the left of the measurement window # Datensätze\SID6682b\Janis2\Gilbert_Kittel\SID6682b_8p0GHz_0p0dBm_Gilbert_Kittel_1-7--single-1--2025-05-30--1217.dat
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\SID6682b_9p6GHz_0p0dBm_signal_search_1-11--single-1--2025-05-22--1546.dat
        # Plots o.ä\SID6682b\Janis2\Gilbert_Kittel\SID6682b_9p6GHz_0p0dBm_signal_search_1-11\
        # Datensätze\SID6682b\Janis2\Gilbert_Kittel\

# SID6682c
    # Janis2
        # Gilbert_Kittel
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_4p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-06-19--1440.dat
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_5p0GHz_0p0dBm_Gilbert_Kittel_1-3--single-1--2025-06-19--1611.dat
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_6p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-06-20--1121.dat
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_7p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-06-20--1253.dat
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_7p5GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-07-03--1518.dat
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_8p0GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-06-20--1443.dat
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_9p6GHz_0p0dBm_Gilbert_Kittel_1-4--single-1--2025-06-19--1309.dat
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_10p5GHz_0p0dBm_Gilbert_Kittel_1-2--single-1--2025-07-03--1653.dat
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\SID6682c_11p5GHz_0p0dBm_Gilbert_Kittel_1-3--single-1--2025-07-04--1404.dat
        # Plots o.ä\SID6682c\Janis2\Gilbert_Kittel\SID6682c_11p5GHz_0p0dBm_Gilbert_Kittel_1-3\
        # Datensätze\SID6682c\Janis2\Gilbert_Kittel\

# other sets/outliers:
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_5dBm_1-1--single-1--2023-10-05--1551.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_0dBm_1-1--single-1--2023-08-16--1644.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_-20dBm_1-4--single-1--2023-08-18--1303.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_0dBm_90°to_clamp_1-3--single-1--2023-08-31--1705.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_0dBm_30°to_clamp_1-1--single-1--2023-08-31--1627.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_-5dBm_1-2--single-1--2023-08-17--1304.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_10dBm_1-1--single-1--2023-10-05--1616.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_5dBm_1-3--single-1--2023-10-05--1629.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_5dBm_1-4--single-1--2023-10-05--1634.dat
# Datensätze\SID6285a\P low dH at 9.6GHz\P_low_dH_at_9.6GHz_10dBm_1-2--single-1--2023-10-05--1626.dat

# Datensätze\SID6285a\search for one signal at 9.6GHz\search_for_one_signal_at_9.6GHz_0dBm_0°to_clamp_1-1--single-1--2023-10-04--1533.dat