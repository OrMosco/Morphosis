"""
Creates dimension bars for MEP system visualization.
"""
import Rhino.Geometry as rg


def create_dimension_bars(bbox1, bbox2=None, row_clearance=0, dim_offset=-20):
    """
    Create dimension bars on the left side showing row heights and clearance.
    
    Args:
        bbox1: BoundingBox for first row
        bbox2: BoundingBox for second row (optional)
        row_clearance: Vertical spacing between rows
        dim_offset: Horizontal offset from bbox (negative = left)
    
    Returns:
        List of dimension line curves
    """
    dimensions = []
    
    # Row 1 height dimension
    row1_top = bbox1.Max.Y
    row1_bottom = bbox1.Min.Y
    dim_x = bbox1.Min.X + dim_offset
    
    # Row 1 dimension line
    dim_line1 = rg.Line(rg.Point3d(dim_x, row1_top, 0), rg.Point3d(dim_x, row1_bottom, 0))
    dimensions.append(dim_line1.ToNurbsCurve())
    
    # Row 1 extension lines
    ext1_top = rg.Line(rg.Point3d(dim_x - 2, row1_top, 0), rg.Point3d(dim_x + 2, row1_top, 0))
    ext1_bottom = rg.Line(rg.Point3d(dim_x - 2, row1_bottom, 0), rg.Point3d(dim_x + 2, row1_bottom, 0))
    dimensions.extend([ext1_top.ToNurbsCurve(), ext1_bottom.ToNurbsCurve()])
    
    # Clearance & Row 2 dimensions (if bbox2 exists)
    if bbox2 is not None:
        clearance_top = row1_bottom
        clearance_bottom = bbox2.Max.Y
        dim_x_clear = dim_x - 10
        
        # Clearance dimension
        dim_clear = rg.Line(rg.Point3d(dim_x_clear, clearance_top, 0), rg.Point3d(dim_x_clear, clearance_bottom, 0))
        dimensions.append(dim_clear.ToNurbsCurve())
        
        ext_clear_top = rg.Line(rg.Point3d(dim_x_clear - 2, clearance_top, 0), rg.Point3d(dim_x_clear + 2, clearance_top, 0))
        ext_clear_bottom = rg.Line(rg.Point3d(dim_x_clear - 2, clearance_bottom, 0), rg.Point3d(dim_x_clear + 2, clearance_bottom, 0))
        dimensions.extend([ext_clear_top.ToNurbsCurve(), ext_clear_bottom.ToNurbsCurve()])
        
        # Row 2 dimension
        row2_top = bbox2.Max.Y
        row2_bottom = bbox2.Min.Y
        dim_line2 = rg.Line(rg.Point3d(dim_x, row2_top, 0), rg.Point3d(dim_x, row2_bottom, 0))
        dimensions.append(dim_line2.ToNurbsCurve())
        
        ext2_top = rg.Line(rg.Point3d(dim_x - 2, row2_top, 0), rg.Point3d(dim_x + 2, row2_top, 0))
        ext2_bottom = rg.Line(rg.Point3d(dim_x - 2, row2_bottom, 0), rg.Point3d(dim_x + 2, row2_bottom, 0))
        dimensions.extend([ext2_top.ToNurbsCurve(), ext2_bottom.ToNurbsCurve()])
    
    return dimensions
