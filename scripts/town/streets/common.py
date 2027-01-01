import json,numpy as np,pickle
from scipy.interpolate import RBFInterpolator
S="/mnt/user-data/uploads/attila modding/working_models/_analyse_maisons_29dec/"
A,Bq,sm=pickle.load(open('/tmp/rues/tps.pkl','rb')); warp=RBFInterpolator(A,Bq,kernel='thin_plate_spline',smoothing=sm)
clean=np.load('/tmp/rues/paint_clean.npy'); B=json.load(open(S+'jer_map.json'))['B']
def cell(p): return np.clip(((p[:,1]+256)/2).astype(int),0,1279),np.clip(((p[:,0]+256)/2).astype(int),0,1279)
HK=('house','church','holy-sep','market','arcade','colonnade','minaret','platform_','simple-wall','high_fence','ruin_','carport','shack','tent','stand')
built_pts=np.array([(b[1],b[2]) for b in B if any(k in b[0] for k in HK) and 'fort' not in b[0]])
fort_pts=np.array([(b[1],b[2]) for b in B if 'fort' in b[0]])
