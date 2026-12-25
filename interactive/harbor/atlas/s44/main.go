package main

import "fmt"
import "os"

func useFile() {
	file, err := os.Open("zone.txt")
	if err != nil {
		panic(err)
	}
	defer file.Close()
}

func main() {
	useFile()
	fmt.Println("closed")
}
