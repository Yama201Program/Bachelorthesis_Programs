# Bachelorthesis_Programs
Contains all Python programs used in my Bachelorthesis, as they were used in the thesis, meaning in their latest version before handing in the thesis, if not mentioned otherwise.

"FMR-analysis-program.py" is the program I used for analysing individual or groups of FMR datasets. The program takes an input file (that has to be formatted as the two measurement setups that were used, give out their data) and performs an FMR analysis on said data.
The user of that program may choose
one of two formulas to fit for their data, which differ by one sign
whether and where to save the plots made in the analysis
the amount of signals to be analysed
how many signals are to be fitted to the current data file
wheter and where to save the results of the FMR analysis
However as the program currently stands the user may not choose whether or not to guess the rough results of the FMR-analysis/first parameters to be used by optimize.curve_fit(). I haven't yet implemented that, so user input is required here.
From line 504 onwards the program contains file directories I used for this program as they were on my computer. They may differ on yours and have no further relevance to the program itself.

"Kittel and damping analysis.py" takes result files created by "FMR-analysis-program.py" to make fits to the FMR analysis results obtained with "FMR-analysis-program.py".
These fits assume that the data was taken with the in-plane condition, as the program fits the in-plane resonance condition, also known as Kittel-equation. And the fits make use of the linear damping equation for FMR linewidths (the results from "FMR-analysis-program.py" contain HWHM linewidths)
The user may choose
wheter and where to save the plots made in the analysis
whether and where to save the results of the analysis.
From line 305 onwards the program contains file directories I used for this program as they were on my computer. They may differ on yours and have no further relevance to the program itself.

"table preparation program.py" takes result files created by "FMR-analysis-program.py" to write a text file in which a block of text is written that contains the results of the input FMR analysis results in a manner which can directly be copied into a table environment in LaTeX and compiled.
From line 93 onwards the program contains file directories I used for this program as they were on my computer. They may differ on yours and have no further relevance to the program itself.

"Chi_yy plots.py" was used to make a plot each for the real and imaginary parts of chi_{y'y'} and to test the font size changes in plots.
The program as presented here may not be the most up to date version as the position of the legend in some plots may have been changed as well as the fontsize of certain texts like a plots legend or axis texts. No other changes were made.

"Plotting program for bachelorthesis.py" was used to redo the plots that "FMR-analysis-program.py" does, but with significantly less user input and thus a lot faster.
The program as presented here may not be the most up to date version as the position of the legend in some plots may have been changed as well as the fontsize of certain texts like a plots legend or axis texts. No other changes were made.
From line 383 onwards the program contains file directories I used for this program as they were on my computer. They may differ on yours and have no further relevance to the program itself.
