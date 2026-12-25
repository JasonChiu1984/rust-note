package main

import "fmt"

func main() {
	stock := map[string]int{"A": 0}
	for _, key := range []string{"A", "B"} {
		if value, ok := stock[key]; ok {
			fmt.Println(value)
		} else {
			fmt.Println("missing")
		}
	}
}
