# Convierte el jinete del STL (Meshy AI, parado en pose de T) en un jinete agachado sobre el caballo:
# le pone un esqueleto simple (cadera, columna, cabeza, brazos y piernas), lo dobla en las
# articulaciones con transiciones suaves y lo separa por colores:
#   caballo/jinete_primario.mesh    chaqueta y casco (color 1 de cada número)
#   caballo/jinete_secundario.mesh  la banda cruzada y los brazaletes (color 2)
#   caballo/jinete_cara.mesh, jinete_pantalon.mesh, jinete_negro.mesh (botas, guantes y antiparras)
# Mallas en metros, mirando a +Z, con el origen en la cadera.
# Uso (desde la raíz del repo): python3 herramientas/jinete.py jinete.stl
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from malla import guardar, simplificar

d = open(sys.argv[1], 'rb').read(); n = int.from_bytes(d[80:84], 'little')
dt = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
V = np.frombuffer(d, dtype=dt, count=n, offset=84)['v'].astype(np.float64)   # z arriba, mira a -y, 75 de alto
ALTO_M = 1.65; K = ALTO_M / 75.0

# ---------- colores (en la pose de T) ----------
c = V.mean(1); x, y, z = c[:, 0], c[:, 1], c[:, 2]; ax = np.abs(x)
cls = np.full(n, 'primario', dtype=object)
cls[z < 46.5] = 'pantalon'
cls[z < 16] = 'negro'                                                  # botas
cabeza = (z > 63.2) & (ax < 6)
cls[cabeza] = 'cara'
cls[cabeza & ((z > 69.6) | ((y > 1.2) & (z > 65.5)))] = 'primario'     # casco
cls[cabeza & (z > 68.3) & (z < 70.6) & (y < -2.6)] = 'negro'           # antiparras
cls[(ax > 26.3) & (z > 50)] = 'negro'                                  # guantes
# banda cruzada en el torso: del hombro (x 8, z 60) a la cadera (x -6, z 46.5)
tor = (z > 46.5) & (z < 62.5) & (ax < 9.5)
a0, a1 = np.array([8.0, 60.5]), np.array([-6.5, 46.5]); dvec = (a1 - a0) / np.linalg.norm(a1 - a0)
rel = np.stack([x, z], 1) - a0; dist = np.abs(rel[:, 0] * dvec[1] - rel[:, 1] * dvec[0])
cls[tor & (dist < 1.9)] = 'secundario'
cls[(z > 52) & (ax > 13) & (ax < 16.3)] = 'secundario'                 # brazaletes

# ---------- esqueleto (coordenadas del STL) ----------
J = {'cad': np.array([0, 0.5, 40.0]), 'cin': np.array([0, 0.5, 46.0]), 'cue': np.array([0, 0.5, 62.5]),
     'homI': np.array([8.5, 2.5, 58.2]), 'codI': np.array([19.5, 3.2, 58.2]),
     'homD': np.array([-8.5, 2.5, 58.2]), 'codD': np.array([-19.5, 3.2, 58.2]),
     'piI': np.array([4.2, 0.5, 38.0]), 'rodI': np.array([5.0, 1.8, 20.0]),
     'piD': np.array([-4.2, 0.5, 38.0]), 'rodD': np.array([-5.0, 1.8, 20.0])}
F_ = np.array([0, -1.0, 0]); U_ = np.array([0, 0, 1.0]); X_ = np.array([1.0, 0, 0])
def nz(v): return v / np.linalg.norm(v)
def rot(a, b):
    """rotación mínima que lleva la dirección a a la b"""
    a, b = nz(a), nz(b); v = np.cross(a, b); s = np.linalg.norm(v); cc = a @ b
    if s < 1e-9: return np.eye(3)
    k = v / s; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    ang = np.arctan2(s, cc); return np.eye(3) + np.sin(ang) * Kx + (1 - np.cos(ang)) * Kx @ Kx
# pose: hacia dónde apunta cada hueso (adelante = F_, arriba = U_, afuera = X_ * lado)
R = {'cad': np.eye(3), 'col': rot(U_, nz(F_ * np.cos(np.radians(22)) + U_ * np.sin(np.radians(22)))),
     'cab': rot(U_, nz(F_ * 0.45 + U_ * 0.9))}
for s, L in ((1, 'I'), (-1, 'D')):
    R['bra' + L] = rot(X_ * s, nz(X_ * s * 0.3 + F_ * 0.55 - U_ * 0.75))
    R['ant' + L] = rot(X_ * s, nz(X_ * s * 0.02 + F_ * 0.9 - U_ * 0.35))
    R['mus' + L] = rot(-U_, nz(X_ * s * 0.5 + F_ * 0.72 - U_ * 0.42))
    R['pie' + L] = rot(-U_, nz(X_ * s * 0.22 - F_ * 0.35 - U_ * 0.9))
# posiciones nuevas de las articulaciones (cada hueso cuelga de su padre)
N = {'cad': J['cad'], 'cin': J['cin']}
N['cue'] = N['cin'] + R['col'] @ (J['cue'] - J['cin'])
for L in 'ID':
    N['hom' + L] = N['cin'] + R['col'] @ (J['hom' + L] - J['cin'])
    N['cod' + L] = N['hom' + L] + R['bra' + L] @ (J['cod' + L] - J['hom' + L])
    N['pi' + L] = J['pi' + L]
    N['rod' + L] = N['pi' + L] + R['mus' + L] @ (J['rod' + L] - J['pi' + L])
# hueso -> (rotación, articulación en reposo, articulación nueva)
H = {'cad': ('cad', 'cad'), 'col': ('col', 'cin'), 'cab': ('cab', 'cue')}
for L in 'ID':
    H['bra' + L] = ('bra' + L, 'hom' + L); H['ant' + L] = ('ant' + L, 'cod' + L)
    H['mus' + L] = ('mus' + L, 'pi' + L); H['pie' + L] = ('pie' + L, 'rod' + L)
def mover(P, hueso):
    r, j = H[hueso]; return (P - J[j]) @ R[r].T + N[j]
def paso(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- pesos suaves por vértice ----------
P = V.reshape(-1, 3); px, py, pz = P[:, 0], P[:, 1], P[:, 2]; pa = np.abs(px)
lado = np.where(px >= 0, 'I', 'D')
out = np.zeros_like(P)
brazo = (pa > 8.6) & (pz > 51)
pierna = (pz < 38.5) & ~brazo
resto = ~brazo & ~pierna
# torso y cabeza: cadera -> columna (cintura) -> cabeza (cuello)
w_col = paso(pz, 43.5, 48.5); w_cab = paso(pz, 61.5, 63.5)
Pt = mover(P, 'cad') * (1 - w_col)[:, None] + mover(P, 'col') * w_col[:, None]
Pt = Pt * (1 - w_cab)[:, None] + mover(P, 'cab') * w_cab[:, None]
out[resto] = Pt[resto]
for L, s in (('I', 1), ('D', -1)):
    m = brazo & (lado == L)
    w1 = paso(pa[m], 8.6, 11.0); w2 = paso(pa[m], 18.5, 20.5)
    Q = mover(P[m], 'col') * (1 - w1)[:, None] + mover(P[m], 'bra' + L) * w1[:, None]
    out[m] = Q * (1 - w2)[:, None] + mover(P[m], 'ant' + L) * w2[:, None]
    m = pierna & (lado == L)
    w1 = 1 - paso(pz[m], 34.0, 38.5); w2 = 1 - paso(pz[m], 18.5, 21.5)
    Q = mover(P[m], 'cad') * (1 - w1)[:, None] + mover(P[m], 'mus' + L) * w1[:, None]
    out[m] = Q * (1 - w2)[:, None] + mover(P[m], 'pie' + L) * w2[:, None]
T = out.reshape(-1, 3, 3)

# a coordenadas de Qt en metros: X = x, Y = z, Z = -y; origen en la cadera
def aQt(T):
    Q = np.empty_like(T); Q[..., 0] = T[..., 0]; Q[..., 1] = T[..., 2] - J['cad'][2]; Q[..., 2] = -(T[..., 1] - J['cad'][1])
    return Q * K
for nombre, celda in (('primario', 0.45), ('secundario', 0.45), ('cara', 0.3), ('pantalon', 0.5), ('negro', 0.4)):
    pos, nor, Fc = simplificar(aQt(T[cls == nombre]), celda * K)
    guardar(f'caballo/jinete_{nombre}.mesh', pos, nor, np.zeros((len(pos), 2)), Fc)
    print(nombre, len(pos), 'vértices', len(Fc), 'triángulos')
allQ = aQt(T).reshape(-1, 3); print('caja (m):', allQ.min(0).round(2), allQ.max(0).round(2))
