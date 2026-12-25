package main

import "fmt"

func identity[T any](value T) T {
	return value
}

func main() {
	fmt.Println(identity(7), identity("A"))
}
