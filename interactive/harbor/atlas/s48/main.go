package main

import "fmt"

func main() {
	q := make(chan int, 1)
	q <- 7
	value := <-q
	fmt.Println(value)
}
