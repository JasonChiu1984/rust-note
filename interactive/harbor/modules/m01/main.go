package main

import (
	"fmt"
	"os"
	"strconv"
)

type Report struct {
	Requested int64
	Through   int64
}

func main() {
	n, err := strconv.ParseInt(os.Args[1], 10, 64)
	if err != nil {
		panic(err)
	}
	r := Report{Requested: n, Through: min(n, 2)}
	fmt.Println(r.Requested, r.Through)
}
