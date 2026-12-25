package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
)

func produce(values []int, jobs chan<- int) {
	defer close(jobs)
	for _, qty := range values {
		jobs <- qty
	}
}
func main() {
	input := bufio.NewScanner(os.Stdin)
	var values []int
	for input.Scan() {
		qty, err := strconv.Atoi(input.Text())
		if err != nil {
			panic(err)
		}
		values = append(values, qty)
	}
	if err := input.Err(); err != nil {
		panic(err)
	}
	jobs := make(chan int, 2)
	go produce(values, jobs)
	left := 10
	for qty := range jobs {
		if qty > 0 && qty <= left {
			left -= qty
			fmt.Println("OK", left)
		} else {
			fmt.Println("NO", left)
		}
	}
}
