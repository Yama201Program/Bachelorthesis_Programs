# -*- coding: utf-8 -*-
"""
Created on Wed Sep  3 23:58:50 2025

@author: erik-
"""

import matplotlib.pyplot as plt
import numpy as np

mu_0 = 0.00000125663706127
j = 0 + 1j

def Chi_yy(mu_0H_0, omega, alpha, gamma, mu_0M_eff):
    '''
    function to give out values for chi_yy

    Parameters
    ----------
    H0      : float or list of floats that hold the values of the external field
    H_FMR   : TYPE
        DESCRIPTION.
    omega   : float that represents the applied rf frequency
    alpha   : float that represents the Gilbert damping constant
    gamma   : float that represents the gyromagnetic ratio

    Returns float or list of floats that represent chi_yy
    ----------
    
    '''
    B_eff = mu_0H_0 + mu_0M_eff
    mu_0H_eff = mu_0H_0
    chi_yy = (-mu_0 * (B_eff + j*alpha*(omega/gamma)))/(((omega/gamma)**2.0)-((B_eff + j*alpha*(omega/gamma))*(mu_0H_eff + j*alpha*(omega/gamma))))
    return chi_yy

Omega = np.float64(9.6)
Alpha = np.float64(0.01)
Gamma = np.float64(28.2)
mu_0m_eff = np.float64(0.163)
mu_0h_0 = []
CHI_YY = []
CHI_YY_Real = []
CHI_YY_Imaginary = []

for a in np.linspace(0.15, 0.38, 1001):
    mu_0h_0.append(a)
    CHI_YY.append(Chi_yy(a, Omega, Alpha, Gamma, mu_0m_eff))
    CHI_YY_Real.append(np.real(Chi_yy(a, Omega, Alpha, Gamma, mu_0m_eff)))
    CHI_YY_Imaginary.append(np.imag(Chi_yy(a, Omega, Alpha, Gamma, mu_0m_eff)))

plt.title("the real part of $\chi_{y'y'}$")
plt.xlabel("$\mu_{0} H_{0}\ in\ T$")
plt.ylabel("$Re(\chi_{y'y'})\ in\ 1/T$")
plt.grid(True)#many more options, than just true are possible -> see print(plt.grid.__doc__)
plt.plot(mu_0h_0, CHI_YY_Real, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$Re(\chi_{y'y'})$")
plt.legend(loc='upper left')#endless options are possible, not only different (loc)ations
plt.savefig('Plots o.ä\Re(chi_yy).png', bbox_inches = 'tight', dpi = 500)
plt.show()

plt.title("the imaginary part of $\chi_{y'y'}$")
plt.xlabel("$\mu_{0} H_{0}\ in\ T$")
plt.ylabel("$Im(\chi_{y'y'})\ in\ 1/T$")
plt.grid(True)#many more options, than just true are possible -> see print(plt.grid.__doc__)
plt.plot(mu_0h_0, CHI_YY_Imaginary, marker = "o", markersize = 2, linewidth = 1, color = "blue", label="$Im(\chi_{y'y'})$")
plt.legend(loc='lower left')#endless options are possible, not only different (loc)ations
plt.savefig('Plots o.ä\Im(chi_yy).png', bbox_inches = 'tight', dpi = 500)
plt.show()