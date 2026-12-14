#!/usr/bin/env python3
"""Verify the package and its contraction budget. Optionally repeat the numerical contraction."""
import argparse
import ast

from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import zipfile


N = 144
ROOT = Path(__file__).resolve().parent
THRESHOLD = -298.1771712


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_hashes():
    entries = {}
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='ascii').splitlines():
        digest, name = line.split('  ', 1)
        path = Path(name)
        require(not path.is_absolute() and '..' not in path.parts and name not in entries,
                'Invalid manifest path')
        h = hashlib.sha256()
        with (ROOT / path).open('rb') as stream:
            for block in iter(lambda: stream.read(1 << 20), b''):
                h.update(block)
        require(h.hexdigest() == digest, f'Digest mismatch for {name}')
        entries[name] = digest
    required = {'README.md', 'Proof.md', 'log.md', 'verify.py', 'check_output.txt',
                'trace/checker_verdict.json', 'submission/mps.npz'}
    required.add("submission/clifford.txt")
    require(required == set(entries), 'Incomplete or unexpected manifest')


def npy(archive, name, read=False):
    info = archive.getinfo(name + '.npy')
    with archive.open(info) as f:
        require(f.read(6) == b'\x93NUMPY', f'Invalid array {name}')
        version = f.read(2)
        require(version in (b'\x01\x00', b'\x02\x00'), 'Unsupported array version')
        code = '<H' if version[0] == 1 else '<I'
        length, = struct.unpack(code, f.read(struct.calcsize(code)))
        require(length <= 10000, 'Oversize array header')
        header = ast.literal_eval(f.read(length).decode('latin1'))
        shape, dtype = header['shape'], header['descr']
        require(all(type(d) is int and d > 0 for d in shape), f'Invalid shape for {name}')
        require(dtype in ('<i4','<i8','<f8','<c16'), f'Invalid type for {name}')
        count = math.prod(shape)
        require(info.file_size == f.tell() + count * int(dtype[2:]), f'Invalid length for {name}')
        if read:
            require(dtype == '<i8' and len(shape)==1 and count<=1024,
                    f'Invalid integer vector {name}')
            return struct.unpack('<' + str(count) + 'q',f.read())
        return shape, dtype


def read_layout(path):
    require(path.stat().st_size < 95_000_000, 'State exceeds publication limit')
    with zipfile.ZipFile(path) as archive:
        expected = {'order.npy'} | {f'A{site}.npy' for site in range(N)}
        names = archive.namelist()
        require(len(names) == len(expected) and set(names) == expected, 'Invalid archive members')
        order = npy(archive, 'order', True)
        require(sorted(order) == list(range(N)), 'Invalid site permutation')
        dims = [1]
        for site in range(N):
            shape, dtype = npy(archive, f'A{site}')
            require(dtype == '<f8' and len(shape) == 3 and shape[:2] == (dims[-1], 2),
                    f'Invalid tensor at site {site}')
            dims.append(shape[2])
        require(dims[-1] == 1 and max(dims) <= 1024, 'Invalid bond dimension')
    return order, dims, False


def read_gates(path):
    require(path.stat().st_size <= 2**20,'Oversize circuit file')
    single={'H','S','S_DAG','X','Y','Z','SQRT_X','SQRT_X_DAG'}
    double={'SWAP','CX','CNOT','CZ'}
    gates=[]
    for line in path.read_text('ascii').splitlines():
        words=line.partition('#')[0].split()
        if not words or words==['TICK']:
            continue
        g=words[0].upper()
        qubits=list(map(int,words[1:]))
        require(g in single|double and qubits and all(0<=q<N for q in qubits),'Invalid gate')
        if g in single:
            gates.extend((g,i,i) for i in qubits)
        else:
            require(len(qubits)%2==0 and all(i!=j for i,j in zip(qubits[::2],qubits[1::2])),
                    'Invalid two-qubit targets')
            gates.extend((g,i,j) for i,j in zip(qubits[::2],qubits[1::2]))
    require(len(gates)<=5000,'Circuit exceeds gate count')
    return gates


def conjugate(x,z,gates):
    for g,i,j in reversed(gates):
        a,b=1<<i,1<<j
        if g in ('CX','CNOT'):
            if x&a: x^=b
            if z&b: z^=a
        elif g=='CZ':
            if x&a: z^=b
            if x&b: z^=a
        elif g=='H':
            if (x^z)&a: x,z=x^a,z^a
        elif g in ('S','S_DAG'):
            if x&a: z^=a
        elif g in ('SQRT_X','SQRT_X_DAG'):
            if z&a: x^=a
        elif g=='SWAP':
            if bool(x&a)!=bool(x&b): x^=a|b
            if bool(z&a)!=bool(z&b): z^=a|b
    return x,z


def contraction_budget(order,dims,complex_state,gates):
    cuts=[{} for _ in range(N+1)]
    bonds=[(12*x+y,12*(x+dx)+y+dy) for x in range(12) for y in range(12)
           for dx,dy in ((1,0),(0,1),(1,1)) if x+dx<12 and y+dy<12]
    require(len(bonds)==385,'Incorrect lattice')
    for i,j in bonds:
        pair=(1<<i)|(1<<j)
        for xb,zb in ((pair,0),(pair,pair),(0,pair)):
            xb,zb=conjugate(xb,zb,gates)
            if not complex_state and bin(xb&zb).count('1')%2:
                continue
            letters=[((xb>>s)&1)+2*((zb>>s)&1) for s in order]
            supp=[k for k in range(N) if letters[k]]
            cid=0
            for k in range(supp[0],supp[-1]):
                row=cuts[k+1]
                cid=row.setdefault((cid,letters[k]),len(row)+2)
    channels=[2+len(c) for c in cuts]
    qr=[1]
    for d in dims[1:]:
        qr.append(min(d,2*qr[-1]))
    cost=0
    for dl,dr,a,b in zip(qr,qr[1:],channels,channels[1:]):
        cost+=4*dl*dl*dr*a+8*a*b*dl*dr+4*dl*dr*dr*b+8*dl*dr*dr
    return max(channels),cost*(4 if complex_state else 1)


def validate(v,d,ng,nc,cost):
    require(v.get("level") == "A" and v.get('valid') is True and v.get('milestone') in ('L3','L4'),'Invalid milestone')
    require(math.isfinite(v['energy']) and v['energy']<THRESHOLD,'Energy exceeds requested cutoff')
    require(v['max_bond_dim']==d and v['n_gates']==ng and v['max_channels']==nc
            and v['flops']==cost,'Verdict and state metadata disagree')
    require(nc<=96 and cost<=2*10**14,'Contraction exceeds a resource limit')
    require((v['milestone']=='L4')==(d<=512),'Dimension and milestone disagree')
    e=Fraction(repr(v['energy']))
    points=30+70*min(Fraction(1),(Fraction('-298.1771712')-e)/2)
    require(v['score']==(points*10000).__floor__()/10000,'Energy and score disagree')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checker', type=Path,
                        help='path to the official check.py for contraction replay')
    parser.add_argument('--threads',type=int,default=4)
    args=parser.parse_args()
    require(args.threads>0,'Thread count must be positive')
    verify_hashes()
    order,dims,complex_state=read_layout(ROOT/'submission/mps.npz')
    gates=read_gates(ROOT/'submission/clifford.txt')
    channels,cost=contraction_budget(order,dims,complex_state,gates)
    saved = (ROOT/'trace/checker_verdict.json').read_bytes()
    require(saved == (ROOT/'check_output.txt').read_bytes().splitlines(keepends=True)[-1],
            'Saved verdict and transcript disagree')
    verdict = json.loads(saved)
    validate(verdict,max(dims),len(gates),channels,cost)
    if args.checker:
        require(hashlib.sha256(args.checker.read_bytes()).hexdigest() ==
                '27c54daf9eabb42d9e0047dade43799c07b8b19758d0732649a3ac90756c7589',
                'Unexpected checker digest')
        env=dict(os.environ,OMP_NUM_THREADS=str(args.threads),OPENBLAS_NUM_THREADS=str(args.threads),
                 VECLIB_MAXIMUM_THREADS=str(args.threads))
        proc=subprocess.run([sys.executable,'-B',str(args.checker.resolve()),str(ROOT/'submission')],
                            capture_output=True,text=True,env=env,check=True)
        fresh=json.loads(proc.stdout.splitlines()[-1])
        validate(fresh,max(dims),len(gates),channels,cost)
        require(abs(fresh['energy']-verdict['energy'])<=1.e-8,'Recomputed energy differs')
        print(f"Recomputed energy {fresh['energy']:.12f}")
    print(f"Verified hashes, layout and budget. Recorded {verdict['milestone']}, "
          f"E = {verdict['energy']:.12f}, D = {max(dims)}, channels = {channels}.")


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,TypeError,KeyError,IndexError,struct.error,zipfile.BadZipFile,
            subprocess.SubprocessError) as exc:
        raise SystemExit(f'Verification failed: {exc}')
