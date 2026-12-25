package main

import "fmt"

func main() {
	xs := []string{"A", "B"}
	for i, value := range xs {
		fmt.Printf("%d:%s\n", i, value)
	}
}
