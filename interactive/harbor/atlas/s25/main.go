package main

import "fmt"
import "strconv"
import "strings"

func main() {
	xs := []int{-1, 2, 0, 5}
	positive := make([]string, 0, len(xs))
	for _, x := range xs {
		if x > 0 {
			positive = append(positive, strconv.Itoa(x))
		}
	}
	fmt.Println(strings.Join(positive, " "))
}
