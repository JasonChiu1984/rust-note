package main

import "fmt"

func main() {
	stock := map[string]int{"A": 0}
	_, ok := stock["A"]
	if ok {
		fmt.Println(1)
	} else {
		fmt.Println(0)
	}
}
