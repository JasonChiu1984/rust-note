package main

import (
	"fmt"
	"os"
	"sort"
	"strconv"
)

func sum(deltas []int) int {
	total := 0
	for _, delta := range deltas {
		total += delta
	}
	return total
}

func main() {
	if len(os.Args) != 2 || len(os.Args[1]) != 1 {
		panic("expected one digit 0..9")
	}
	requested, err := strconv.Atoi(os.Args[1])
	if err != nil {
		panic(err)
	}
	batches := [][]int{{0}, {0}, {3, 1}, {-3, -1}}
	ends := []int{0}
	var deltas []int
	for _, batch := range batches {
		deltas = append(deltas, batch...)
		ends = append(ends, len(deltas))
	}
	index := sort.Search(len(ends), func(i int) bool { return ends[i] > requested })
	through := ends[index-1]
	raw := sum(deltas[:min(requested, len(deltas))])
	committed := sum(deltas[:through])
	fmt.Println(through, raw, committed)
}
