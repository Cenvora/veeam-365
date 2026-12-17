//go:build darwin || linux || freebsd

package vb365

import (
	"runtime"

	"github.com/ebitengine/purego"
)

var defaultLibName = map[bool]string{true: "libveeam_365.dylib", false: "libveeam_365.so"}[runtime.GOOS == "darwin"]

func openLibrary(path string) (uintptr, error) {
	return purego.Dlopen(path, purego.RTLD_NOW|purego.RTLD_GLOBAL)
}
