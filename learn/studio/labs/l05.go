package main

import (
	"encoding/binary"
	"encoding/hex"
	"fmt"
	"io"
	"os"
	"strings"
)

func main() {
	raw, e := io.ReadAll(os.Stdin)
	if e != nil {
		panic(e)
	}
	b, e := hex.DecodeString(strings.Join(strings.Fields(string(raw)), ""))
	if e != nil {
		panic(e)
	}
	if len(b) != 28 || string(b[:4]) != "ACKF" {
		panic("ACK length")
	}
	u := func(i int) uint32 { return binary.LittleEndian.Uint32(b[i : i+4]) }
	if u(4) != 28 || u(8) != 0 || u(12) < 8192 || u(16) < 8192 {
		panic("ACK fields")
	}
	fmt.Printf("RX %d  TX %d  MaxMessage %d  MaxChunk %d\n", u(12), u(16), u(20), u(24))
}
