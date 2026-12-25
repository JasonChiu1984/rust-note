package main

import "fmt"

func main() {
	a, b := 2, 5
	a, b = b, a
	fmt.Println(a, b)
}
