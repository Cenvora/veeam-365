//go:build windows

package vb365

import "syscall"

const defaultLibName = "veeam_365.dll"

func openLibrary(path string) (uintptr, error) {
	h, err := syscall.LoadLibrary(path)
	return uintptr(h), err
}
