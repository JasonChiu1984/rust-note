package main

import "fmt"

type Item struct {
	Qty int
}

func (i *Item) Add(n int) {
	i.Qty += n
}

func main() {
	item := Item{Qty: 3}
	item.Add(2)
	fmt.Println(item.Qty)
}
