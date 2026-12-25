package main

import "fmt"

func main() {
	total := 0
	for box := 1; box <= 3; box++ {
		total += box
	}
	fmt.Println(total)
}
