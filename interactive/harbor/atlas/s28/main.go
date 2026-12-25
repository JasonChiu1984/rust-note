package main

import "fmt"

func main() {
	stock := make(map[string]int)
	stock["A"] = 3
	stock["B"] = 2
	stock["A"] = 7
	fmt.Println(len(stock), stock["A"])
}
