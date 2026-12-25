package main

import "fmt"

func main() {
	xs := []int64{2, 3, 5}
	var total int64
	for _, x := range xs {
		total += x
	}
	fmt.Println(total)
}
