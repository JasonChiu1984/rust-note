package main

import "fmt"

type Item struct {
	Qty int
}

func (i Item) Doubled() int {
	return i.Qty * 2
}

func main() {
	item := Item{Qty: 3}
	fmt.Println(item.Doubled())
}
