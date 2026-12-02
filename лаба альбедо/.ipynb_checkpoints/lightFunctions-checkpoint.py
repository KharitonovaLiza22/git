import imageio.v2 as imageio
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import ndimage

ANGLE = 11.0                  
ROWS = slice(490, 885)       
COLS = slice(1145, 1300)    


def straighten(photo):
    rotated = ndimage.rotate(photo[:, :, :3].astype(float), ANGLE, reshape=False, order=1)
    return np.clip(rotated, 0, 255)


def readChannels(fileName):
    photo = straighten(imageio.imread(fileName))
    strip = photo[ROWS, COLS, :] 
    rgb = np.mean(strip, axis=1)         
    return rgb[::-1]         


def brightness(rgb):
    return 0.299 * rgb[:, 0] + 0.587 * rgb[:, 1] + 0.114 * rgb[:, 2]


def readIntensity(fileName, plotName=None, lamp="", sheet=""):
    rgb = readChannels(fileName)
    intensity = brightness(rgb)
    if plotName:
        n = np.arange(len(intensity))
        plt.figure(figsize=(8, 4.5))
        plt.plot(n, rgb[:, 0], "r", label="r")
        plt.plot(n, rgb[:, 1], "g", label="g")
        plt.plot(n, rgb[:, 2], "b", label="b")
        plt.plot(n, intensity, "k", label="I")
        plt.title("Интенсивность отражённого излучения\n%s / %s" % (lamp, sheet))
        plt.xlabel("Номер пикселя")
        plt.ylabel("Яркость")
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(plotName, dpi=200)
        plt.close()
    return intensity


def wavelengthAxis(nPixels, a, b):
    return a * np.arange(nPixels) + b


def fitToneCurve(files, exposures, saturation=245):
    series = [readChannels(f) for f in files]
    rows, rhs = [], []
    for i in range(len(series) - 1):
        k = exposures[i + 1] / exposures[i]
        v1, v2 = series[i].ravel(), series[i + 1].ravel()
        ok = (v2 < saturation) & (v1 > 5) 
        v1, v2 = v1[ok], v2[ok]
        rows.append(np.c_[v2 - k * v1, v2**2 - k * v1**2, v2**3 - k * v1**3])
    A = np.vstack(rows)
    w = 1e6
    A = np.vstack([A, w * np.array([128, 128**2, 128**3])])
    y = np.zeros(len(A)); y[-1] = w
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    return c


def toLight(v, c):
    v = np.asarray(v, dtype=float)
    return c[0] * v + c[1] * v**2 + c[2] * v**3


def readChannelsLinear(fileName, c):
    photo = straighten(imageio.imread(fileName))
    strip = toLight(photo[ROWS, COLS, :], c)
    return np.mean(strip, axis=1)[::-1]
