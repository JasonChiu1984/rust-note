package main

import "fmt"

func work(result chan<- int) {
	result <- 42
}

func main() {
	result := make(chan int)
	go work(result)
	fmt.Println(<-result)
}
