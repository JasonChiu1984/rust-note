package main

import "fmt"
import "unicode/utf8"
import "os"

func main() {
	raw, err := os.ReadFile("zone.txt")
	if err != nil {
		panic(err)
	}
	if !utf8.Valid(raw) {
		panic("invalid UTF-8")
	}
	fmt.Print(string(raw))
}
