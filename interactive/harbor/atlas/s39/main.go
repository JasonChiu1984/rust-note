package main

import "fmt"

func quote(known bool) (int, bool) {
	return 0, known
}

func main() {
	for _, known := range []bool{true, false} {
		if price, ok := quote(known); ok {
			fmt.Println(price)
		} else {
			fmt.Println("none")
		}
	}
}
