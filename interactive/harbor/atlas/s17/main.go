package main

import "fmt"
import "strings"

func main() {
	row := "A,,B"
	fields := strings.Split(row, ",")
	fmt.Println(len(fields))
}
