package main

import "testing"

func TestRemaining(t *testing.T) {
	got := 10 - 3
	want := 7
	if got != want {
		t.Fatalf("got %d, want %d", got, want)
	}
}
