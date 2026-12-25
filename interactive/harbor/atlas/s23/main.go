package main

import "fmt"

func main() {
	xs := []int{2, 3, 4, 5}
	part := xs[1:3]
	fmt.Println(part[0] + part[1])
}
