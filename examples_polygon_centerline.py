"""
Example usage of the polygon_centerline function.

This file demonstrates various ways to use the polygon centerline function
for different use cases in MEP system routing and geometric analysis.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from polygon_centerline import (
    polygon_centerline,
    polygon_centerline_from_curve,
    centerline_to_curve
)


def example_1_basic_usage():
    """Basic usage with a simple polygon."""
    print("\n" + "="*60)
    print("Example 1: Basic Usage")
    print("="*60)
    
    # Define a simple rectangle
    rectangle = [(0, 0), (20, 0), (20, 5), (0, 5), (0, 0)]
    
    # Calculate centerline
    centerline = polygon_centerline(rectangle, resolution=100)
    
    print(f"Input polygon: {len(rectangle)} vertices")
    print(f"Output centerline: {len(centerline)} points")
    print(f"\nFirst few centerline points:")
    for i, pt in enumerate(centerline[:5]):
        print(f"  {i+1}. ({pt[0]:.2f}, {pt[1]:.2f})")


def example_2_corridor_routing():
    """Using centerline for corridor routing in MEP systems."""
    print("\n" + "="*60)
    print("Example 2: Corridor Routing (MEP Use Case)")
    print("="*60)
    
    # A typical building corridor
    corridor = [
        (0, 0), (50, 0), (50, 3), (50, 10), (55, 10),
        (55, 15), (45, 15), (45, 3), (0, 3), (0, 0)
    ]
    
    # Calculate centerline with higher resolution for accuracy
    centerline = polygon_centerline(corridor, resolution=150)
    
    print(f"Corridor with {len(corridor)} vertices")
    print(f"Generated routing path with {len(centerline)} points")
    print("\nThis centerline can be used to:")
    print("  - Route MEP systems through corridors")
    print("  - Plan cable trays and pipe runs")
    print("  - Ensure optimal spacing from walls")


def example_3_room_analysis():
    """Analyzing room shapes for system placement."""
    print("\n" + "="*60)
    print("Example 3: Room Shape Analysis")
    print("="*60)
    
    # An L-shaped room (common in apartments)
    l_shaped_room = [
        (0, 0), (10, 0), (10, 5), (15, 5), (15, 15),
        (0, 15), (0, 0)
    ]
    
    centerline = polygon_centerline(l_shaped_room, resolution=120)
    
    print(f"L-shaped room: {len(l_shaped_room)} vertices")
    print(f"Centerline: {len(centerline)} points")
    print("\nApplications:")
    print("  - Find optimal locations for HVAC diffusers")
    print("  - Plan sprinkler head locations")
    print("  - Analyze room circulation patterns")


def example_4_resolution_comparison():
    """Comparing different resolution settings."""
    print("\n" + "="*60)
    print("Example 4: Resolution Comparison")
    print("="*60)
    
    polygon = [(0, 0), (30, 0), (30, 8), (0, 8), (0, 0)]
    
    resolutions = [50, 100, 200]
    
    print("Same polygon with different resolutions:")
    for res in resolutions:
        centerline = polygon_centerline(polygon, resolution=res)
        print(f"  Resolution {res:3d}: {len(centerline):3d} points")
    
    print("\nGuidelines:")
    print("  - Low resolution (50-80): Fast, good for simple shapes")
    print("  - Medium resolution (100-150): Balanced, recommended default")
    print("  - High resolution (200+): More detail, slower computation")


def example_5_with_3d_coordinates():
    """Working with 3D points (common in Rhino/Grasshopper)."""
    print("\n" + "="*60)
    print("Example 5: 3D Coordinates")
    print("="*60)
    
    # Polygon on a specific floor level (Z=3.5 meters)
    polygon_3d = [
        (0, 0, 3.5),
        (25, 0, 3.5),
        (25, 12, 3.5),
        (0, 12, 3.5),
        (0, 0, 3.5)
    ]
    
    centerline = polygon_centerline(polygon_3d, resolution=100)
    
    print(f"3D polygon at Z={polygon_3d[0][2]} meters")
    print(f"Generated {len(centerline)} 2D centerline points")
    print("\nNote: Z coordinate is ignored in centerline calculation")
    print("To create 3D centerline, add desired Z value to output points")


def example_6_complex_shape():
    """Complex polygon shape."""
    print("\n" + "="*60)
    print("Example 6: Complex Polygon")
    print("="*60)
    
    # A more complex room shape
    complex_room = [
        (0, 0), (8, 0), (8, 4), (12, 4), (12, 8),
        (16, 8), (16, 12), (12, 12), (12, 16),
        (0, 16), (0, 0)
    ]
    
    centerline = polygon_centerline(complex_room, resolution=150)
    
    print(f"Complex polygon: {len(complex_room)} vertices")
    print(f"Centerline: {len(centerline)} points")
    print("\nComplex shapes result in:")
    print("  - Branched centerlines for different wings")
    print("  - Multiple path options")
    print("  - Useful for analyzing accessibility and routing options")


def example_7_integration_workflow():
    """Typical workflow integrating with other tools."""
    print("\n" + "="*60)
    print("Example 7: Integration Workflow")
    print("="*60)
    
    # Step 1: Input geometry (from design software, database, etc.)
    room_boundary = [(0, 0), (20, 0), (20, 15), (0, 15), (0, 0)]
    
    # Step 2: Calculate centerline
    centerline = polygon_centerline(room_boundary, resolution=100)
    
    # Step 3: Use centerline for analysis
    if len(centerline) > 0:
        # Find approximate center of room (midpoint of centerline)
        mid_idx = len(centerline) // 2
        center_point = centerline[mid_idx]
        
        print(f"Room boundary: {len(room_boundary)} points")
        print(f"Centerline: {len(centerline)} points")
        print(f"Approximate room center: ({center_point[0]:.2f}, {center_point[1]:.2f})")
        
        # Step 4: Export or use in further calculations
        print("\nNext steps:")
        print("  - Export centerline to CAD/BIM software")
        print("  - Use as routing guide for MEP systems")
        print("  - Calculate distances from walls")
        print("  - Analyze space utilization")


def example_8_error_handling():
    """Demonstrating error handling."""
    print("\n" + "="*60)
    print("Example 8: Error Handling")
    print("="*60)
    
    # Various invalid inputs
    test_cases = [
        ([], "Empty polygon"),
        ([(0, 0), (1, 1)], "Too few points"),
        ([(0, 0), (0, 0), (0, 0)], "Degenerate polygon"),
    ]
    
    for polygon, description in test_cases:
        centerline = polygon_centerline(polygon)
        status = "✓ Handled gracefully" if isinstance(centerline, list) else "✗ Error"
        print(f"{description}: {status} (returned {len(centerline)} points)")
    
    print("\nThe function handles invalid inputs gracefully by returning empty list")


def run_all_examples():
    """Run all examples."""
    print("\n" + "#"*60)
    print("# POLYGON CENTERLINE - USAGE EXAMPLES")
    print("#"*60)
    
    examples = [
        example_1_basic_usage,
        example_2_corridor_routing,
        example_3_room_analysis,
        example_4_resolution_comparison,
        example_5_with_3d_coordinates,
        example_6_complex_shape,
        example_7_integration_workflow,
        example_8_error_handling,
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"\n✗ Error in {example.__name__}: {e}")
    
    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60)


if __name__ == "__main__":
    run_all_examples()
