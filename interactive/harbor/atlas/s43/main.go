package main

import "fmt"
import "path/filepath"

func main() {
	path := filepath.Join("data", "order.txt")
	fmt.Println(filepath.Base(path))
}
