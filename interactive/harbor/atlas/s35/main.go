package main

import "fmt"

type Item struct {
	SKU string
	Qty int
}

func main() {
	item := Item{SKU: "A", Qty: 3}
	fmt.Printf("%s=%d\n", item.SKU, item.Qty)
}
