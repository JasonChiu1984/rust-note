package main

import "fmt"

func kind(value any) string {
	switch value.(type) {
	case int:
		return "count"
	case string:
		return "text"
	default:
		return "other"
	}
}

func main() {
	fmt.Println(kind(7), kind("A"))
}
