package main

import "fmt"
import "strings"

func main() {
	raw := "  A B  "
	clean := strings.TrimSpace(raw)
	fmt.Println(clean)
}
