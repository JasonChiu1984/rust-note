package main

import "fmt"
import "strings"

func main() {
	sku := "A12"
	if strings.HasPrefix(sku, "A") {
		fmt.Println(1)
	} else {
		fmt.Println(0)
	}
}
