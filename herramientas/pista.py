# Genera la pista circular y sus texturas (carpeta pista/) y el público (gradas/publico.xml).
# Uso (desde la raíz del repo): python3 herramientas/pista.py
# Medidas (las mismas que Carrera.qml): 5 carriles de 64 de ancho, del radio 740 al 1060.
# La línea de largada y llegada está en el ángulo 0 (sobre el eje +X); las gradas, afuera,
# del ángulo -55° al 55°.
import numpy as np, os, sys, random
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from malla import guardar

RIN, ROUT, ANCHO = 740, 1060, 64
RREF = 900
SEG = 512
os.makedirs('pista', exist_ok=True)


def anillo(r0, r1, y, seg=SEG, a0=0.0, a1=2 * np.pi, escU=None, escV=None):
    """Corona plana (mirando hacia arriba) entre los radios r0 y r1."""
    t = np.linspace(a0, a1, seg + 1)
    P, U = [], []
    for r in (r0, r1):
        P.append(np.stack([r * np.cos(t), np.full_like(t, y), r * np.sin(t)], 1))
        u = (r - r0) / escU if escU else np.full_like(t, 0 if r == r0 else 1)
        v = t * RREF / escV if escV else t
        U.append(np.stack([np.full_like(t, u) if np.isscalar(u) else u, v], 1))
    P = np.vstack(P); U = np.vstack(U); N = np.tile([0, 1, 0], (len(P), 1))
    m = seg + 1; i = np.arange(seg)
    F = np.vstack([np.stack([i, i + 1, m + i], 1), np.stack([i + 1, m + i + 1, m + i], 1)])
    return P, N, U, F


def pared(r, y0, y1, a0, a1, seg, adentro=True):
    """Pared vertical (cilindro) de radio r entre las alturas y0 e y1."""
    t = np.linspace(a0, a1, seg + 1)
    P = np.vstack([np.stack([r * np.cos(t), np.full_like(t, yy), r * np.sin(t)], 1) for yy in (y0, y1)])
    s = -1 if adentro else 1
    N = np.vstack([np.stack([s * np.cos(t), 0 * t, s * np.sin(t)], 1)] * 2)
    U = np.vstack([np.stack([t * r / 40, np.full_like(t, v)], 1) for v in (0, 1)])
    m = seg + 1; i = np.arange(seg)
    F = np.vstack([np.stack([i, m + i, i + 1], 1), np.stack([i + 1, m + i, m + i + 1], 1)])
    return P, N, U, F


def juntar(partes):
    P, N, U, F, off = [], [], [], [], 0
    for p, n, u, f in partes:
        P.append(p); N.append(n); U.append(u); F.append(f + off); off += len(p)
    return np.vstack(P), np.vstack(N), np.vstack(U), np.vstack(F)


# ---- asfalto (pista) ----
guardar('pista/pista.mesh', *anillo(RIN, ROUT, 0, escU=60, escV=60))
# ---- líneas blancas de los carriles (6) ----
guardar('pista/lineas.mesh', *juntar([anillo(RIN + ANCHO * k - 1.3, RIN + ANCHO * k + 1.3, 0.3) for k in range(6)]))
# ---- pianos (cordones rojos y blancos) adentro y afuera ----
guardar('pista/pianos.mesh', *juntar([anillo(RIN - 16, RIN, 0.2, escU=16, escV=40),
                                      anillo(ROUT, ROUT + 16, 0.2, escU=16, escV=40)]))
# ---- muro de afuera ----
RM = ROUT + 40
guardar('pista/muro.mesh', *juntar([pared(RM, 0, 24, 0, 2 * np.pi, SEG, True),
                                    anillo(RM, RM + 6, 24, escU=None),
                                    pared(RM + 6, 0, 24, 0, 2 * np.pi, SEG, False)]))

# ---- gradas: 6 escalones en arco, afuera, del ángulo -55° al 55° ----
A0, A1, SG = np.radians(-55), np.radians(55), 96
esc = []
for k in range(6):
    r0 = 1150 + 24 * k; alto = 12 + 16 * k
    esc.append(pared(r0, 0, alto, A0, A1, SG, True))           # frente del escalón (mira a la pista)
    esc.append(anillo(r0, r0 + 24, alto, SG, A0, A1, escU=None))  # pisada
RF = 1150 + 24 * 6
esc.append(pared(RF + 4, 0, 168, A0, A1, SG, True))             # pared de atrás
for a in (A0, A1):                                              # costados
    c, s = np.cos(a), np.sin(a)
    P = np.array([[1146 * c, 0, 1146 * s], [(RF + 4) * c, 0, (RF + 4) * s], [(RF + 4) * c, 168, (RF + 4) * s], [1146 * c, 12, 1146 * s]])
    n = np.tile([-s, 0, c], (4, 1)); esc.append((P, n, np.zeros((4, 2)), np.array([[0, 1, 2], [0, 2, 3]])))
guardar('pista/gradas.mesh', *juntar(esc))
# techo inclinado
t = np.linspace(A0, A1, SG + 1)
P = np.vstack([np.stack([r * np.cos(t), np.full_like(t, yy), r * np.sin(t)], 1) for r, yy in ((1130, 150), (RF + 10, 172))])
N = np.tile([0, 1, 0], (len(P), 1)); m = SG + 1; i = np.arange(SG)
F = np.vstack([np.stack([i, i + 1, m + i], 1), np.stack([i + 1, m + i + 1, m + i], 1)])
guardar('pista/techo.mesh', P, N, np.zeros((len(P), 2)), F)

# ---- público: cubitos de colores en los escalones (FileInstancing) ----
random.seed(11); filas = []
for k in range(6):
    r0 = 1150 + 24 * k; alto = 12 + 16 * k
    for _ in range(1100):
        a = random.uniform(A0 + 0.01, A1 - 0.01); r = random.uniform(r0 + 5, r0 + 19)
        x, z = r * np.cos(a), r * np.sin(a); y = random.uniform(alto + 5, alto + 6.5)
        sx = random.uniform(0.05, 0.07); sy = random.uniform(0.09, 0.13); sz = random.uniform(0.05, 0.06)
        col = '#%02x%02x%02x' % tuple(random.randint(0x20, 0xff) for _ in range(3))
        filas.append(f'<Instance position="{x:.1f} {y:.1f} {z:.1f}" scale="{sx:.3f} {sy:.3f} {sz:.3f}" color="{col}"/>')
open('gradas/publico.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<InstanceTable>\n' + '\n'.join(filas) + '\n</InstanceTable>\n')

# ---- texturas ----
rng = np.random.default_rng(3)
def ruido(n, sig):
    from scipy import ndimage as nd
    a = nd.gaussian_filter(rng.standard_normal((n, n)), sig, mode='wrap'); return (a - a.mean()) / a.std()
g = 0.36 + 0.035 * ruido(512, 1) + 0.03 * ruido(512, 8) + 0.06 * (rng.random((512, 512)) > 0.97)
img = np.clip(np.stack([g, g, g * 1.04], 2), 0, 1)
Image.fromarray((img * 255).astype(np.uint8)).save('pista/asfalto.jpg', quality=88)
# piano: una franja roja y una blanca a lo largo (v)
p = Image.new('RGB', (64, 128), (230, 230, 225)); ImageDraw.Draw(p).rectangle((0, 0, 63, 63), fill=(200, 30, 30))
p.save('pista/piano.png')
# números de los autos (cartel blanco con el número negro)
os.makedirs('auto', exist_ok=True)
fuente = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for n in range(1, 11):
    im = Image.new('RGB', (128, 128), (245, 245, 240)); d = ImageDraw.Draw(im)
    d.rectangle((3, 3, 124, 124), outline=(20, 20, 20), width=6)
    d.text((64, 66), str(n), font=ImageFont.truetype(fuente, 92 if n < 10 else 70), fill=(15, 15, 15), anchor='mm')
    im.save(f'auto/numero{n}.png')
print('listo')
