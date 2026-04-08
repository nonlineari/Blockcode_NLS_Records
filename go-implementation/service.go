package blockcode

import (
	"context"
	"fmt"
	"sync"
	"time"
)

// Vertex represents a 4D tesseract vertex [x, y, z, t]
type Vertex [4]int

// NFT represents a blockcode NFT
type NFT struct {
	PatternCode     string         `json:"pattern_code"`
	Vertex          Vertex         `json:"vertex"`
	OwnerPattern    string         `json:"owner_pattern"`
	Metadata        map[string]any `json:"metadata"`
	CreatedAt       time.Time      `json:"created_at"`
	TransferHistory []Transfer     `json:"transfer_history"`
}

// Transfer represents an NFT transfer record
type Transfer struct {
	FromVertex Vertex    `json:"from_vertex"`
	ToVertex   Vertex    `json:"to_vertex"`
	Path       []string  `json:"path"`
	Distance   int       `json:"distance"`
	Timestamp  time.Time `json:"timestamp"`
}

// Event represents a system event
type Event struct {
	Type      string    `json:"type"`
	Data      any       `json:"data"`
	Timestamp time.Time `json:"timestamp"`
}

// BlockcodeService manages NFT operations with GO channels
type BlockcodeService struct {
	registry   *sync.Map // map[string]*NFT
	tesseract  *TesseractGeometry
	parser     *LingoParser
	fft        *FFTTransform
	eventChan  chan Event
	mu         sync.RWMutex
}

// NewBlockcodeService creates a new blockcode service instance
func NewBlockcodeService() *BlockcodeService {
	parser := NewLingoParser()
	
	service := &BlockcodeService{
		registry:  &sync.Map{},
		tesseract: NewTesseractGeometry(),
		parser:    parser,
		fft:       NewFFTTransform(parser),
		eventChan: make(chan Event, 100),
	}
	
	// Start event processor
	go service.processEvents()
	
	return service
}

// MintNFT creates a new NFT at a tesseract vertex
func (bs *BlockcodeService) MintNFT(
	ctx context.Context,
	patternCode string,
	vertex Vertex,
	ownerPattern string,
	metadata map[string]any,
) (*NFT, error) {
	// Validate pattern using lingo parser (FFT L→R)
	ast, err := bs.fft.LeftToRight(patternCode)
	if err != nil {
		return nil, fmt.Errorf("invalid pattern: %w", err)
	}
	
	// Validate pattern consistency (FFT bidirectional)
	if !bs.fft.Validate(patternCode) {
		return nil, fmt.Errorf("pattern failed FFT validation")
	}
	
	// Validate vertex
	if !bs.tesseract.IsValidVertex(vertex) {
		return nil, fmt.Errorf("invalid vertex: %v", vertex)
	}
	
	// Check uniqueness
	if _, exists := bs.registry.Load(patternCode); exists {
		return nil, fmt.Errorf("pattern already exists: %s", patternCode)
	}
	
	// Create NFT
	nft := &NFT{
		PatternCode:     patternCode,
		Vertex:          vertex,
		OwnerPattern:    ownerPattern,
		Metadata:        metadata,
		CreatedAt:       time.Now(),
		TransferHistory: []Transfer{},
	}
	
	// Store in registry
	bs.registry.Store(patternCode, nft)
	
	// Emit event via GO channel
	bs.eventChan <- Event{
		Type:      "nft.minted",
		Data:      nft,
		Timestamp: time.Now(),
	}
	
	return nft, nil
}

// TransferNFT moves an NFT from one vertex to another
func (bs *BlockcodeService) TransferNFT(
	ctx context.Context,
	patternCode string,
	fromVertex, toVertex Vertex,
	newOwnerPattern string,
) (*Transfer, error) {
	// Get NFT
	value, exists := bs.registry.Load(patternCode)
	if !exists {
		return nil, fmt.Errorf("NFT not found: %s", patternCode)
	}
	
	nft := value.(*NFT)
	
	// Verify current location
	if nft.Vertex != fromVertex {
		return nil, fmt.Errorf("NFT not at specified vertex: expected %v, got %v", fromVertex, nft.Vertex)
	}
	
	// Validate target vertex
	if !bs.tesseract.IsValidVertex(toVertex) {
		return nil, fmt.Errorf("invalid target vertex: %v", toVertex)
	}
	
	// Calculate path using tesseract geometry
	path := bs.tesseract.CalculatePath(fromVertex, toVertex)
	distance := bs.tesseract.HammingDistance(fromVertex, toVertex)
	
	// Create transfer record
	transfer := Transfer{
		FromVertex: fromVertex,
		ToVertex:   toVertex,
		Path:       path,
		Distance:   distance,
		Timestamp:  time.Now(),
	}
	
	// Update NFT (thread-safe)
	bs.mu.Lock()
	nft.Vertex = toVertex
	nft.OwnerPattern = newOwnerPattern
	nft.TransferHistory = append(nft.TransferHistory, transfer)
	bs.mu.Unlock()
	
	bs.registry.Store(patternCode, nft)
	
	// Emit event via GO channel
	bs.eventChan <- Event{
		Type:      "nft.transferred",
		Data:      transfer,
		Timestamp: time.Now(),
	}
	
	return &transfer, nil
}

// PropagateTemporalNFT evolves an NFT through T-edge
func (bs *BlockcodeService) PropagateTemporalNFT(
	ctx context.Context,
	patternCode string,
	foldOperation string,
) (*NFT, error) {
	// Get original NFT
	value, exists := bs.registry.Load(patternCode)
	if !exists {
		return nil, fmt.Errorf("NFT not found: %s", patternCode)
	}
	
	originalNFT := value.(*NFT)
	
	// Calculate new vertex (toggle t-coordinate)
	newVertex := originalNFT.Vertex
	newVertex[3] = 1 - newVertex[3] // Toggle t: 0↔1
	
	// Verify T-edge
	edgeType := bs.tesseract.GetEdgeType(originalNFT.Vertex, newVertex)
	if edgeType != "T-edge" {
		return nil, fmt.Errorf("not a T-edge traversal: %s", edgeType)
	}
	
	// Parse original pattern (FFT L→R)
	ast, err := bs.parser.Parse(patternCode)
	if err != nil {
		return nil, fmt.Errorf("failed to parse pattern: %w", err)
	}
	
	// Create evolved pattern with new fold (Compose)
	evolvedPattern, err := bs.parser.Compose(
		ast.Spatial,
		fmt.Sprintf("%d:%d", ast.Rhythm.Numerator, ast.Rhythm.Denominator),
		ast.Structure,
		foldOperation,
	)
	if err != nil {
		return nil, fmt.Errorf("failed to compose evolved pattern: %w", err)
	}
	
	// Create evolved metadata
	evolvedMetadata := make(map[string]any)
	for k, v := range originalNFT.Metadata {
		evolvedMetadata[k] = v
	}
	evolvedMetadata["evolved_from"] = patternCode
	evolvedMetadata["fold_applied"] = foldOperation
	evolvedMetadata["evolution_time"] = time.Now().Format(time.RFC3339)
	
	// Create evolved NFT
	evolvedNFT := &NFT{
		PatternCode:  evolvedPattern,
		Vertex:       newVertex,
		OwnerPattern: originalNFT.OwnerPattern,
		Metadata:     evolvedMetadata,
		CreatedAt:    time.Now(),
		TransferHistory: []Transfer{
			{
				FromVertex: originalNFT.Vertex,
				ToVertex:   newVertex,
				Path:       []string{"T-edge"},
				Distance:   1,
				Timestamp:  time.Now(),
			},
		},
	}
	
	// Store evolved NFT
	bs.registry.Store(evolvedPattern, evolvedNFT)
	
	// Emit event
	bs.eventChan <- Event{
		Type:      "nft.evolved",
		Data:      evolvedNFT,
		Timestamp: time.Now(),
	}
	
	return evolvedNFT, nil
}

// QueryNFTs returns NFTs matching filter
func (bs *BlockcodeService) QueryNFTs(ctx context.Context, filter NFTFilter) ([]*NFT, error) {
	results := []*NFT{}
	
	bs.registry.Range(func(key, value any) bool {
		nft := value.(*NFT)
		
		// Apply filters
		if filter.Vertex != nil && nft.Vertex != *filter.Vertex {
			return true // continue
		}
		
		if filter.OwnerPattern != "" && nft.OwnerPattern != filter.OwnerPattern {
			return true
		}
		
		if filter.HasTransfers && len(nft.TransferHistory) == 0 {
			return true
		}
		
		results = append(results, nft)
		return true
	})
	
	return results, nil
}

// GetNFTByPattern retrieves an NFT by pattern code
func (bs *BlockcodeService) GetNFTByPattern(patternCode string) (*NFT, error) {
	value, exists := bs.registry.Load(patternCode)
	if !exists {
		return nil, fmt.Errorf("NFT not found: %s", patternCode)
	}
	
	return value.(*NFT), nil
}

// ListAllNFTs returns all NFTs in registry
func (bs *BlockcodeService) ListAllNFTs() []*NFT {
	nfts := []*NFT{}
	
	bs.registry.Range(func(key, value any) bool {
		nfts = append(nfts, value.(*NFT))
		return true
	})
	
	return nfts
}

// GetTesseractStats returns statistics about NFT distribution
func (bs *BlockcodeService) GetTesseractStats() map[string]any {
	vertexCounts := make(map[string]int)
	totalNFTs := 0
	
	bs.registry.Range(func(key, value any) bool {
		nft := value.(*NFT)
		totalNFTs++
		
		vertexKey := fmt.Sprintf("[%d,%d,%d,%d]", 
			nft.Vertex[0], nft.Vertex[1], nft.Vertex[2], nft.Vertex[3])
		vertexCounts[vertexKey]++
		
		return true
	})
	
	return map[string]any{
		"total_nfts":        totalNFTs,
		"occupied_vertices": len(vertexCounts),
		"max_vertices":      16,
		"distribution":      vertexCounts,
	}
}

// EventStream returns read-only channel for event streaming
func (bs *BlockcodeService) EventStream() <-chan Event {
	return bs.eventChan
}

// processEvents handles events via GO channels
func (bs *BlockcodeService) processEvents() {
	for event := range bs.eventChan {
		// Log or process events
		// Can add webhooks, logging, metrics here
		_ = event // Placeholder
	}
}

// NFTFilter for querying NFTs
type NFTFilter struct {
	Vertex       *Vertex
	OwnerPattern string
	HasTransfers bool
}

// Quote operation: freeze data into stable token
func (bs *BlockcodeService) Quote(data map[string]any, transformCode string) (string, error) {
	// Serialize data
	// In production, use proper serialization (JSON, protobuf, etc.)
	quoted := fmt.Sprintf("QUOTE[%s]:%v", transformCode, data)
	return quoted, nil
}

// Unquote operation: release token back into flow
func (bs *BlockcodeService) Unquote(quotedData string) (map[string]any, error) {
	// Parse quoted data
	// In production, use proper deserialization
	if !strings.HasPrefix(quotedData, "QUOTE[") {
		return nil, fmt.Errorf("invalid quoted data format")
	}
	
	// Placeholder: return empty map
	return make(map[string]any), nil
}
