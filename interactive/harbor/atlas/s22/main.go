package main

import "fmt"

func main() {
	xs := []int{7, 8}
	if len(xs) > 0 {
		fmt.Println(xs[0])
	} else {
		fmt.Println("none")
	}
}
