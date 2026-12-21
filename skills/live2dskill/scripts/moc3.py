"""A small MOC3 v4.0 writer for textured triangle meshes and bilinear warps.

Wire-format reference: https://github.com/AyagamiDev/docs/blob/main/model/moc3_file_format.md
No runtime library or template model is embedded. Coordinates inside a warp
are fractions of its rectangle; root coordinates are in model units.
"""
from dataclasses import dataclass
from itertools import product
from math import prod
import re
import struct

import numpy as np


def keys(bindings):
    """The first axis varies fastest in the dense keyform table."""
    names = tuple(bindings)
    for values in product(*(bindings[key] for key in reversed(names))):
        yield dict(zip(names, reversed(values)))


@dataclass
class Drawable:
    name: str
    parent: int
    bindings: dict
    forms: list
    texture: int
    uv: np.ndarray
    indices: np.ndarray
    clips: tuple


@dataclass
class Warp:
    name: str
    parent: int
    bindings: dict
    forms: list
    nx: int
    ny: int


def _strings(names):
    raw = bytearray()
    for name in names:
        if not re.fullmatch(r'[a-zA-Z0-9_]{1,63}', name):
            raise ValueError(f'Invalid model ID: {name!r}')
        raw += name.encode('ascii').ljust(64, b'\0')
    return raw


class Rig:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.ppu = min(width, height) / 2
        self.parameters = {}
        self.warps = []
        self.meshes = []

    def parameter(self, name, low, default, high):
        if name in self.parameters or not low <= default <= high or low >= high:
            raise ValueError(f'Invalid parameter {name}')
        self.parameters[name] = (low, default, high)

    def warp(self, name, parent, bindings, nx, ny, forms):
        self._check(name, parent, bindings, forms, (nx + 1) * (ny + 1))
        self.warps.append(Warp(name, parent, bindings, forms, nx, ny))
        return len(self.warps) - 1

    def mesh(self, name, parent, bindings, forms, texture, uv, indices, clips=()):
        uv = np.asarray(uv, dtype='<f4').reshape(-1, 2)
        indices = np.asarray(indices).reshape(-1)
        if not (0 < len(uv) < 32768 and len(indices) and len(indices) % 3 == 0
                and 0 <= indices.min() <= indices.max() < len(uv)
                and np.isfinite(uv).all() and all(0 <= i < len(self.meshes) for i in clips)):
            raise ValueError(f'Bad mesh topology: {name}')
        self._check(name, parent, bindings, forms, len(uv))
        self.meshes.append(Drawable(name, parent, bindings, forms, texture, uv, indices, clips))
        return len(self.meshes) - 1

    def _check(self, name, parent, bindings, forms, n):
        if not -1 <= parent < len(self.warps) or len(forms) != prod(map(len, bindings.values())):
            raise ValueError(f'Bad parent or key count: {name}')
        for p, values in bindings.items():
            lo, _, hi = self.parameters[p]
            if (not values or values[0] < lo or values[-1] > hi
                    or not all(a < b for a, b in zip(values, values[1:]))):
                raise ValueError(f'Invalid keys for {p} on {name}')
        for opacity, xy in forms:
            if not (0 <= opacity <= 1 and xy.shape == (n, 2) and np.isfinite(xy).all()):
                raise ValueError(f'Invalid keyform: {name}')

    def encode(self):
        meshes, warps, params = self.meshes, self.warps, self.parameters
        nm, nw, np_ = len(meshes), len(warps), len(params)
        if not 0 < nm <= 1000 or not np_:
            raise ValueError('Expected 1–1000 meshes and at least one parameter')
        ids = [o.name for o in warps + meshes] + list(params) + ['PartRoot']
        if len(set(ids)) != len(ids):
            raise ValueError('Duplicate rig IDs')

        # Group key ranges by parameter, then let objects share mapping sets.
        ranges = {p: {} for p in params}
        for o in warps + meshes:
            for p, values in o.bindings.items():
                ranges[p][tuple(values)] = None
        keypoints, maps, param_rows = [], [], []
        for p, (lo, default, hi) in params.items():
            group = ranges[p]
            if not group:
                raise ValueError(f'Unused parameter: {p}')
            param_rows.append((hi, lo, default, 0, 3, len(maps), len(group)))
            for values in group:
                group[values] = len(maps)
                maps.append((len(keypoints), len(values)))
                keypoints.extend(values)

        refs, sets, set_ids = [], [(0, 0)], {(): 0}
        def mapping(obj):
            group = tuple(ranges[p][tuple(k)] for p, k in obj.bindings.items())
            if group not in set_ids:
                set_ids[group] = len(sets)
                sets.append((len(refs), len(group)))
                refs.extend(group)
            return set_ids[group]

        # Section numbers follow the column order of MOC3. Position and UV
        # offsets count floats; vertex counts count (x,y) pairs.
        sections = [b''] * 102
        def column(slot, dtype, values):
            sections[slot] = np.asarray(values, dtype='<'+dtype).tobytes()

        def columns(start, rows, types):
            for i, t in enumerate(types):
                column(start+i, t, [row[i] for row in rows])

        sections[2] = bytes(8)
        sections[3] = _strings(['PartRoot'])
        columns(4, [(0, 0, 1, 1, 1, -1)], ['i4']*6)
        column(58, 'f4', [500])

        positions = bytearray()
        def append_form(xy):
            start = len(positions)//4
            positions.extend(np.asarray(xy, dtype='<f4').tobytes())
            return start

        warp_rows, warp_data, warp_forms = [], [], []
        for i, w in enumerate(warps):
            group = mapping(w)
            warp_rows.append((group, 1, 1, 0, w.parent, 0, i))
            warp_data.append((group, len(warp_forms), len(w.forms),
                              (w.nx+1)*(w.ny+1), w.ny, w.nx))
            for alpha, xy in w.forms:
                warp_forms.append((alpha, append_form(xy)))
        sections[10] = bytes(8*nw)
        sections[11] = _strings(w.name for w in warps)
        columns(12, warp_rows, ['i4']*7)
        columns(19, warp_data, ['i4']*6)
        columns(59, warp_forms, ['f4', 'i4'])
        column(101, 'i4', [1]*nw)

        mesh_rows, forms, clips = [], [], []
        uv, tris = bytearray(), bytearray()
        for order, obj in enumerate(meshes):
            mesh_rows.append((mapping(obj), len(forms), len(obj.forms), 1, 1, 0, obj.parent,
                              obj.texture, 4, len(obj.uv), len(uv)//4,
                              len(tris)//2, len(obj.indices), len(clips), len(obj.clips)))
            uv.extend(obj.uv.tobytes())
            tris.extend(obj.indices.astype('<u2').tobytes())
            clips.extend(obj.clips)
            for alpha, xy in obj.forms:
                forms.append((alpha, order, append_form(xy)))
        for slot in range(29, 33):
            sections[slot] = bytes(8*nm)
        sections[33] = _strings(o.name for o in meshes)
        columns(34, mesh_rows, ['i4']*8 + ['u1'] + ['i4']*6)
        sections[49] = bytes(8*np_)
        sections[50] = _strings(params)
        columns(51, param_rows, ['f4']*3 + ['i4']*4)
        columns(68, forms, ['f4', 'f4', 'i4'])
        sections[71] = positions
        column(72, 'i4', refs)
        columns(73, sets, ['i4']*2)
        columns(75, maps, ['i4']*2)
        column(77, 'f4', keypoints)
        sections[78], sections[79] = uv, tris
        column(80, 'i4', clips)
        columns(81, [(0, nm, nm, nm-1, 0)], ['i4']*5)
        columns(86, [(0, i, -1) for i in range(nm)], ['i4']*3)

        counts = [1, nw, nw, 0, nm, np_, 1, len(warp_forms), 0, len(forms),
                  len(positions)//4, len(refs), len(sets), len(maps), len(keypoints),
                  len(uv)//4, len(tris)//2, len(clips), 1, nm, 0, 0, 0]
        sections[0] = struct.pack('<23I', *counts).ljust(128, b'\0')
        sections[1] = struct.pack('<5fI', self.ppu, self.width/2, self.height/2,
                                  self.width, self.height, 0)
        result = bytearray(64 + 480*4)
        struct.pack_into('<4sI', result, 0, b'MOC3', 3)
        for i, body in enumerate(sections):
            struct.pack_into('<I', result, 64+4*i, len(result))
            result.extend(body)
            result.extend(bytes(-len(result) % 64))
        return bytes(result)
