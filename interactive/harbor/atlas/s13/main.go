package main

import "fmt"
import "strconv"

func main() {
	s := "41"
	n, err := strconv.Atoi(s)
	if err != nil {
		fmt.Println("invalid")
		return
	}
	fmt.Println(n + 1)
}
