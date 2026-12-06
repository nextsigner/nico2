# Genera gradas/publico.xml: el público de las gradas (cubitos de colores) para FileInstancing.
import random
random.seed(11)
L = 5100            # largo de la pista (Carrera.qml: largo)
filas = []
for k in range(6):                      # 6 escalones
    x0 = 200 + 24 * k; alto = 12 + 16 * k
    for _ in range(1700):
        x = random.uniform(x0 + 5, x0 + 19); y = random.uniform(alto + 5, alto + 6.5); z = random.uniform(-300, L + 400)
        sx = random.uniform(0.05, 0.07); sy = random.uniform(0.09, 0.13); sz = random.uniform(0.05, 0.06)
        c = '#%02x%02x%02x' % tuple(random.randint(0x20, 0xff) for _ in range(3))
        filas.append(f'<Instance position="{x:.1f} {y:.1f} {z:.1f}" scale="{sx:.3f} {sy:.3f} {sz:.3f}" color="{c}"/>')
open('gradas/publico.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<InstanceTable>\n' + '\n'.join(filas) + '\n</InstanceTable>\n')
