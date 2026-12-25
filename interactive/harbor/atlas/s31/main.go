package main

import "fmt"

func main() {
	counts := make(map[string]int)
	for _, key := range []string{"A", "B", "A"} {
		counts[key]++
	}
	fmt.Println(counts["A"])
}
