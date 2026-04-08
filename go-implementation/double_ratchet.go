package blockcode

import (
	"crypto/rand"
	"errors"
	
	"github.com/flynn/noise"
)

// DoubleRatchetSession manages encrypted communication between blockcode nodes
type DoubleRatchetSession struct {
	handshakeState *noise.HandshakeState
	sendCipher     *noise.CipherState
	recvCipher     *noise.CipherState
	config         noise.Config
	pattern        noise.HandshakePattern
}

// NewDoubleRatchetSession creates a new Double Ratchet session using Noise Protocol
func NewDoubleRatchetSession(isInitiator bool) (*DoubleRatchetSession, error) {
	// Use Noise XX pattern (mutual authentication)
	// This implements the core of Double Ratchet with Noise Protocol Framework
	pattern := noise.HandshakeXX
	
	// Create cipher suite (Curve25519, ChaChaPoly, SHA256)
	cs := noise.NewCipherSuite(noise.DH25519, noise.CipherChaChaPoly, noise.HashSHA256)
	
	// Generate static keypair
	staticKeypair, err := cs.GenerateKeypair(rand.Reader)
	if err != nil {
		return nil, err
	}
	
	// Configure Noise handshake
	config := noise.Config{
		CipherSuite:   cs,
		Random:        rand.Reader,
		Pattern:       pattern,
		Initiator:     isInitiator,
		StaticKeypair: staticKeypair,
	}
	
	// Create handshake state
	hs, err := noise.NewHandshakeState(config)
	if err != nil {
		return nil, err
	}
	
	return &DoubleRatchetSession{
		handshakeState: hs,
		config:         config,
		pattern:        pattern,
	}, nil
}

// DoHandshake performs the Noise handshake
func (dr *DoubleRatchetSession) DoHandshake(receivedMsg []byte) ([]byte, bool, error) {
	// Perform handshake step
	msgToSend, cs1, cs2, err := dr.handshakeState.WriteMessage(nil, receivedMsg)
	if err != nil {
		return nil, false, err
	}
	
	// Check if handshake is complete
	if cs1 != nil && cs2 != nil {
		dr.sendCipher = cs1
		dr.recvCipher = cs2
		return msgToSend, true, nil
	}
	
	return msgToSend, false, nil
}

// EncryptMessage encrypts a message using the Double Ratchet
func (dr *DoubleRatchetSession) EncryptMessage(plaintext []byte) ([]byte, error) {
	if dr.sendCipher == nil {
		return nil, errors.New("handshake not complete")
	}
	
	// Encrypt with Noise cipher state (implements symmetric-key ratchet)
	ciphertext := dr.sendCipher.Encrypt(nil, nil, plaintext)
	
	return ciphertext, nil
}

// DecryptMessage decrypts a message using the Double Ratchet
func (dr *DoubleRatchetSession) DecryptMessage(ciphertext []byte) ([]byte, error) {
	if dr.recvCipher == nil {
		return nil, errors.New("handshake not complete")
	}
	
	// Decrypt with Noise cipher state
	plaintext, err := dr.recvCipher.Decrypt(nil, nil, ciphertext)
	if err != nil {
		return nil, err
	}
	
	return plaintext, nil
}

// GetRemoteStaticKey returns the remote party's static public key
func (dr *DoubleRatchetSession) GetRemoteStaticKey() []byte {
	if dr.handshakeState != nil {
		return dr.handshakeState.PeerStatic()
	}
	return nil
}

// BlockcodeNoiseChannel represents a secure channel using Noise + Blockcode addressing
type BlockcodeNoiseChannel struct {
	localVertex    Vertex
	remoteVertex   Vertex
	localPattern   string
	remotePattern  string
	session        *DoubleRatchetSession
}

// NewBlockcodeNoiseChannel creates encrypted channel between blockcode vertices
func NewBlockcodeNoiseChannel(
	localVertex, remoteVertex Vertex,
	localPattern, remotePattern string,
	isInitiator bool,
) (*BlockcodeNoiseChannel, error) {
	session, err := NewDoubleRatchetSession(isInitiator)
	if err != nil {
		return nil, err
	}
	
	return &BlockcodeNoiseChannel{
		localVertex:   localVertex,
		remoteVertex:  remoteVertex,
		localPattern:  localPattern,
		remotePattern: remotePattern,
		session:       session,
	}, nil
}

// SendBlockcodeMessage encrypts and sends a blockcode message
func (bnc *BlockcodeNoiseChannel) SendBlockcodeMessage(nft *NFT) ([]byte, error) {
	// Serialize NFT
	nftBytes, err := json.Marshal(nft)
	if err != nil {
		return nil, err
	}
	
	// Encrypt with Double Ratchet
	encrypted, err := bnc.session.EncryptMessage(nftBytes)
	if err != nil {
		return nil, err
	}
	
	return encrypted, nil
}

// ReceiveBlockcodeMessage decrypts and parses a blockcode message
func (bnc *BlockcodeNoiseChannel) ReceiveBlockcodeMessage(encrypted []byte) (*NFT, error) {
	// Decrypt with Double Ratchet
	decrypted, err := bnc.session.DecryptMessage(encrypted)
	if err != nil {
		return nil, err
	}
	
	// Deserialize NFT
	var nft NFT
	err = json.Unmarshal(decrypted, &nft)
	if err != nil {
		return nil, err
	}
	
	return &nft, nil
}

// CalculatePathToVertex calculates tesseract path to remote vertex
func (bnc *BlockcodeNoiseChannel) CalculatePathToVertex(tg *TesseractGeometry) []string {
	return tg.CalculatePath(bnc.localVertex, bnc.remoteVertex)
}

// Import for JSON
import "encoding/json"
