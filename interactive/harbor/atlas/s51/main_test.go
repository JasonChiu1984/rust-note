package main

import "testing"

func add(a, b int) int {
	return a + b
}

func TestAdd(t *testing.T) {
	if got := add(2, 3); got != 5 {
		t.Fatalf("got %d, want 5", got)
	}
}

func TestZero(t *testing.T) {
	if got := add(7, 0); got != 7 {
		t.Fatalf("got %d, want 7", got)
	}
}
