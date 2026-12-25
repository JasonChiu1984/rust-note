package main

import (
	"bufio"
	"fmt"
	"os"
	"slices"
)

func reserve(stock []int, demand [2]int) bool {
	draft := slices.Clone(stock)
	for i, qty := range demand {
		if qty <= 0 || qty > draft[i] {
			return false
		}
		draft[i] -= qty
	}
	copy(stock, draft)
	return true
}
func main() {
	input := bufio.NewScanner(os.Stdin)
	for input.Scan() {
		stock := []int{10, 5}
		alias := stock
		var demand [2]int
		if _, err := fmt.Sscan(input.Text(), &demand[0], &demand[1]); err != nil {
			panic(err)
		}
		result := "NO"
		if reserve(stock, demand) {
			result = "OK"
		}
		fmt.Println(result, alias[0], alias[1])
	}
	if err := input.Err(); err != nil {
		panic(err)
	}
}
