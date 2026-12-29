"""Recheck the actual source scene in Blender. Do not save, activate or modify the project."""
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
for ob in bpy.context.scene.objects:
 if ob.type!='MESH' or not ob.name.endswith('_Base') or 'LOD2' in ob.name:continue
 m=ob.data
 t=BVHTree.FromPolygons([v.co for v in m.vertices],[v.vertices[:]for v in m.polygons])
 for x in (-3.,3.):
    for z,sz in [(1.199,-1),(1.199,1),(5.479,-1),(5.479,1)]:
        hits=[]
        for i in range(31):
            for j in range(31):
                r=t.ray_cast(Vector((x+(i-15)*.023,-7.8+(j-15)*.023,z)),Vector((0.,0.,sz)))
                if r[0]is not None:hits.append(r[0].z)
        print('Original',ob.name,x,z,sz,len(hits),round(min(hits),6),round(max(hits),6),flush=True)
