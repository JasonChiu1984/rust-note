package main

import "fmt"

func main() {
	attempt := 0
	for {
		attempt++
		if attempt == 3 {
			break
		}
	}
	fmt.Println(attempt)
}
