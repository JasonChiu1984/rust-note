package main

import "fmt"

func main() {
	q := make(chan int, 2)
	q <- 1
	q <- 2
	select {
	case q <- 3:
		fmt.Println("accepted")
	default:
		fmt.Println("full")
	}
}
