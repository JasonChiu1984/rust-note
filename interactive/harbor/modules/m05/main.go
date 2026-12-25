package main

import (
	"fmt"
	"os"
	"strconv"
)

func main() {
	if len(os.Args) != 2 || len(os.Args[1]) != 2 {
		panic("expected rN or nN")
	}
	token := os.Args[1]
	key := token[:1]
	qty, err := strconv.Atoi(token[1:])
	if err != nil || (key != "r" && key != "n") {
		panic("expected rN or nN")
	}
	receipts := map[string]int{"r": 5}
	deltas := []int{receipts["r"], -3}
	old, found := receipts[key]
	state := "ok"
	switch {
	case qty == 0:
		state = "invalid"
	case found && old != qty:
		state = "reused"
	case !found:
		receipts[key] = qty
		deltas = append(deltas, qty)
	}
	available := 0
	for _, delta := range deltas {
		available += delta
	}
	fmt.Println(state, available, len(deltas))
}
