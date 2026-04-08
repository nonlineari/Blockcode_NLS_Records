package blockcode

// TesseractGeometry handles 4D tesseract calculations
type TesseractGeometry struct {
	vertices [][4]int
	edges    [][2][4]int
}

// NewTesseractGeometry creates a new tesseract geometry engine
func NewTesseractGeometry() *TesseractGeometry {
	tg := &TesseractGeometry{}
	tg.initializeVertices()
	tg.initializeEdges()
	return tg
}

func (tg *TesseractGeometry) initializeVertices() {
	tg.vertices = make([][4]int, 16)
	idx := 0
	
	for t := 0; t <= 1; t++ {
		for z := 0; z <= 1; z++ {
			for y := 0; y <= 1; y++ {
				for x := 0; x <= 1; x++ {
					tg.vertices[idx] = [4]int{x, y, z, t}
					idx++
				}
			}
		}
	}
}

func (tg *TesseractGeometry) initializeEdges() {
	// Calculate all 32 edges (Hamming distance = 1)
	tg.edges = make([][2][4]int, 0, 32)
	
	for i := 0; i < len(tg.vertices); i++ {
		for j := i + 1; j < len(tg.vertices); j++ {
			if tg.HammingDistance(tg.vertices[i], tg.vertices[j]) == 1 {
				tg.edges = append(tg.edges, [2][4]int{tg.vertices[i], tg.vertices[j]})
			}
		}
	}
}

// IsValidVertex checks if vertex coordinates are valid (0 or 1)
func (tg *TesseractGeometry) IsValidVertex(v Vertex) bool {
	for _, coord := range v {
		if coord != 0 && coord != 1 {
			return false
		}
	}
	return true
}

// HammingDistance calculates Hamming distance between two vertices
func (tg *TesseractGeometry) HammingDistance(v1, v2 [4]int) int {
	distance := 0
	for i := 0; i < 4; i++ {
		if v1[i] != v2[i] {
			distance++
		}
	}
	return distance
}

// GetEdgeType determines the type of edge between two vertices
func (tg *TesseractGeometry) GetEdgeType(from, to Vertex) string {
	diff := [4]int{}
	for i := 0; i < 4; i++ {
		diff[i] = to[i] - from[i]
	}
	
	switch {
	case diff[0] != 0 && diff[1] == 0 && diff[2] == 0 && diff[3] == 0:
		return "X-edge"
	case diff[0] == 0 && diff[1] != 0 && diff[2] == 0 && diff[3] == 0:
		return "Y-edge"
	case diff[0] == 0 && diff[1] == 0 && diff[2] != 0 && diff[3] == 0:
		return "Z-edge"
	case diff[0] == 0 && diff[1] == 0 && diff[2] == 0 && diff[3] != 0:
		return "T-edge"
	default:
		return "invalid"
	}
}

// CalculatePath finds shortest path between two vertices
func (tg *TesseractGeometry) CalculatePath(from, to Vertex) []string {
	path := []string{}
	edgeTypes := []string{"X-edge", "Y-edge", "Z-edge", "T-edge"}
	
	for dim := 0; dim < 4; dim++ {
		if from[dim] != to[dim] {
			path = append(path, edgeTypes[dim])
		}
	}
	
	return path
}

// GetEdgeTransform returns the blockcode transform for an edge type
func (tg *TesseractGeometry) GetEdgeTransform(edgeType string) string {
	transforms := map[string]string{
		"X-edge": "AB",
		"Y-edge": "AABB",
		"Z-edge": "P&B",
		"T-edge": "Fold",
	}
	
	return transforms[edgeType]
}

// GetAllVertices returns all 16 tesseract vertices
func (tg *TesseractGeometry) GetAllVertices() [][4]int {
	return tg.vertices
}

// GetAllEdges returns all 32 tesseract edges
func (tg *TesseractGeometry) GetAllEdges() [][2][4]int {
	return tg.edges
}

// GetNeighbors returns all vertices adjacent to given vertex
func (tg *TesseractGeometry) GetNeighbors(vertex Vertex) []Vertex {
	neighbors := []Vertex{}
	
	for _, edge := range tg.edges {
		if edge[0] == vertex {
			neighbors = append(neighbors, edge[1])
		} else if edge[1] == vertex {
			neighbors = append(neighbors, edge[0])
		}
	}
	
	return neighbors
}

// RotateTesseract rotates tesseract in specified plane (kaleidoscope)
func (tg *TesseractGeometry) RotateTesseract(plane string) error {
	// Rotation planes: XY, XZ, YZ, XT, YT, ZT
	// Implementation would apply rotation matrix
	// Placeholder for now
	return nil
}
