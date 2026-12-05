import sys, os, time, zipfile, json
import numpy as np
from design import Design, W, H
import cam

def build(variant, outdir):
    t=time.time()
    d = Design(variant)
    n = cam.add_stitching(d)
    n -= cam.prune_vias(d)
    isl = {L: cam.find_islands(d, L) for L in ('T','B')}
    gt = cam.gerber_copper(d, 'T', isl['T'])
    gb = cam.gerber_copper(d, 'B', isl['B'])
    drl, holes = cam.excellon(d)
    rep, cu, mins = cam.verify(d, gt, gb, holes)
    print(variant, 'vias', n, 'islands', len(isl['T']), len(isl['B']), 'min clr', mins, '%.0fs'%(time.time()-t))
    for r in rep: print('  ', r)
    return d, gt, gb, drl, holes, rep, cu, isl

if __name__=='__main__' and len(sys.argv)<3:
    v = sys.argv[1] if len(sys.argv)>1 else 'A'
    build(v, 'out')

def write_all(variant):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    d, gt, gb, drl, holes, rep, cu, isl = build(variant, None)
    assert not rep, rep
    name = 'Relaisbox_UPA_v1_Var%s' % variant
    od = os.path.join('out', name); os.makedirs(od, exist_ok=True)
    files = {
        name + '-F_Cu.gtl': gt,
        name + '-B_Cu.gbl': gb,
        name + '-F_Mask.gts': cam.gerber_mask(d, 'T'),
        name + '-B_Mask.gbs': cam.gerber_mask(d, 'B'),
        name + '-F_SilkS.gto': cam.gerber_silk(d),
        name + '-Edge_Cuts.gm1': cam.gerber_outline(),
        name + '-PTH.drl': drl,
    }
    for fn, txt in files.items():
        open(os.path.join(od, fn), 'w').write(txt)
    zp = os.path.join('out', name + '_Gerber.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for fn in files: z.write(os.path.join(od, fn), fn)
    # Vorschau aus den Gerber-Daten
    silk = cam.render_gerber(files[name + '-F_SilkS.gto'])
    mask = cam.render_gerber(files[name + '-F_Mask.gts'])
    img = np.ones((cam.NY, cam.NX, 3)) * np.array([0.08, 0.32, 0.16])    # FR4 grün
    img[cu['B']] = [0.10, 0.40, 0.22]
    img[cu['T']] = [0.16, 0.55, 0.28]
    img[mask & (cu['T'] | cu['B'])] = [0.85, 0.72, 0.35]               # offene Pads (HASL)
    img[silk & ~mask] = [0.97, 0.97, 0.97]
    hm = np.zeros((cam.NY, cam.NX), bool)
    for (x, y, dd) in holes: cam.r_circle(hm, x, y, dd / 2)
    img[hm] = [0.05, 0.05, 0.05]
    for fn, ss in (('Vorschau_oben_%s.png' % variant, 1),):
        fig = plt.figure(figsize=(16, 16 * cam.H / cam.W), dpi=150)
        ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(img[::-1], extent=(0, cam.W, 0, cam.H)); ax.axis('off')
        fig.savefig(os.path.join('out', fn)); plt.close(fig)
    # Lagen einzeln (Kupfer)
    for L, col in (('T', [0.8, 0.25, 0.2]), ('B', [0.2, 0.35, 0.85])):
        im = np.ones((cam.NY, cam.NX, 3)); im[cu[L]] = col; im[hm] = 1
        fig = plt.figure(figsize=(12, 12 * cam.H / cam.W), dpi=130)
        ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(im[::-1], extent=(0, cam.W, 0, cam.H)); ax.axis('off')
        fig.savefig(os.path.join('out', 'Kupfer_%s_%s.png' % ('oben' if L == 'T' else 'unten', variant))); plt.close(fig)
    return d, zp

if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[2] == 'write':
    write_all(sys.argv[1])
