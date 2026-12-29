"""Classify standoff and frame returns of Low Library before touching any window plate."""
from low_parts import *
from surface import Asset
from precision import orient
from edge_class import classify
def layer(d,l):
    a=Asset(d/'staged',d/'cache',K,j(d/'index.json')[K]['base'],l,'_Win')
    return a
