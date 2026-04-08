package blockcode

import (
	"fmt"
	"regexp"
	"strconv"
	"strings"
)

// PatternAST represents the abstract syntax tree of a blockcode pattern
type PatternAST struct {
	Spatial   string
	Rhythm    Rhythm
	Structure string
	Transform string
}

// Rhythm represents the time signature component
type Rhythm struct {
	Numerator   int
	Denominator int
}

// LingoParser parses blockcode patterns using lingo grammar
type LingoParser struct {
	spatialCodes   []string
	structureCodes []string
}

// NewLingoParser creates a new lingo parser instance
func NewLingoParser() *LingoParser {
	return &LingoParser{
		spatialCodes:   []string{"AB", "AABB", "ABAB", "ABBA"},
		structureCodes: []string{"P&B", "P|B", "P→B", "P←B"},
	}
}

// Parse tokenizes and parses a pattern string into AST
func (lp *LingoParser) Parse(pattern string) (*PatternAST, error) {
	// Tokenize: split by "."
	tokens := strings.Split(pattern, ".")

	if len(tokens) != 4 {
		return nil, fmt.Errorf("invalid pattern format: expected 4 components, got %d", len(tokens))
	}

	// Parse spatial
	spatial := tokens[0]
	if !lp.isValidSpatial(spatial) {
		return nil, fmt.Errorf("invalid spatial code: %s", spatial)
	}

	// Parse rhythm
	rhythm, err := lp.parseRhythm(tokens[1])
	if err != nil {
		return nil, fmt.Errorf("invalid rhythm: %w", err)
	}

	// Parse structure
	structure := tokens[2]
	if !lp.isValidStructure(structure) {
		return nil, fmt.Errorf("invalid structure code: %s", structure)
	}

	// Parse transform
	transform := tokens[3]
	if !lp.isValidTransform(transform) {
		return nil, fmt.Errorf("invalid transform code: %s", transform)
	}

	return &PatternAST{
		Spatial:   spatial,
		Rhythm:    *rhythm,
		Structure: structure,
		Transform: transform,
	}, nil
}

// Compose generates a pattern string from components
func (lp *LingoParser) Compose(spatial, rhythm, structure, transform string) (string, error) {
	// Validate components
	if !lp.isValidSpatial(spatial) {
		return "", fmt.Errorf("invalid spatial: %s", spatial)
	}
	if !lp.isValidStructure(structure) {
		return "", fmt.Errorf("invalid structure: %s", structure)
	}
	if !lp.isValidTransform(transform) {
		return "", fmt.Errorf("invalid transform: %s", transform)
	}

	// Validate rhythm format
	if _, err := lp.parseRhythm(rhythm); err != nil {
		return "", fmt.Errorf("invalid rhythm: %w", err)
	}

	// Compose pattern
	pattern := fmt.Sprintf("%s.%s.%s.%s", spatial, rhythm, structure, transform)

	return pattern, nil
}

// ComposeFromAST generates pattern string from AST
func (lp *LingoParser) ComposeFromAST(ast *PatternAST) string {
	return fmt.Sprintf("%s.%d:%d.%s.%s",
		ast.Spatial,
		ast.Rhythm.Numerator,
		ast.Rhythm.Denominator,
		ast.Structure,
		ast.Transform,
	)
}

// Helper methods
func (lp *LingoParser) isValidSpatial(s string) bool {
	for _, code := range lp.spatialCodes {
		if s == code {
			return true
		}
	}
	return false
}

func (lp *LingoParser) isValidStructure(s string) bool {
	for _, code := range lp.structureCodes {
		if s == code {
			return true
		}
	}
	return false
}

func (lp *LingoParser) isValidTransform(t string) bool {
	matched, _ := regexp.MatchString(`^F[0-9]+$`, t)
	return matched
}

func (lp *LingoParser) parseRhythm(r string) (*Rhythm, error) {
	parts := strings.Split(r, ":")
	if len(parts) != 2 {
		return nil, fmt.Errorf("invalid rhythm format: %s", r)
	}

	numerator, err := strconv.Atoi(parts[0])
	if err != nil {
		return nil, fmt.Errorf("invalid numerator: %w", err)
	}

	denominator, err := strconv.Atoi(parts[1])
	if err != nil {
		return nil, fmt.Errorf("invalid denominator: %w", err)
	}

	return &Rhythm{
		Numerator:   numerator,
		Denominator: denominator,
	}, nil
}

// FFT transforms for bidirectional pattern processing
type FFTTransform struct {
	parser *LingoParser
}

// NewFFTTransform creates FFT transform processor
func NewFFTTransform(parser *LingoParser) *FFTTransform {
	return &FFTTransform{parser: parser}
}

// LeftToRight processes pattern in L→R direction (build meaning)
func (fft *FFTTransform) LeftToRight(pattern string) (*PatternAST, error) {
	return fft.parser.Parse(pattern)
}

// RightToLeft processes pattern in R→L direction (verify meaning)
func (fft *FFTTransform) RightToLeft(ast *PatternAST) (string, error) {
	return fft.parser.ComposeFromAST(ast), nil
}

// Validate ensures bidirectional consistency
func (fft *FFTTransform) Validate(pattern string) bool {
	// FFT(L→R) ⟷ FFT(R→L) validation
	ast, err := fft.LeftToRight(pattern)
	if err != nil {
		return false
	}

	reconstructed, err := fft.RightToLeft(ast)
	if err != nil {
		return false
	}

	return pattern == reconstructed
}
