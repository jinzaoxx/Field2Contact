"""Convert a metric scan to a voxel-closed, oriented 80-node surface."""

import numpy as np
import open3d as o3d
from scipy import ndimage as nd
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D


def water(v, f, pitch, old):
    src = o3d.geometry.TriangleMesh(
        o3d.utility.Vector3dVector(v), o3d.utility.Vector3iVector(f)
    )
    grid = o3d.geometry.VoxelGrid.create_from_triangle_mesh(src, pitch)
    ix = np.asarray([voxel.grid_index for voxel in grid.get_voxels()])
    pad = 7
    shape = ix.max(axis=0) + 1 + pad * 2
    shell = np.zeros(shape, dtype=bool)
    shell[tuple((ix + pad).T)] = True
    mask = nd.binary_dilation(shell, iterations=3)
    mask = nd.binary_fill_holes(mask)
    mask = nd.binary_erosion(mask, iterations=3)
    labels, n = nd.label(mask)
    if n > 1:
        mask = labels == (np.argmax(np.bincount(labels.ravel())[1:]) + 1)
    volume = nd.gaussian_filter(mask.astype("f"), 1.2)
    im = vtkImageData()
    im.SetDimensions(*shape.tolist())
    im.SetOrigin(*(grid.origin + (0.5 - pad) * pitch).tolist())
    im.SetSpacing(pitch, pitch, pitch)
    arr = numpy_to_vtk(volume.ravel(order="F"), deep=True)
    im.GetPointData().SetScalars(arr)
    alg = vtkFlyingEdges3D()
    alg.SetInputData(im)
    alg.SetValue(0, 0.5)
    alg.ComputeNormalsOff()
    alg.ComputeScalarsOff()
    alg.Update()
    surface = alg.GetOutput()
    vertices = vtk_to_numpy(surface.GetPoints().GetData()).astype(float)
    faces = (
        vtk_to_numpy(surface.GetPolys().GetConnectivityArray())
        .reshape(-1, 3)
        .astype("i4")
    )
    mesh = o3d.geometry.TriangleMesh(
        o3d.utility.Vector3dVector(vertices), o3d.utility.Vector3iVector(faces)
    )
    # Rasterized surface voxels add approximately half a pitch on each side.
    mesh.compute_vertex_normals()
    np.asarray(mesh.vertices)[:] -= 0.55 * pitch * np.asarray(mesh.vertex_normals)
    mesh.remove_degenerate_triangles()
    m = mesh.simplify_quadric_decimation(156, boundary_weight=8)
    m.remove_degenerate_triangles()
    m.remove_unreferenced_vertices()
    v = np.asarray(m.vertices).copy()
    f = np.asarray(m.triangles).copy()
    if np.einsum("ij,ij->", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])) < 0:
        f = f[:, ::-1].copy()
    a, b = linear_sum_assignment(cdist(old, v))
    order = np.r_[b, np.setdiff1d(np.arange(len(v)), b)]
    v = v[order]
    f = np.argsort(order)[f]
    return v, f
