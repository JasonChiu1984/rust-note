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
	if len(b) < 7 || string(b[:4]) != "\x00\x07\x00\x00" || b[6] != 1 || int(binary.BigEndian.Uint16(b[4:6]))+6 != len(b) {
		panic("MBAP")
	}
	if len(b) == 9 && b[7] == 0x83 {
		panic(fmt.Sprintf("Modbus exception %02X", b[8]))
	}
	if len(b) != 11 || b[7] != 3 || b[8] != 2 {
		panic("byte count")
	}
	fmt.Printf("%.1f °C\n", float64(int16(binary.BigEndian.Uint16(b[9:])))/10)
}
