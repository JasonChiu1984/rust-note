package main

import "fmt"

func main() {
	free := false
	fee := 80
	if free {
		fee = 0
	}
	fmt.Println(fee)
}
