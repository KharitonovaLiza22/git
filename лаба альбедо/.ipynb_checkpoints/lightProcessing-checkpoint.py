import numpy as np
import matplotlib.pyplot as plt
import lightFunctions as light

dataPath = "data/"

peaksNm = [435.8, 487.7, 546.1, 611.6]
peaksPx = [44, 126, 217, 333]
a, b = np.polyfit(peaksPx, peaksNm, 1)     
print("lambda = %.3f * n + %.1f нм" % (a, b))

sheets = ["white", "red", "yellow", "green", "blue"]
colors = {"white": "w", "red": "r", "yellow": "gold", "green": "g", "blue": "b"}
names = {"white": "белый лист", "red": "красный лист", "yellow": "жёлтый лист",
         "green": "зелёный лист", "blue": "синий лист"}
intensity = {s: light.readIntensity(dataPath + s + "_tungsten.png") for s in sheets}
wavelength = light.wavelengthAxis(len(intensity["white"]), a, b)

plt.figure(figsize=(8, 4.6))
ax = plt.gca()
ax.set_facecolor("lightgrey")
for s in sheets:
    plt.plot(wavelength, intensity[s], colors[s], label=names[s])
plt.xlabel("Длина волны, нм")
plt.ylabel("Интенсивность")
plt.legend()
plt.savefig("intensities.png", dpi=200)
plt.close()

whiteSafe = np.maximum(intensity["white"], 1)
albedo = {s: intensity[s] / whiteSafe for s in sheets}
shown = (wavelength >= 450) & (wavelength <= 650) 

plt.figure(figsize=(8, 4.6))
ax = plt.gca()
ax.set_facecolor("lightgrey")
for s in sheets:
    plt.plot(wavelength[shown], albedo[s][shown], colors[s], label=names[s])
plt.xlabel("Длина волны, нм")
plt.ylabel("Альбедо")
plt.legend()
plt.savefig("albedos.png", dpi=200)
plt.close()

for s in sheets[1:]:
    i = np.argmax(np.where(shown, albedo[s], 0))
    print("%s: максимум альбедо %.2f при %.0f нм" % (s, albedo[s][i], wavelength[i]))

files = [dataPath + n + ".png" for n in ("lin125000", "lin250000", "lin500067", "lin1000000")]
exposures = [125000, 250000, 500067, 1000000]
c = light.fitToneCurve(files, exposures)
print("g(v) = %.3e*v + %.3e*v^2 + %.3e*v^3" % tuple(c))
lin = {s: light.brightness(light.readChannelsLinear(dataPath + s + "_tungsten.png", c)) for s in sheets}
for s in sheets[1:]:
    A = lin[s] / np.maximum(lin["white"], 1e-3)
    i = np.argmax(np.where(shown, A, 0))
    print("%s (тоновая кривая): максимум альбедо %.2f при %.0f нм" % (s, A[i], wavelength[i]))
