package main

import "fmt"
import "errors"

func positive(n int) (int, error) {
	if n <= 0 {
		return 0, errors.New("invalid")
	}
	return n, nil
}

func main() {
	for _, n := range []int{3, 0, 2} {
		value, err := positive(n)
		if err != nil {
			fmt.Println(err)
			continue
		}
		fmt.Println(value)
	}
}
