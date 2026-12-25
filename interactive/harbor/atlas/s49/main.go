package main

import "fmt"

func main() {
	q := make(chan int, 1)
	q <- 0
	close(q)
	for {
		value, ok := <-q
		if !ok {
			break
		}
		fmt.Println(value)
	}
	fmt.Println("closed")
}
