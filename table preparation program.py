# -*- coding: utf-8 -*-
"""
Created on Sat Sep  6 17:45:22 2025

@author: Lilja-
"""

import numpy as np

UsedResultsPath = ''

UsedResultsPath = input('Please enter the filepath and name of the FMR-analysis RESULTS that you want to use for the table:\n')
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
LineWidthsError = []
PositionsError = []
SignalSizesError = []
MixingFactorsError = []
OffsetsError = []
Freq = []
FMRSignalsData = []
FMRSignalsErrors = []
PPData = []
PPErrors = []
DataSetsChecked = []
PPLWData = []
PPLWFit = []
PPLWDataError = []
PPLWFitError = []

#This block extracts the results of an anlysis from the file where those results are saved.
for b in range(2, len(ResultsDataSets)):
    FullDataLine = ResultsDataSets[b].split('|')
    if b == 2:
        SigCount = (len(FullDataLine[1].split(';')) - 1)//4
        for c in range(0, SigCount):
            LineWidths.append([])
            Positions.append([])
            SignalSizes.append([])
            MixingFactors.append([])
            LineWidthsError.append([])
            PositionsError.append([])
            SignalSizesError.append([])
            MixingFactorsError.append([])
    Freq.append(float(FullDataLine[0]))
    FMRSignalsData.append(FullDataLine[1].split(';'))
    FMRSignalsErrors.append(FullDataLine[2].split(';'))
    PPData.append(FullDataLine[3].split(';'))
    PPErrors.append(FullDataLine[4].split(';'))
    DataSetsChecked.append(FullDataLine[-1])
for d in range(len(FMRSignalsData)):        #transcribe the values of the mu_0*H_FMR-Fields and the line widths from the results of the previous analysis
    for e in range(0, SigCount):
        LineWidths[e].append(np.float64(FMRSignalsData[d][4*e]))
        Positions[e].append(np.float64(FMRSignalsData[d][(4*e)+1]))
        SignalSizes[e].append(np.float64(FMRSignalsData[d][(4*e)+2]))
        MixingFactors[e].append(np.float64(FMRSignalsData[d][(4*e)+3]))
        LineWidthsError[e].append(np.float64(FMRSignalsErrors[d][4*e]))
        PositionsError[e].append(np.float64(FMRSignalsErrors[d][(4*e)+1]))
        SignalSizesError[e].append(np.float64(FMRSignalsErrors[d][(4*e)+2]))
        MixingFactorsError[e].append(np.float64(FMRSignalsErrors[d][(4*e)+3]))
        if e == 0:
            Offsets.append(np.float64(FMRSignalsData[d][-1]))
            OffsetsError.append(np.float64(FMRSignalsErrors[d][-1]))
    PPLWData.append(float(PPData[d][2]))
    PPLWFit.append(float(PPData[d][5]))
    PPLWDataError.append(float(PPErrors[d][0]))
    PPLWFitError.append(float(PPErrors[d][1]))

PathPrepare = UsedResultsPath.split('\\')
TablePath = ''
for f in range(len(PathPrepare) - 1):
    TablePath = TablePath + PathPrepare[f] + '\\'
TablePath = TablePath + 'table_preparation_for_' + PathPrepare[-1]

Table = open(TablePath, 'w')
for g in range(0, SigCount):
    Table.write('table preparation for ' + ResultsDataSets[0] + ' Signal ' + str(g+1))
    Table.write('''$f$ in GHz & $\\mu_{0}\\Delta H$ in mT & $H_{\\mathrm{FMR}}$ in mT & Signal-size in arb.unit & $\\varepsilon$ in ° & Offset in arb. unit\\\\\n''')
    Table.write('\\hline\n')
    for h in range(0, len(Freq)):
        Table.write(str(Freq[h]) + ' & ' + str(LineWidths[g][h]) + ' \\pm ' + str(LineWidthsError[g][h]) + ' & ' + str(Positions[g][h]) + ' \\pm ' + str(PositionsError[g][h]) + ' & ' + str(SignalSizes[g][h]) + ' \\pm ' + str(SignalSizesError[g][h]) + ' & ' + str(MixingFactors[g][h]) + ' \\pm ' + str(MixingFactorsError[g][h]) + ' & ' + str(Offsets[h]) + ' \\pm ' + str(OffsetsError[h]) + ' \\\\\n')
Table.close()


# SID6285a
    # Datensätze\SID6285a\Gilbert_Kittel\FMR-results from 2025-08-18_19-33-01 for SID6285a.dat

# SID6285b bAn
    # Datensätze\SID6285b\bAn\SID6285b_bAn_Gilbert_dampening\FMR-results from 2025-08-20_17-55-52 for SID6285b_bAn.dat

# SID6285b aAn
    # Datensätze\SID6285b\aAn\SID6285b_aAn_Gilbert_dampening\FMR-results from 2025-08-20_20-59-41 for SID6285b_aAn.dat

# SID6285c bTi_bAn
    # Datensätze\SID6285c\bTi_bAn\SID6285c_bTi_bAn_Gilbert_damping\FMR-results from 2025-09-02_18-52-03 for SID6285c_bTi_bAn.dat

# SID6285c aTi_bAn
    # Datensätze\SID6285c\aTi_bAn\SID6285c_aTi_bAn_Gilbert_damping\FMR-results from 2025-09-02_14-47-21 for SID6285c_aTi_bAn.dat

# SID6682a
    # Datensätze\SID6682a\Janis2\Gilbert_Kittel\FMR-results from 2025-08-07_18-35-44 for SID6682a_one_signal.dat

# SID6682b
    # Datensätze\SID6682b\Janis2\Gilbert_Kittel\FMR-results from 2025-07-30_17-29-49 for SID6682b.dat

# SID6682c
    # Datensätze\SID6682c\Janis2\Gilbert_Kittel\FMR-results from 2025-09-02_19-20-32 for SID6682c.dat