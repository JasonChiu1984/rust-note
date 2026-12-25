package main

import "fmt"

func main() {
	seen := make(map[string]struct{})
	for _, key := range []string{"A", "B", "A"} {
		seen[key] = struct{}{}
	}
	fmt.Println(len(seen))
}
