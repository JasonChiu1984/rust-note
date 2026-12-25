package main

import "fmt"
import "strconv"

func nextID(raw string) (int64, error) {
	value, err := strconv.ParseInt(raw, 10, 32)
	if err != nil {
		return 0, err
	}
	return value + 1, nil
}

func main() {
	for _, raw := range []string{"7", "x"} {
		value, err := nextID(raw)
		if err != nil {
			fmt.Println("invalid")
			continue
		}
		fmt.Println(value)
	}
}
