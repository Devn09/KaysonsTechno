"""Minimal ISO 10303-21 (STEP) reader: entities, geometry resolvers and the assembly tree.
Written for the Kaysons KJC models (AP214, B-rep solids)."""
import re
import numpy as np


class Ref(int):
    pass


class Enum(str):
    pass


class Typed:
    def __init__(self, name, args):
        self.name, self.args = name, args

    def __repr__(self):
        return f"{self.name}{self.args}"


_tok = re.compile(r"\s*(?:(#\d+)|('(?:[^']|'')*')|(\.[A-Z0-9_]+\.)|([-+]?(?:\d+\.?\d*|\.\d+)(?:[Ee][-+]?\d+)?)|([A-Z_][A-Z0-9_]*)|([(),$*]))")


def _parse_args(s, i):
    """parse a parenthesised list starting at s[i] == '('; returns (list, next index)"""
    assert s[i] == "(", s[i:i + 30]
    i += 1
    out = []
    while True:
        m = _tok.match(s, i)
        if not m:
            raise ValueError("bad token at %r" % s[i:i + 40])
        i = m.end()
        ref, string, enum, num, name, punct = m.groups()
        if ref:
            out.append(Ref(ref[1:]))
        elif string is not None:
            out.append(string[1:-1])
        elif enum:
            out.append(Enum(enum.strip(".")))
        elif num:
            out.append(float(num))
        elif name:
            j = i
            while s[j].isspace():
                j += 1
            args, i = _parse_args(s, j)
            out.append(Typed(name, args))
        elif punct == "(":
            sub, i = _parse_args(s, m.start(6))
            out.append(sub)
        elif punct == ")":
            return out, i
        elif punct in "$*":
            out.append(None)
        # commas are skipped


class Step:
    def __init__(self, path):
        text = open(path, errors="replace").read()
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
        data = text[text.index("DATA;") + 5:]
        self.e = {}       # id -> (name, args) ; complex entities -> ("&", {name: args})
        for m in re.finditer(r"#(\d+)\s*=\s*(.*?);\s*(?=#\d+\s*=|ENDSEC)", data, re.S):
            eid, body = int(m.group(1)), m.group(2).strip()
            if body.startswith("("):
                parts, i = {}, 1
                while True:
                    mm = re.compile(r"\s*([A-Z_][A-Z0-9_]*)\s*").match(body, i)
                    if not mm:
                        break
                    args, i = _parse_args(body, mm.end())
                    parts[mm.group(1)] = args
                self.e[eid] = ("&", parts)
            else:
                mm = re.match(r"([A-Z_][A-Z0-9_]*)\s*", body)
                args, _ = _parse_args(body, mm.end())
                self.e[eid] = (mm.group(1), args)
        self.by = {}
        for eid, (name, args) in self.e.items():
            if name == "&":
                for n in args:
                    self.by.setdefault(n, []).append(eid)
            else:
                self.by.setdefault(name, []).append(eid)
        self._cache = {}

    def ids(self, name):
        return self.by.get(name, [])

    def name(self, eid):
        return self.e[eid][0]

    def args(self, eid, part=None):
        name, args = self.e[eid]
        if name == "&":
            return args[part] if part else args
        return args

    # ---- geometry ----
    def point(self, eid):
        return np.array(self.args(eid)[1], float)

    def direction(self, eid):
        v = np.array(self.args(eid)[1], float)
        n = np.linalg.norm(v)
        return v / n if n else v

    def placement(self, eid):
        """AXIS2_PLACEMENT_3D -> (origin, x, y, z)"""
        if eid in self._cache:
            return self._cache[eid]
        a = self.args(eid)
        o = self.point(a[1])
        z = self.direction(a[2]) if a[2] is not None else np.array([0, 0, 1.0])
        if len(a) > 3 and a[3] is not None:
            x = self.direction(a[3])
        else:
            x = np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 1.0, 0])
        x = x - z * np.dot(x, z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        self._cache[eid] = (o, x, y, z)
        return self._cache[eid]

    def matrix(self, eid):
        o, x, y, z = self.placement(eid)
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, o
        return m

    # ---- assembly: list of (solid id, 4x4 transform, product name) ----
    def solids(self):
        reps = {}
        for n in ("SHAPE_REPRESENTATION", "ADVANCED_BREP_SHAPE_REPRESENTATION", "MANIFOLD_SURFACE_SHAPE_REPRESENTATION"):
            for i in self.ids(n):
                reps[i] = [x for x in self.args(i)[1] if isinstance(x, Ref)]
        # product name per representation
        pname = {}
        for sdr in self.ids("SHAPE_DEFINITION_REPRESENTATION"):
            pds, rep = self.args(sdr)
            try:
                pd = self.args(pds)[2]
                if self.name(pd) != "PRODUCT_DEFINITION":
                    continue
                pdf = self.args(pd)[2]
                prod = self.args(pdf)[2]
                pname[int(rep)] = self.args(prod)[0]
            except Exception:
                pass
        same, kids = {}, {}      # rep -> [rep] (same coordinates) ; parent -> [(child, T)]
        for i in self.ids("SHAPE_REPRESENTATION_RELATIONSHIP"):
            if self.name(i) == "&":
                a = self.args(i)
                r1, r2 = a["REPRESENTATION_RELATIONSHIP"][2], a["REPRESENTATION_RELATIONSHIP"][3]
                idt = a["REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION"][0]
                t = self.args(idt)
                m1, m2 = self.matrix(t[2]), self.matrix(t[3])
                kids.setdefault(int(r1), []).append((int(r2), m1, m2))
            else:
                a = self.args(i)
                same.setdefault(int(a[2]), []).append(int(a[3]))
                same.setdefault(int(a[3]), []).append(int(a[2]))
        self._rel = (reps, pname, same, kids)
        return reps, pname, same, kids
