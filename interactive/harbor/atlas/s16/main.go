package main

import "fmt"
import "unicode/utf8"

func main() {
	s := "北區"
	fmt.Println(utf8.RuneCountInString(s))
}
