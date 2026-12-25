package main

import "fmt"
import "slices"

func main() {
	xs := []int{3, 1, 2}
	slices.Sort(xs)
	fmt.Println(xs[0], xs[1], xs[2])
}
