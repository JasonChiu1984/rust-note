package main

import (
	"fmt"
	"os"
)

func main() {
	if len(os.Args) != 2 {
		panic("expected one sequence")
	}
	slots := make(chan struct{}, 8)
	trace := make([]byte, 0, len(os.Args[1]))
	for _, step := range os.Args[1] {
		switch step {
		case 'a':
			select {
			case slots <- struct{}{}:
				trace = append(trace, 'A')
			default:
				trace = append(trace, 'B')
			}
		case 'r':
			select {
			case <-slots:
				trace = append(trace, 'R')
			default:
				trace = append(trace, 'E')
			}
		default:
			panic("use a or r")
		}
	}
	if _, err := fmt.Println(string(trace)); err != nil {
		panic(err)
	}
}
