import Rhino.Geometry as rg


class SystemItem:
    """
    Represents one MEP system slice, defined by:
    - radius of the circle (controls height)
    - clearance left/right (controls width)
    """

    def __init__(self, radius, clearance_left, clearance_right):
        self.radius = radius
        self.clearance_left = clearance_left
        self.clearance_right = clearance_right

    def get_size(self):
        """
        Returns (width, height) of the rectangle
        """
        height = self.radius * 2
        width = height + self.clearance_left + self.clearance_right
        return (width, height)


# Make class available for import
__all__ = ['SystemItem']
