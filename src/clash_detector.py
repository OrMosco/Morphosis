"""
Polyline Clash Detector Module

Detects physical pipe clashes using 3D polyline geometry.
Supports clash detection between:
  - Main line ↔ Branch line
  - Branch line ↔ Branch line

Uses pipe radius to detect volumetric clashes, computes overlap depth,
groups nearby clashes, and determines where bends are required.
"""

import clr
clr.AddReference("RhinoCommon")
import Rhino.Geometry as rg


class PipeSegment:
    """
    Internal representation of a pipe segment.
    Decouples clash logic from Rhino geometry.
    """
    
    def __init__(self, segment_id, system_name, radius, priority, role, owner_ref, polyline_points):
        """
        Args:
            segment_id: Unique identifier for this segment
            system_name: Name of the MEP system (e.g., "Vent Bath")
            radius: Pipe radius for collision detection
            priority: System priority (lower value = higher priority)
            role: Either "main" or "branch"
            owner_ref: Tuple (system_index, branch_index or None)
            polyline_points: List of Point3d defining the segment path
        """
        self.segment_id = segment_id
        self.system_name = system_name
        self.radius = radius
        self.priority = priority
        self.role = role
        self.owner_ref = owner_ref
        self.polyline_points = polyline_points
        self.clashes = []  # Will store clash records
        
    def __repr__(self):
        return f"PipeSegment(id={self.segment_id}, system={self.system_name}, role={self.role})"


class ClashRecord:
    """
    Represents a single clash between two pipe segments.
    """
    
    def __init__(self, segment_a, segment_b, point_a, point_b, distance, overlap, param_a):
        """
        Args:
            segment_a: PipeSegment that owns this clash
            segment_b: PipeSegment clashing with segment_a
            point_a: Point3d - closest point on segment_a
            point_b: Point3d - closest point on segment_b
            distance: Minimum 3D distance between segments
            overlap: Penetration depth (radius_a + radius_b - distance)
            param_a: Parametric position along segment_a (for clustering)
        """
        self.segment_a = segment_a
        self.segment_b = segment_b
        self.point_a = point_a
        self.point_b = point_b
        self.distance = distance
        self.overlap = overlap
        self.param_a = param_a
        
    def __repr__(self):
        return f"ClashRecord(overlap={self.overlap:.2f}, seg_a={self.segment_a.segment_id}, seg_b={self.segment_b.segment_id})"


class ClashCluster:
    """
    Represents a group of nearby clashes on the same segment.
    """
    
    def __init__(self, segment, clashes):
        """
        Args:
            segment: PipeSegment that owns this cluster
            clashes: List of ClashRecord objects in this cluster
        """
        self.segment = segment
        self.clashes = clashes
        self.cluster_size = len(clashes)
        
        # Compute cluster properties
        self.max_overlap = max(c.overlap for c in clashes)
        self.worst_clash = max(clashes, key=lambda c: c.overlap)
        self.worst_clash_point = self.worst_clash.point_a
        
        # Compute cluster center (average position along segment)
        avg_param = sum(c.param_a for c in clashes) / len(clashes)
        self.cluster_center_param = avg_param
        
        # Compute 3D center point (average of clash points)
        sum_x = sum(c.point_a.X for c in clashes)
        sum_y = sum(c.point_a.Y for c in clashes)
        sum_z = sum(c.point_a.Z for c in clashes)
        self.cluster_center = rg.Point3d(
            sum_x / len(clashes),
            sum_y / len(clashes),
            sum_z / len(clashes)
        )
        
        # Parametric range of cluster
        self.param_start = min(c.param_a for c in clashes)
        self.param_end = max(c.param_a for c in clashes)
        
        # Bend decision (set by decision logic)
        self.requires_bend = False
        self.bend_reason = None
        
    def __repr__(self):
        return f"ClashCluster(seg={self.segment.segment_id}, size={self.cluster_size}, max_overlap={self.max_overlap:.2f}, bend={self.requires_bend})"


def detect_clashes(systems, config=None):
    """
    Main entry point for clash detection.
    
    Args:
        systems: List of SystemItem instances with main_line and branch_lines populated
        config: Optional dict with:
            - 'cluster_distance': Distance threshold for grouping clashes (default 2.0m)
            - 'overlap_threshold': Maximum acceptable overlap (default 5.0cm)
            - 'safety_margin': Extra clearance for bend depth (default 10.0cm)
            - 'sample_distance': Distance between sample points on curves (default 50.0cm)
    
    Returns:
        dict with:
            - 'systems': Updated list of SystemItem instances
            - 'debug_geometry': Dict of visualization geometry
            - 'debug_data': Dict of clash statistics and decisions
    """
    # Set default config values
    if config is None:
        config = {}
    
    config.setdefault('cluster_distance', 2000.0)  # 2m in mm
    config.setdefault('overlap_threshold', 50.0)   # 5cm in mm
    config.setdefault('safety_margin', 100.0)      # 10cm in mm
    config.setdefault('sample_distance', 500.0)    # 50cm in mm
    config.setdefault('generate_pipes', False)     # Phase 6: 3D pipe visualization
    
    # Phase 1: Extract pipe segments from systems
    segments = _extract_segments_from_systems(systems, config)
    
    print(f"[Clash Detector] Extracted {len(segments)} pipe segments")
    for seg in segments:
        print(f"  - {seg}")
    
    # Phase 2: Detect clashes between segments
    clash_count = _detect_segment_clashes(segments, config)
    
    print(f"[Clash Detector] Detected {clash_count} clashes")
    
    # Phase 3: Cluster clashes per segment
    all_clusters = _cluster_clashes_per_segment(segments, config)
    
    print(f"[Clash Detector] Formed {len(all_clusters)} clusters")
    for cluster in all_clusters:
        print(f"  - Cluster on segment {cluster.segment.system_name}({cluster.segment.role}) #{cluster.segment.segment_id}:")
        print(f"    Size={cluster.cluster_size}, Max overlap={cluster.max_overlap:.2f}mm, Param range={cluster.param_start:.2f}-{cluster.param_end:.2f}")
    
    # Phase 4: Apply bend decision logic
    bend_decisions = _apply_bend_decision_logic(all_clusters, config)
    
    print(f"\n[Clash Detector] Bend decisions: {bend_decisions['bends_required']} clusters require bends")
    for cluster in bend_decisions['bending_clusters']:
        print(f"  - Segment {cluster.segment.system_name}({cluster.segment.role}) #{cluster.segment.segment_id} must bend")
        print(f"    Reason: {cluster.bend_reason}")
    
    # Phase 5: Generate bend geometry
    bend_results = _generate_bend_geometry(bend_decisions['bending_clusters'], systems, config)
    
    print(f"\n[Clash Detector] Geometry generation: {bend_results['bends_applied']} bends applied successfully")
    if bend_results['failed_bends']:
        print(f"  WARNING: {len(bend_results['failed_bends'])} bends failed validation")
        for failure in bend_results['failed_bends']:
            print(f"    - Segment #{failure['segment_id']}: {failure['reason']}")
    
    # Collect debug geometry
    debug_clash_points = []
    debug_cluster_centers = []
    debug_bend_previews = bend_results['bend_preview_curves']
    debug_bend_points = bend_results['bend_points']
    debug_pipe_geometry = []
    
    for seg in segments:
        for clash in seg.clashes:
            debug_clash_points.append(clash.point_a)
    
    for cluster in all_clusters:
        debug_cluster_centers.append(cluster.cluster_center)
    
    # Phase 6: Generate 3D pipe visualization (optional)
    if config.get('generate_pipes', False):
        print(f"\n[Clash Detector] Phase 6: Generating 3D pipe geometry for visualization...")
        debug_pipe_geometry = _generate_pipe_visualization(systems)
        print(f"  Generated {len(debug_pipe_geometry)} pipe surfaces")
    
    # Prepare return structure
    result = {
        'systems': systems,  # Modified with new geometry
        'segments': segments,
        'clusters': all_clusters,
        'bend_decisions': bend_decisions,
        'bend_results': bend_results,  # Phase 5 output
        'debug_geometry': {
            'clash_points': debug_clash_points,
            'cluster_centers': debug_cluster_centers,
            'bend_previews': debug_bend_previews,
            'pipe_geometry': debug_pipe_geometry,
            'bend_points': debug_bend_points
        },
        'debug_data': {
            'total_segments': len(segments),
            'segments_by_role': _count_by_role(segments),
            'segments_by_system': _count_by_system(segments),
            'clashes_detected': clash_count,
            'clashes_by_segment': _count_clashes_by_segment(segments),
            'clusters_formed': len(all_clusters),
            'clusters_by_segment': _count_clusters_by_segment(all_clusters),
            'bends_required': bend_decisions['bends_required'],
            'bends_applied': bend_results['bends_applied'],
            'bends_failed': len(bend_results['failed_bends']),
            'bend_reasons': bend_decisions['bend_reasons']
        }
    }
    
    return result


def _extract_segments_from_systems(systems, config):
    """
    Extract PipeSegment objects from SystemItem instances.
    
    Main lines: Extract original polyline vertices from NurbsCurve (preserve corners)
    Branch lines: Extract original polyline points directly
    
    Args:
        systems: List of SystemItem instances
        config: Configuration dict
    
    Returns:
        List of PipeSegment objects
    """
    segments = []
    segment_counter = 0
    sample_distance = config['sample_distance']
    
    for sys_idx, system in enumerate(systems):
        priority = getattr(system, 'priority', 50)
        
        # Extract main line if it exists - PRESERVE ORIGINAL VERTICES
        if system.main_line is not None:
            # Try to extract original polyline points from the NurbsCurve
            points = _extract_polyline_from_curve(system.main_line)
            
            # Fallback to sampling if extraction fails
            if points is None or len(points) < 2:
                points = _sample_curve_points(system.main_line, sample_distance)
            
            if len(points) >= 2:
                segment = PipeSegment(
                    segment_id=segment_counter,
                    system_name=system.name,
                    radius=system.radius,
                    priority=priority,
                    role="main",
                    owner_ref=(sys_idx, None),
                    polyline_points=points
                )
                segments.append(segment)
                segment_counter += 1
                print(f"  Extracted main line: {system.name}, {len(points)} vertices (preserved)")
        
        # Extract branch lines if they exist - PRESERVE ORIGINAL VERTICES
        if hasattr(system, 'branch_lines') and system.branch_lines:
            for br_idx, branch_line in enumerate(system.branch_lines):
                if branch_line is None:
                    continue
                
                # Try to extract original polyline points from the NurbsCurve
                points = _extract_polyline_from_curve(branch_line)
                
                # Fallback to sampling if extraction fails
                if points is None or len(points) < 2:
                    points = _sample_curve_points(branch_line, sample_distance)
                
                if len(points) >= 2:
                    segment = PipeSegment(
                        segment_id=segment_counter,
                        system_name=system.name,
                        radius=system.radius,
                        priority=priority,
                        role="branch",
                        owner_ref=(sys_idx, br_idx),
                        polyline_points=points
                    )
                    segments.append(segment)
                    segment_counter += 1
                    print(f"  Extracted branch {br_idx}: {system.name}, {len(points)} vertices (preserved)")
    
    return segments


def _extract_polyline_from_curve(curve):
    """
    Extract original polyline vertices from a NurbsCurve.
    
    This preserves the actual corner points that define the curve,
    rather than sampling at regular intervals.
    
    Args:
        curve: Rhino.Geometry.NurbsCurve
    
    Returns:
        List of Point3d, or None if extraction fails
    """
    if curve is None:
        return None
    
    try:
        # Try to convert to polyline directly
        polyline = curve.TryGetPolyline()
        if polyline[0]:  # Success
            points = list(polyline[1])
            if len(points) >= 2:
                print(f"    Extracted {len(points)} polyline vertices from curve")
                return points
        
        # If curve is degree 1, extract edit points (these ARE the polyline vertices)
        if curve.Degree == 1:
            points = []
            for i in range(curve.Points.Count):
                cp = curve.Points[i]
                points.append(rg.Point3d(cp.Location))
            if len(points) >= 2:
                print(f"    Extracted {len(points)} control points from degree-1 curve")
                return points
        
        # For higher-degree curves, try to get greville points or sample densely
        # These approximate the shape better than uniform sampling
        domain = curve.Domain
        greville_params = []
        for i in range(curve.Points.Count):
            param = curve.GrevilleParameter(i)
            if param >= domain.Min and param <= domain.Max:
                greville_params.append(param)
        
        if len(greville_params) >= 2:
            points = [curve.PointAt(t) for t in greville_params]
            print(f"    Extracted {len(points)} Greville points from curve")
            return points
        
        # Last resort: dense sampling
        length = curve.GetLength()
        if length > 0.001:
            num_samples = max(10, int(length / 100.0))  # Sample every 10cm
            points = []
            for i in range(num_samples + 1):
                t = domain.Min + (domain.Max - domain.Min) * (i / float(num_samples))
                points.append(curve.PointAt(t))
            print(f"    Dense sampling: {len(points)} points from curve")
            return points
        
    except Exception as e:
        print(f"    Warning: Failed to extract polyline vertices: {str(e)}")
        return None
    
    return None


def _sample_curve_points(curve, sample_distance):
    """
    Sample points along a NurbsCurve at regular intervals.
    
    FALLBACK METHOD - Used only when polyline extraction fails.
    
    Args:
        curve: Rhino.Geometry.NurbsCurve
        sample_distance: Distance between sample points
    
    Returns:
        List of Point3d
    """
    if curve is None:
        return []
    
    points = []
    domain = curve.Domain
    length = curve.GetLength()
    
    if length < 0.001:  # Degenerate curve
        return []
    
    # Always include start point
    points.append(curve.PointAtStart)
    
    # Sample intermediate points
    num_samples = max(1, int(length / sample_distance))
    for i in range(1, num_samples):
        t = domain.Min + (domain.Max - domain.Min) * (i / float(num_samples))
        points.append(curve.PointAt(t))
    
    # Always include end point
    points.append(curve.PointAtEnd)
    
    print(f"    Fallback sampling: {len(points)} points at {sample_distance}mm intervals")
    
    return points


def _count_by_role(segments):
    """Count segments by role (main/branch)."""
    counts = {"main": 0, "branch": 0}
    for seg in segments:
        counts[seg.role] = counts.get(seg.role, 0) + 1
    return counts


def _count_by_system(segments):
    """Count segments by system name."""
    counts = {}
    for seg in segments:
        counts[seg.system_name] = counts.get(seg.system_name, 0) + 1
    return counts


def _count_clashes_by_segment(segments):
    """Count clashes per segment for debugging."""
    counts = {}
    for seg in segments:
        if len(seg.clashes) > 0:
            key = f"{seg.system_name} ({seg.role}) #{seg.segment_id}"
            counts[key] = len(seg.clashes)
    return counts


def _detect_segment_clashes(segments, config):
    """
    Detect clashes between all valid segment pairs.
    Valid pairs: Main ↔ Branch, Branch ↔ Branch
    Invalid pairs: Main ↔ Main (excluded per spec)
    
    Args:
        segments: List of PipeSegment objects
        config: Configuration dict
    
    Returns:
        Total number of clashes detected
    """
    clash_count = 0
    
    # Check all unique pairs
    for i in range(len(segments)):
        seg_a = segments[i]
        
        for j in range(i + 1, len(segments)):
            seg_b = segments[j]
            
            # Skip invalid pairs
            if not _is_valid_clash_pair(seg_a, seg_b):
                continue
            
            # Skip if same segment owner (can't clash with yourself)
            if seg_a.owner_ref == seg_b.owner_ref:
                continue
            
            # Detect clash between these two segments
            clash_result = _detect_polyline_clash(seg_a, seg_b)
            
            if clash_result is not None:
                # Store clash in both segments
                clash_a = ClashRecord(
                    segment_a=seg_a,
                    segment_b=seg_b,
                    point_a=clash_result['point_a'],
                    point_b=clash_result['point_b'],
                    distance=clash_result['distance'],
                    overlap=clash_result['overlap'],
                    param_a=clash_result['param_a']
                )
                
                clash_b = ClashRecord(
                    segment_a=seg_b,
                    segment_b=seg_a,
                    point_a=clash_result['point_b'],
                    point_b=clash_result['point_a'],
                    distance=clash_result['distance'],
                    overlap=clash_result['overlap'],
                    param_a=clash_result['param_b']
                )
                
                seg_a.clashes.append(clash_a)
                seg_b.clashes.append(clash_b)
                clash_count += 1
                
                print(f"  Clash: {seg_a.system_name}({seg_a.role}) ↔ {seg_b.system_name}({seg_b.role}), overlap={clash_result['overlap']:.2f}")
    
    return clash_count


def _is_valid_clash_pair(seg_a, seg_b):
    """
    Check if two segments form a valid clash pair.
    
    Valid:
        - Main ↔ Branch
        - Branch ↔ Branch
    
    Invalid:
        - Main ↔ Main (excluded per spec)
    """
    # Both are main lines - invalid
    if seg_a.role == "main" and seg_b.role == "main":
        return False
    
    return True


def _detect_polyline_clash(seg_a, seg_b):
    """
    Detect clash between two polyline segments.
    
    A clash exists if:
        minimum_3D_distance < (radius_A + radius_B)
    
    Excludes clashes at branch endpoints (start/end points) to avoid
    false positives at connection points.
    
    Args:
        seg_a: PipeSegment
        seg_b: PipeSegment
    
    Returns:
        Dict with clash data if clash exists, None otherwise:
        {
            'point_a': Point3d - closest point on seg_a
            'point_b': Point3d - closest point on seg_b
            'distance': float - minimum 3D distance
            'overlap': float - penetration depth
            'param_a': float - parametric position along seg_a (0.0 to 1.0)
            'param_b': float - parametric position along seg_b (0.0 to 1.0)
        }
    """
    min_dist = float('inf')
    best_result = None
    
    points_a = seg_a.polyline_points
    points_b = seg_b.polyline_points
    
    # Get branch endpoints for exclusion (1mm erancetol)
    endpoint_tolerance = 0.01
    
    # Check if segment A is a branch
    is_a_branch = (seg_a.role == "branch")
    a_start = points_a[0] if is_a_branch else None
    a_end = points_a[-1] if is_a_branch else None
    
    # Check if segment B is a branch
    is_b_branch = (seg_b.role == "branch")
    b_start = points_b[0] if is_b_branch else None
    b_end = points_b[-1] if is_b_branch else None
    
    # Check distance between all line segment pairs
    for i in range(len(points_a) - 1):
        line_a_start = points_a[i]
        line_a_end = points_a[i + 1]
        
        for j in range(len(points_b) - 1):
            line_b_start = points_b[j]
            line_b_end = points_b[j + 1]
            
            # Compute closest points between two line segments
            result = _closest_points_between_segments(
                line_a_start, line_a_end,
                line_b_start, line_b_end
            )
            
            # Skip if clash point is at branch A's start or end point
            if is_a_branch and a_start and a_end:
                if (result['point_a'].DistanceTo(a_start) < endpoint_tolerance or 
                    result['point_a'].DistanceTo(a_end) < endpoint_tolerance):
                    continue
            
            # Skip if clash point is at branch B's start or end point
            if is_b_branch and b_start and b_end:
                if (result['point_b'].DistanceTo(b_start) < endpoint_tolerance or 
                    result['point_b'].DistanceTo(b_end) < endpoint_tolerance):
                    continue
            
            if result['distance'] < min_dist:
                min_dist = result['distance']
                
                # Compute parametric position along entire polyline
                param_a = (i + result['t_a']) / (len(points_a) - 1)
                param_b = (j + result['t_b']) / (len(points_b) - 1)
                
                best_result = {
                    'point_a': result['point_a'],
                    'point_b': result['point_b'],
                    'distance': result['distance'],
                    'param_a': param_a,
                    'param_b': param_b
                }
    
    # Check if this is a clash
    threshold = seg_a.radius + seg_b.radius
    
    if min_dist < threshold:
        best_result['overlap'] = threshold - min_dist
        return best_result
    
    return None


def _closest_points_between_segments(p1, p2, q1, q2):
    """
    Compute closest points between two 3D line segments.
    
    Args:
        p1, p2: Point3d - endpoints of segment A
        q1, q2: Point3d - endpoints of segment B
    
    Returns:
        Dict with:
            'point_a': Point3d on segment A
            'point_b': Point3d on segment B
            'distance': float - distance between them
            't_a': float (0-1) - parameter along segment A
            't_b': float (0-1) - parameter along segment B
    """
    # Direction vectors
    u = rg.Vector3d(p2.X - p1.X, p2.Y - p1.Y, p2.Z - p1.Z)
    v = rg.Vector3d(q2.X - q1.X, q2.Y - q1.Y, q2.Z - q1.Z)
    w = rg.Vector3d(p1.X - q1.X, p1.Y - q1.Y, p1.Z - q1.Z)
    
    a = u * u  # dot product u·u
    b = u * v  # dot product u·v
    c = v * v  # dot product v·v
    d = u * w  # dot product u·w
    e = v * w  # dot product v·w
    
    denom = a * c - b * b
    
    # Default to segment endpoints
    t_a = 0.0
    t_b = 0.0
    
    # Compute parameters for closest points
    if abs(denom) < 1e-10:
        # Segments are parallel
        t_a = 0.0
        t_b = (b > c) and (d / b) or (e / c) if c > 0 else 0.0
    else:
        t_a = (b * e - c * d) / denom
        t_b = (a * e - b * d) / denom
    
    # Clamp to [0, 1] to stay within segments
    t_a = max(0.0, min(1.0, t_a))
    t_b = max(0.0, min(1.0, t_b))
    
    # Compute actual closest points
    point_a = rg.Point3d(
        p1.X + t_a * u.X,
        p1.Y + t_a * u.Y,
        p1.Z + t_a * u.Z
    )
    
    point_b = rg.Point3d(
        q1.X + t_b * v.X,
        q1.Y + t_b * v.Y,
        q1.Z + t_b * v.Z
    )
    
    distance = point_a.DistanceTo(point_b)
    
    return {
        'point_a': point_a,
        'point_b': point_b,
        'distance': distance,
        't_a': t_a,
        't_b': t_b
    }


def _cluster_clashes_per_segment(segments, config):
    """
    Group clashes on each segment into clusters based on proximity.
    
    Clustering rule: Clashes within cluster_distance (default 2m) along
    the same segment belong to the same cluster.
    
    Args:
        segments: List of PipeSegment objects
        config: Configuration dict with 'cluster_distance'
    
    Returns:
        List of ClashCluster objects
    """
    all_clusters = []
    cluster_distance = config['cluster_distance']
    
    for seg in segments:
        if len(seg.clashes) == 0:
            continue
        
        # Sort clashes by parametric position along segment
        sorted_clashes = sorted(seg.clashes, key=lambda c: c.param_a)
        
        # Compute actual 3D length of segment for distance calculation
        seg_length = _compute_polyline_length(seg.polyline_points)
        
        # Group into clusters
        current_cluster = [sorted_clashes[0]]
        
        for i in range(1, len(sorted_clashes)):
            prev_clash = sorted_clashes[i - 1]
            curr_clash = sorted_clashes[i]
            
            # Compute distance along segment between clashes
            param_diff = curr_clash.param_a - prev_clash.param_a
            distance_along_segment = param_diff * seg_length
            
            if distance_along_segment <= cluster_distance:
                # Add to current cluster
                current_cluster.append(curr_clash)
            else:
                # Start new cluster
                if len(current_cluster) > 0:
                    cluster = ClashCluster(seg, current_cluster)
                    all_clusters.append(cluster)
                current_cluster = [curr_clash]
        
        # Add final cluster
        if len(current_cluster) > 0:
            cluster = ClashCluster(seg, current_cluster)
            all_clusters.append(cluster)
    
    return all_clusters


def _compute_polyline_length(points):
    """
    Compute total length of a polyline.
    
    Args:
        points: List of Point3d
    
    Returns:
        Total length in mm
    """
    if len(points) < 2:
        return 0.0
    
    total_length = 0.0
    for i in range(len(points) - 1):
        total_length += points[i].DistanceTo(points[i + 1])
    
    return total_length


def _count_clusters_by_segment(clusters):
    """
    Count clusters per segment for debugging.
    
    Args:
        clusters: List of ClashCluster objects
    
    Returns:
        Dict mapping segment description to cluster count
    """
    counts = {}
    for cluster in clusters:
        seg = cluster.segment
        key = f"{seg.system_name} ({seg.role}) #{seg.segment_id}"
        counts[key] = counts.get(key, 0) + 1
    return counts


def _apply_bend_decision_logic(clusters, config):
    """
    Determine which clusters require bends based on decision rules.
    
    Enhanced with mutual exclusion: prevents both segments from bending
    for the same clash by processing in priority order.
    
    Rules (a segment must bend if ANY of these is true):
    1. cluster_size >= 3
    2. segment priority is LOWER (higher number) than any conflicting segment
    3. max_overlap exceeds overlap_threshold
    
    Args:
        clusters: List of ClashCluster objects
        config: Configuration dict with 'overlap_threshold'
    
    Returns:
        Dict with:
            'bends_required': int - count of clusters requiring bends
            'bending_clusters': List of clusters that require bends
            'bend_reasons': Dict mapping segment to list of reasons
    """
    overlap_threshold = config['overlap_threshold']
    bending_clusters = []
    bend_reasons = {}
    segments_already_bending = set()
    
    # Sort clusters by priority: higher priority (lower number) decides first
    # This ensures important systems stay in place while flexible ones bend
    sorted_clusters = sorted(clusters, key=lambda c: c.segment.priority)
    
    for cluster in sorted_clusters:
        segment = cluster.segment
        
        # Check if any conflicting segment is already bending
        conflicting_segments = {clash.segment_b for clash in cluster.clashes}
        conflicting_segment_ids = {seg.segment_id for seg in conflicting_segments}
        
        if conflicting_segment_ids & segments_already_bending:
            # Other segment is handling this clash - skip
            print(f"  [Skip] Segment {segment.system_name}({segment.role}) #{segment.segment_id} - conflict resolved by other segment")
            continue
        
        reasons = []
        
        # Rule 1: Cluster size >= 3
        if cluster.cluster_size >= 6:
            reasons.append(f"Large cluster (size={cluster.cluster_size})")
        
        # Rule 2: Priority hierarchy - check if segment has lower priority than any conflicting segment
        segment_priority = segment.priority
        conflicting_priorities = []
        
        for clash in cluster.clashes:
            # Get the other segment in the clash
            other_seg = clash.segment_b
            conflicting_priorities.append((other_seg.priority, other_seg.system_name))
        
        # Check if any conflicting segment has HIGHER priority (lower number)
        higher_priority_segments = [name for pri, name in conflicting_priorities if pri < segment_priority]
        if higher_priority_segments:
            reasons.append(f"Lower priority than: {', '.join(set(higher_priority_segments))}")
        
        # Rule 3: Max overlap exceeds threshold
        if cluster.max_overlap > overlap_threshold:
            reasons.append(f"Excessive overlap ({cluster.max_overlap:.2f}mm > {overlap_threshold:.2f}mm)")
        
        # Make decision
        if len(reasons) > 0:
            cluster.requires_bend = True
            cluster.bend_reason = "; ".join(reasons)
            bending_clusters.append(cluster)
            segments_already_bending.add(segment.segment_id)
            
            seg_key = f"{segment.system_name} ({segment.role}) #{segment.segment_id}"
            if seg_key not in bend_reasons:
                bend_reasons[seg_key] = []
            bend_reasons[seg_key].append(cluster.bend_reason)
    
    return {
        'bends_required': len(bending_clusters),
        'bending_clusters': bending_clusters,
        'bend_reasons': bend_reasons
    }


def _generate_bend_geometry(bending_clusters, systems, config):
    """
    Generate actual bend geometry for clusters that require bends.
    
    Phase 5: Creates new polyline geometry with 90° bends to pass under clashes.
    
    Args:
        bending_clusters: List of ClashCluster objects requiring bends
        systems: List of SystemItem instances
        config: Configuration dict
    
    Returns:
        Dict with:
            'bends_applied': int - count of successful bends
            'failed_bends': List of failure records
            'bend_preview_curves': List of NurbsCurve for visualization
            'bend_points': List of Point3d - all bend control points for debugging
    """
    bends_applied = 0
    failed_bends = []
    bend_preview_curves = []
    all_bend_points = []  # Collect all bend points for debugging
    
    for cluster in bending_clusters:
        try:
            # Generate new polyline with bend
            bend_result = _create_bend_for_cluster(cluster, config)
            
            if bend_result['success']:
                # Replace geometry in SystemItem
                _apply_bend_to_system(cluster.segment, bend_result['new_points'], systems)
                bends_applied += 1
                
                # Create preview curve
                if bend_result['new_points']:
                    polyline = rg.Polyline(bend_result['new_points'])
                    bend_preview_curves.append(polyline.ToNurbsCurve())
                    
                    # Collect bend control points for visualization
                    all_bend_points.extend(bend_result['new_points'])
            else:
                failed_bends.append({
                    'segment_id': cluster.segment.segment_id,
                    'reason': bend_result['error']
                })
        
        except Exception as e:
            failed_bends.append({
                'segment_id': cluster.segment.segment_id,
                'reason': f"Exception: {str(e)}"
            })
    
    print(f"\n[Bend Geometry] Collected {len(all_bend_points)} bend control points for visualization")
    
    return {
        'bends_applied': bends_applied,
        'failed_bends': failed_bends,
        'bend_preview_curves': bend_preview_curves,
        'bend_points': all_bend_points
    }


def _create_bend_for_cluster(cluster, config):
    """
    Create bend geometry for a single cluster.

    Preserves ALL original polyline vertices and inserts bend geometry at the correct location.
    The bend ONLY ADDS vertices - original vertices are never removed.

    Intermediate vertices between entry and exit are lowered to Z_down to pass under clashes.

    Follows Phase 5 specification:
    1. Entry point: R_self * 3 before first clash (OR at branch start if distance < 30cm)
    2. Drop depth: (R_max_other * 2) + R_self (full diameter clearance)
    3. Horizontal pass under cluster (following original path geometry)
    4. Exit point: R_self * 3 after last clash (OR at branch end if distance < 30cm)
    5. Rise back to original elevation

    Args:
        cluster: ClashCluster object
        config: Configuration dict

    Returns:
        Dict with 'success': bool, 'new_points': List[Point3d], 'error': str
    """
    segment = cluster.segment
    points = segment.polyline_points
    R_self = segment.radius

    if len(points) < 2:
        return {'success': False, 'error': 'Segment too short'}

    # Get branch starting point and end point
    branch_start = points[0]
    branch_end = points[-1]
    original_z = branch_start.Z

    # Constants
    ENTRY_OFFSET = R_self * 3
    EXIT_OFFSET = R_self * 3
    DISTANCE_THRESHOLD = 1.0  # 30cm in mm

    # Step 1: Find first and last clash points
    first_clash = cluster.clashes[0]
    last_clash = cluster.clashes[-1]

    first_clash_point = first_clash.point_a
    last_clash_point = last_clash.point_a

    # Find segment direction at first clash (for entry offset)
    first_clash_segment_idx = _find_segment_index_for_point(first_clash_point, points)
    if first_clash_segment_idx >= 0 and first_clash_segment_idx < len(points) - 1:
        local_start = points[first_clash_segment_idx]
        local_end = points[first_clash_segment_idx + 1]
        entry_direction = rg.Vector3d(
            local_end.X - local_start.X,
            local_end.Y - local_start.Y,
            0
        )
    else:
        entry_direction = rg.Vector3d(
            points[-1].X - points[0].X,
            points[-1].Y - points[0].Y,
            0
        )

    if entry_direction.Length < 0.001:
        return {'success': False, 'error': 'Cannot determine entry segment direction'}

    entry_direction.Unitize()

    # Find segment direction at last clash (for exit offset)
    last_clash_segment_idx = _find_segment_index_for_point(last_clash_point, points)
    if last_clash_segment_idx >= 0 and last_clash_segment_idx < len(points) - 1:
        local_start = points[last_clash_segment_idx]
        local_end = points[last_clash_segment_idx + 1]
        exit_direction = rg.Vector3d(
            local_end.X - local_start.X,
            local_end.Y - local_start.Y,
            0
        )
    else:
        exit_direction = rg.Vector3d(
            points[-1].X - points[0].X,
            points[-1].Y - points[0].Y,
            0
        )

    if exit_direction.Length < 0.001:
        return {'success': False, 'error': 'Cannot determine exit segment direction'}

    exit_direction.Unitize()

    # Measure horizontal distances
    horizontal_distance_to_first = ((first_clash_point.X - branch_start.X)**2 +
                                    (first_clash_point.Y - branch_start.Y)**2)**0.5

    horizontal_distance_to_end = ((branch_end.X - last_clash_point.X)**2 +
                                  (branch_end.Y - last_clash_point.Y)**2)**0.5

    print(f"\n[Bend Measurement] Segment {segment.system_name}({segment.role}) #{segment.segment_id}:")
    print(f"  Original polyline: {len(points)} vertices")
    print(f"  Branch start: ({branch_start.X:.1f}, {branch_start.Y:.1f}, {branch_start.Z:.1f})")
    print(f"  First clash:  ({first_clash_point.X:.1f}, {first_clash_point.Y:.1f})")
    print(f"  Last clash:   ({last_clash_point.X:.1f}, {last_clash_point.Y:.1f})")
    print(f"  Branch end:   ({branch_end.X:.1f}, {branch_end.Y:.1f}, {branch_end.Z:.1f})")
    print(f"  Distance start -> first clash: {horizontal_distance_to_first:.2f}mm")
    print(f"  Distance last clash -> end:    {horizontal_distance_to_end:.2f}mm")
    print(f"  Entry direction: ({entry_direction.X:.3f}, {entry_direction.Y:.3f}, {entry_direction.Z:.3f})")
    print(f"  Exit direction:  ({exit_direction.X:.3f}, {exit_direction.Y:.3f}, {exit_direction.Z:.3f})")

    # Step 2: Compute drop depth
    R_max_other = 0.0
    for clash in cluster.clashes:
        R_max_other = max(R_max_other, clash.segment_b.radius)

    DROP_DEPTH = R_max_other * 2.0 + R_self
    Z_down = original_z - DROP_DEPTH

    print(f"  Drop depth: {DROP_DEPTH:.2f}mm, Z_down: {Z_down:.2f}")

    # Step 3: Determine entry and exit points and their insertion indices
    if horizontal_distance_to_first < DISTANCE_THRESHOLD:
        # Bend starts at first vertex
        entry_insert_index = 0
        P_entry = points[0]
        print(f"  Decision: Drop at branch start (index 0)")
    else:
        # Bend starts before first clash - find insertion point
        P_entry = rg.Point3d(
            first_clash_point.X - entry_direction.X * ENTRY_OFFSET,
            first_clash_point.Y - entry_direction.Y * ENTRY_OFFSET,
            original_z
        )
        entry_insert_index = _find_insertion_index(P_entry, points)
        print(f"  Decision: Drop before clash (insert at index {entry_insert_index})")

    if horizontal_distance_to_end < DISTANCE_THRESHOLD:
        # Bend ends at last vertex
        exit_insert_index = len(points) - 1
        P_exit = points[-1]
        print(f"  Decision: Rise at branch end (index {exit_insert_index})")
    else:
        # Bend ends after last clash - find insertion point
        exit_x = last_clash_point.X + exit_direction.X * EXIT_OFFSET
        exit_y = last_clash_point.Y + exit_direction.Y * EXIT_OFFSET
        P_exit = rg.Point3d(exit_x, exit_y, original_z)
        exit_insert_index = _find_insertion_index(P_exit, points)
        print(f"  Decision: Rise after clash (insert at index {exit_insert_index})")

    # Step 4: Build new polyline - PRESERVE ALL ORIGINAL VERTICES
    new_points = []

    print(f"\n  [Building new polyline]")

    # Phase 1: Add all original vertices BEFORE entry point
    for i in range(entry_insert_index + 1):
        new_points.append(points[i])
        print(f"    Added original vertex [{i}]: ({points[i].X:.1f}, {points[i].Y:.1f}, {points[i].Z:.1f})")

    # Phase 2: Add ENTRY point (if not already at a vertex)
    if P_entry.DistanceTo(points[entry_insert_index]) > 0.1:
        new_points.append(P_entry)
        print(f"    Added ENTRY point: ({P_entry.X:.1f}, {P_entry.Y:.1f}, {P_entry.Z:.1f})")

    # Phase 3: Add DOWN point (vertical drop)
    P_down = rg.Point3d(P_entry.X, P_entry.Y, Z_down)
    new_points.append(P_down)
    print(f"    Added DOWN point: ({P_down.X:.1f}, {P_down.Y:.1f}, {P_down.Z:.1f})")

    # Phase 4: Add ALL intermediate vertices at LOWERED Z
    # These vertices are in the clash zone and need to pass under
    for i in range(entry_insert_index + 1, exit_insert_index):
        pt_lowered = rg.Point3d(points[i].X, points[i].Y, Z_down)
        new_points.append(pt_lowered)
        print(f"    Added lowered vertex [{i}]: ({pt_lowered.X:.1f}, {pt_lowered.Y:.1f}, {pt_lowered.Z:.1f}) [original Z: {points[i].Z:.1f}]")

    # Phase 5: Add UNDER point (horizontal end point at Z_down, before rise)
    P_under = rg.Point3d(P_exit.X, P_exit.Y, Z_down)
    new_points.append(P_under)
    print(f"    Added UNDER point: ({P_under.X:.1f}, {P_under.Y:.1f}, {P_under.Z:.1f})")

    # Phase 6: Add UP point (vertical rise)
    new_points.append(P_exit)
    print(f"    Added UP point: ({P_exit.X:.1f}, {P_exit.Y:.1f}, {P_exit.Z:.1f})")

    # Phase 7: Add all remaining original vertices AFTER exit point
    for i in range(exit_insert_index + 1, len(points)):
        new_points.append(points[i])
        print(f"    Added original vertex [{i}]: ({points[i].X:.1f}, {points[i].Y:.1f}, {points[i].Z:.1f})")

    # Remove consecutive duplicates
    cleaned_points = [new_points[0]]
    for i in range(1, len(new_points)):
        if new_points[i].DistanceTo(cleaned_points[-1]) > 0.1:
            cleaned_points.append(new_points[i])

    # Validation
    if len(cleaned_points) < 2:
        return {'success': False, 'error': 'Invalid polyline after bend insertion'}

    print(f"\n  [Summary]")
    print(f"    Original polyline: {len(points)} vertices")
    print(f"    New polyline: {len(cleaned_points)} vertices")
    print(f"    Vertices added: {len(cleaned_points) - len(points)}")
    print(f"    Vertices before entry: {entry_insert_index + 1}")
    print(f"    Vertices lowered (clash zone): {max(0, exit_insert_index - entry_insert_index - 1)}")
    print(f"    Vertices after exit: {len(points) - exit_insert_index - 1}")

    # Debug: Show combined vertex list
    print(f"\n  [Combined Vertex List - Old vs New]")
    print(f"    OLD VERTICES:")
    for i, pt in enumerate(points):
        print(f"      [{i}] ({pt.X:.1f}, {pt.Y:.1f}, {pt.Z:.1f})")
    print(f"    NEW VERTICES:")
    for i, pt in enumerate(cleaned_points):
        print(f"      [{i}] ({pt.X:.1f}, {pt.Y:.1f}, {pt.Z:.1f})")

    return {
        'success': True,
        'new_points': cleaned_points,
        'error': None,
        'metadata': {
            'entry_offset': ENTRY_OFFSET if horizontal_distance_to_first >= DISTANCE_THRESHOLD else 0,
            'exit_offset': EXIT_OFFSET if horizontal_distance_to_end >= DISTANCE_THRESHOLD else 0,
            'drop_depth': DROP_DEPTH,
            'horizontal_distance_to_first': horizontal_distance_to_first,
            'horizontal_distance_to_end': horizontal_distance_to_end,
            'drop_at_start': horizontal_distance_to_first < DISTANCE_THRESHOLD,
            'rise_at_end': horizontal_distance_to_end < DISTANCE_THRESHOLD,
            'systems_encountered': [clash.segment_b.system_name for clash in cluster.clashes],
            'original_vertex_count': len(points),
            'new_vertex_count': len(cleaned_points)
        }
    }


def _find_insertion_index(target_point, points):
    """
    Find the index in the polyline where target_point should be inserted.
    Returns the index of the vertex just BEFORE the insertion point.
    
    Args:
        target_point: Point3d to insert
        points: List of Point3d defining polyline
    
    Returns:
        int - index (0 to len(points)-2) where point should be inserted AFTER
    """
    min_dist = float('inf')
    best_idx = 0
    
    for i in range(len(points) - 1):
        p1 = points[i]
        p2 = points[i + 1]
        
        # Create line segment
        segment_vec = rg.Vector3d(p2.X - p1.X, p2.Y - p1.Y, p2.Z - p1.Z)
        segment_length = segment_vec.Length
        
        if segment_length < 0.001:
            continue
        
        # Project target onto segment
        to_target = rg.Vector3d(target_point.X - p1.X, target_point.Y - p1.Y, target_point.Z - p1.Z)
        segment_vec.Unitize()
        projection = to_target * segment_vec
        
        # Clamp to segment bounds
        t = max(0, min(segment_length, projection))
        
        closest_on_segment = rg.Point3d(
            p1.X + segment_vec.X * t,
            p1.Y + segment_vec.Y * t,
            p1.Z + segment_vec.Z * t
        )
        
        dist = target_point.DistanceTo(closest_on_segment)
        
        if dist < min_dist:
            min_dist = dist
            best_idx = i
    
    return best_idx


def _find_segment_index_for_point(target_point, points):
    """
    Find which line segment (index) the target point is closest to.
    
    Args:
        target_point: Point3d to locate
        points: List of Point3d defining polyline
    
    Returns:
        int - index of the segment start point (0 to len(points)-2)
              Returns 0 if no valid segment found
    """
    min_dist = float('inf')
    best_idx = 0
    
    for i in range(len(points) - 1):
        p1 = points[i]
        p2 = points[i + 1]
        
        segment_vec = rg.Vector3d(p2.X - p1.X, p2.Y - p1.Y, p2.Z - p1.Z)
        to_target = rg.Vector3d(target_point.X - p1.X, target_point.Y - p1.Y, target_point.Z - p1.Z)
        
        segment_length = segment_vec.Length
        if segment_length < 0.001:
            continue
        
        segment_vec.Unitize()
        projection = to_target * segment_vec
        t = max(0, min(segment_length, projection))
        
        closest_on_segment = rg.Point3d(
            p1.X + segment_vec.X * t,
            p1.Y + segment_vec.Y * t,
            p1.Z + segment_vec.Z * t
        )
        
        dist = target_point.DistanceTo(closest_on_segment)
        
        if dist < min_dist:
            min_dist = dist
            best_idx = i
    
    return best_idx


def _find_closest_parameter_on_polyline(target_point, points):
    """
    Find parametric position (0-1) of closest point on polyline.
    
    Args:
        target_point: Point3d to find
        points: List of Point3d defining polyline
    
    Returns:
        float - parametric position (0.0 to 1.0)
    """
    min_dist = float('inf')
    best_param = 0.0
    
    for i in range(len(points) - 1):
        # Check distance to this segment
        p1 = points[i]
        p2 = points[i + 1]
        
        # Project target onto segment
        segment_vec = rg.Vector3d(p2.X - p1.X, p2.Y - p1.Y, p2.Z - p1.Z)
        segment_length = segment_vec.Length
        
        if segment_length < 0.001:
            continue
        
        segment_vec.Unitize()
        to_target = rg.Vector3d(target_point.X - p1.X, target_point.Y - p1.Y, target_point.Z - p1.Z)
        projection = to_target * segment_vec
        
        # Clamp to segment
        t_local = max(0, min(1, projection / segment_length)) if segment_length > 0 else 0
        
        closest_on_segment = rg.Point3d(
            p1.X + segment_vec.X * t_local * segment_length,
            p1.Y + segment_vec.Y * t_local * segment_length,
            p1.Z + segment_vec.Z * t_local * segment_length
        )
        
        dist = target_point.DistanceTo(closest_on_segment)
        
        if dist < min_dist:
            min_dist = dist
            # Convert to global parameter
            best_param = (i + t_local) / (len(points) - 1)
    
    return best_param


def _apply_bend_to_system(segment, new_points, systems):
    """
    Replace geometry in SystemItem with new bent polyline.
    
    Preserves the Z values from the bend calculation.
    
    Args:
        segment: PipeSegment with owner_ref
        new_points: List of Point3d for new polyline (with correct Z values)
        systems: List of SystemItem instances
    """
    sys_idx, branch_idx = segment.owner_ref
    system = systems[sys_idx]
    
    # Create new NurbsCurve from points - PRESERVE Z VALUES
    if len(new_points) >= 2:
        new_polyline = rg.Polyline(new_points)
        new_curve = new_polyline.ToNurbsCurve()
        
        # Verify Z values are preserved
        print("\n[Apply Bend] Segment {}({}) #{}".format(segment.system_name, segment.role, segment.segment_id))
        print("  Original first point Z: {:.2f}".format(segment.polyline_points[0].Z))
        print("  New first point Z: {:.2f}".format(new_points[0].Z))
        print("  Original last point Z: {:.2f}".format(segment.polyline_points[-1].Z))
        print("  New last point Z: {:.2f}".format(new_points[-1].Z))
        
        # Replace appropriate geometry
        if segment.role == "main":
            system.main_line = new_curve
            print("  Updated main_line")
        elif segment.role == "branch" and branch_idx is not None:
            if 0 <= branch_idx < len(system.branch_lines):
                old_curve = system.branch_lines[branch_idx]
                if old_curve:
                    print("  Old branch curve start Z: {:.2f}".format(old_curve.PointAtStart.Z))
                    print("  Old branch curve end Z: {:.2f}".format(old_curve.PointAtEnd.Z))
                
                system.branch_lines[branch_idx] = new_curve
                
                print("  Updated branch_lines[{}]".format(branch_idx))
                print("  New branch curve start Z: {:.2f}".format(new_curve.PointAtStart.Z))
                print("  New branch curve end Z: {:.2f}".format(new_curve.PointAtEnd.Z))
        
        # Update segment's internal points for potential re-detection
        segment.polyline_points = new_points


def _generate_pipe_visualization(systems):
    """
    Phase 6: Generate 3D pipe geometry for visualization.
    
    Creates cylindrical surfaces along all pipe curves (main lines and branches)
    using each system's radius. For visual checking only.
    
    Args:
        systems: List of SystemItem instances
    
    Returns:
        List of Brep pipe surfaces
    """
    pipe_surfaces = []
    
    for system in systems:
        radius = system.radius
        
        # Generate pipe for main line
        if system.main_line:
            try:
                pipes = rg.Brep.CreatePipe(system.main_line, radius, False, rg.PipeCapMode.Flat, True, 0.01, 0.01)
                if pipes:
                    pipe_surfaces.extend(pipes)
            except:
                pass
        
        # Generate pipes for branch lines
        for branch in system.branch_lines:
            try:
                pipes = rg.Brep.CreatePipe(branch, radius, False, rg.PipeCapMode.Flat, True, 0.01, 0.01)
                if pipes:
                    pipe_surfaces.extend(pipes)
            except:
                pass
    
    return pipe_surfaces


def get_lines_by_system_type(systems):
    """
    Organize main and branch lines by system type.
    
    Args:
        systems: List of SystemItem instances
    
    Returns:
        Dict with structure:
        {
            'Gas': {
                'main_lines': [curve, curve, ...],
                'branch_lines': [curve, curve, ...]
            },
            'Water': {
                'main_lines': [...],
                'branch_lines': [...]
            },
            ...
        }
    """
    organized = {}
    
    for system in systems:
        # Use the full system name to preserve all 9 distinct systems
        system_type = system.name
        
        # Initialize system type if not exists
        if system_type not in organized:
            organized[system_type] = {
                'main_lines': [],
                'branch_lines': []
            }
        
        # Add main line (just the curve)
        if system.main_line:
            organized[system_type]['main_lines'].append(system.main_line)
        
        # Add branch lines (just the curves)
        if hasattr(system, 'branch_lines') and system.branch_lines:
            for branch in system.branch_lines:
                if branch:
                    organized[system_type]['branch_lines'].append(branch)
    
    return organized


def print_lines_by_system_type(systems):
    """
    Print organized list of main and branch lines by system type.
    
    Args:
        systems: List of SystemItem instances
    """
    organized = get_lines_by_system_type(systems)
    
    print("\n[Lines Organized by System Type]")
    for system_type in sorted(organized.keys()):
        data = organized[system_type]
        print(f"\n{system_type}:")
        print(f"  Main lines: {len(data['main_lines'])}")
        print(f"  Branch lines: {len(data['branch_lines'])}")
    
    return organized
