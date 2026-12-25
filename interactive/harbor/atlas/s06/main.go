package main

import "fmt"

func main() {
	blocked, paid, admin := false, false, true
	if !blocked && (paid || admin) {
		fmt.Println("allow")
	} else {
		fmt.Println("deny")
	}
}
