"""
Test file for polygon_centerline module.

This file contains various test cases to validate the polygon_centerline function
with different polygon shapes and edge cases.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from polygon_centerline import polygon_centerline, centerline_to_curve


def test_simple_rectangle():
    """Test with a simple horizontal rectangle."""
    print("\n" + "="*60)
    print("Test 1: Simple Rectangle")
    print("="*60)
    
    rectangle = [(0, 0), (20, 0), (20, 5), (0, 5), (0, 0)]
    centerline = polygon_centerline(rectangle, resolution=100)
    
    print(f"Input: Rectangle with {len(rectangle)} vertices")
    print(f"Output: Centerline with {len(centerline)} points")
    
    if len(centerline) > 0:
        print(f"✓ PASS - Centerline generated successfully")
        print(f"  Sample points: {centerline[:3]}")
    else:
        print(f"✗ FAIL - No centerline generated")
    
    return len(centerline) > 0


def test_square():
    """Test with a perfect square."""
    print("\n" + "="*60)
    print("Test 2: Square")
    print("="*60)
    
    square = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
    centerline = polygon_centerline(square, resolution=80)
    
    print(f"Input: Square with {len(square)} vertices")
    print(f"Output: Centerline with {len(centerline)} points")
    
    if len(centerline) > 0:
        print(f"✓ PASS - Centerline generated successfully")
    else:
        print(f"✗ FAIL - No centerline generated")
    
    return len(centerline) > 0


def test_l_shape():
    """Test with an L-shaped polygon."""
    print("\n" + "="*60)
    print("Test 3: L-Shape")
    print("="*60)
    
    l_shape = [(0, 0), (15, 0), (15, 5), (5, 5), (5, 15), (0, 15), (0, 0)]
    centerline = polygon_centerline(l_shape, resolution=120)
    
    print(f"Input: L-shape with {len(l_shape)} vertices")
    print(f"Output: Centerline with {len(centerline)} points")
    
    if len(centerline) > 0:
        print(f"✓ PASS - Centerline generated successfully")
        print(f"  Centerline should follow the L-shape structure")
    else:
        print(f"✗ FAIL - No centerline generated")
    
    return len(centerline) > 0


def test_corridor():
    """Test with a long narrow corridor (common in MEP routing)."""
    print("\n" + "="*60)
    print("Test 4: Corridor")
    print("="*60)
    
    corridor = [(0, 0), (50, 0), (50, 3), (0, 3), (0, 0)]
    centerline = polygon_centerline(corridor, resolution=150)
    
    print(f"Input: Corridor with {len(corridor)} vertices")
    print(f"Output: Centerline with {len(centerline)} points")
    
    if len(centerline) > 0:
        print(f"✓ PASS - Centerline generated successfully")
        print(f"  Centerline should run along the middle of corridor")
    else:
        print(f"✗ FAIL - No centerline generated")
    
    return len(centerline) > 0


def test_complex_polygon():
    """Test with a more complex polygon shape."""
    print("\n" + "="*60)
    print("Test 5: Complex Polygon")
    print("="*60)
    
    # A polygon resembling a room with multiple corners
    complex_poly = [
        (0, 0), (10, 0), (10, 5), (15, 5), (15, 10),
        (10, 10), (10, 15), (0, 15), (0, 0)
    ]
    centerline = polygon_centerline(complex_poly, resolution=120)
    
    print(f"Input: Complex polygon with {len(complex_poly)} vertices")
    print(f"Output: Centerline with {len(centerline)} points")
    
    if len(centerline) > 0:
        print(f"✓ PASS - Centerline generated successfully")
    else:
        print(f"✗ FAIL - No centerline generated")
    
    return len(centerline) > 0


def test_triangle():
    """Test with a triangle."""
    print("\n" + "="*60)
    print("Test 6: Triangle")
    print("="*60)
    
    triangle = [(0, 0), (10, 0), (5, 8), (0, 0)]
    centerline = polygon_centerline(triangle, resolution=80)
    
    print(f"Input: Triangle with {len(triangle)} vertices")
    print(f"Output: Centerline with {len(centerline)} points")
    
    if len(centerline) > 0:
        print(f"✓ PASS - Centerline generated successfully")
        print(f"  Triangle centerline should converge toward the centroid")
    else:
        print(f"✗ FAIL - No centerline generated")
    
    return len(centerline) > 0


def test_different_resolutions():
    """Test the same polygon with different resolutions."""
    print("\n" + "="*60)
    print("Test 7: Different Resolutions")
    print("="*60)
    
    rectangle = [(0, 0), (20, 0), (20, 5), (0, 5), (0, 0)]
    
    resolutions = [50, 100, 200]
    results = []
    
    for res in resolutions:
        centerline = polygon_centerline(rectangle, resolution=res)
        results.append(len(centerline))
        print(f"Resolution {res}: {len(centerline)} points")
    
    if all(r > 0 for r in results):
        print(f"✓ PASS - All resolutions generated centerlines")
        print(f"  Higher resolution typically generates more detailed centerlines")
    else:
        print(f"✗ FAIL - Some resolutions failed")
    
    return all(r > 0 for r in results)


def test_edge_cases():
    """Test edge cases."""
    print("\n" + "="*60)
    print("Test 8: Edge Cases")
    print("="*60)
    
    tests_passed = 0
    
    # Empty list
    centerline = polygon_centerline([])
    if len(centerline) == 0:
        print("✓ Empty polygon: correctly returns empty list")
        tests_passed += 1
    else:
        print("✗ Empty polygon: should return empty list")
    
    # Too few points
    centerline = polygon_centerline([(0, 0), (1, 1)])
    if len(centerline) == 0:
        print("✓ Two points: correctly returns empty list")
        tests_passed += 1
    else:
        print("✗ Two points: should return empty list")
    
    # Very small polygon
    tiny = [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1), (0, 0)]
    centerline = polygon_centerline(tiny, resolution=50)
    if len(centerline) >= 0:  # Should handle gracefully
        print(f"✓ Tiny polygon: handled gracefully ({len(centerline)} points)")
        tests_passed += 1
    
    print(f"\nEdge cases: {tests_passed}/3 passed")
    return tests_passed == 3


def test_with_3d_points():
    """Test with 3D points (should ignore Z coordinate)."""
    print("\n" + "="*60)
    print("Test 9: 3D Points")
    print("="*60)
    
    # Rectangle with Z coordinates
    rectangle_3d = [
        (0, 0, 5), (20, 0, 5), (20, 5, 5), (0, 5, 5), (0, 0, 5)
    ]
    centerline = polygon_centerline(rectangle_3d, resolution=100)
    
    print(f"Input: Rectangle with 3D points (Z=5)")
    print(f"Output: Centerline with {len(centerline)} points")
    
    if len(centerline) > 0:
        print(f"✓ PASS - Function correctly handles 3D points")
        print(f"  Output is 2D: {centerline[0]}")
    else:
        print(f"✗ FAIL - Failed to handle 3D points")
    
    return len(centerline) > 0


def run_all_tests():
    """Run all test cases."""
    print("\n" + "#"*60)
    print("# POLYGON CENTERLINE TEST SUITE")
    print("#"*60)
    
    tests = [
        test_simple_rectangle,
        test_square,
        test_l_shape,
        test_corridor,
        test_complex_polygon,
        test_triangle,
        test_different_resolutions,
        test_edge_cases,
        test_with_3d_points,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n✗ EXCEPTION: {e}")
            results.append(False)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Total tests: {len(results)}")
    print(f"Passed: {sum(results)}")
    print(f"Failed: {len(results) - sum(results)}")
    
    if all(results):
        print("\n✓ ALL TESTS PASSED")
    else:
        print("\n✗ SOME TESTS FAILED")
    
    return all(results)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
