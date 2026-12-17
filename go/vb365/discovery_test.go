package vb365_test

import (
	"context"
	"errors"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strconv"
	"testing"
	"time"

	"github.com/Cenvora/veeam-365/go/vb365"
)

func TestDetectAPIVersion(t *testing.T) {
	m := newMock(t)
	ctx := context.Background()
	v, err := vb365.DetectAPIVersion(ctx, m.URL, vb365.ProbeOptions{})
	if err != nil || v != "v7" {
		t.Fatalf("got %q, %v", v, err)
	}
	v, err = vb365.DetectAPIVersion(ctx, "http://127.0.0.1:9", vb365.ProbeOptions{Timeout: 2 * time.Second})
	if err != nil || v != "" {
		t.Fatalf("closed port: got %q, %v", v, err)
	}
	var e *vb365.Error
	if _, err := vb365.DetectAPIVersion(ctx, "ftp://vb365", vb365.ProbeOptions{}); !errors.As(err, &e) || e.Kind != "argument" {
		t.Fatalf("ftp: %v", err)
	}
}

func TestDetectRESTAPI(t *testing.T) {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /v8/ServiceInstance", func(w http.ResponseWriter, r *http.Request) {})
	srv := httptest.NewTLSServer(mux)
	t.Cleanup(srv.Close)
	u, _ := url.Parse(srv.URL)
	port, _ := strconv.Atoi(u.Port())

	ctx := context.Background()
	opts := vb365.ProbeOptions{InsecureSkipVerify: true, Timeout: 2 * time.Second}
	ep, err := vb365.DetectRESTAPI(ctx, u.Hostname(), []int{9, port}, opts)
	if err != nil || ep == nil || ep.Port != port || ep.APIVersion != "v8" {
		t.Fatalf("got %+v, %v", ep, err)
	}
	ep, err = vb365.DetectRESTAPI(ctx, "127.0.0.1", []int{9}, opts)
	if err != nil || ep != nil {
		t.Fatalf("closed port: got %+v, %v", ep, err)
	}
	var e *vb365.Error
	if _, err := vb365.DetectRESTAPI(ctx, "vb365/x", nil, opts); !errors.As(err, &e) || e.Kind != "argument" {
		t.Fatalf("bad host: %v", err)
	}
}

func TestSecond401IsSessionError(t *testing.T) {
	m := newMock(t)
	c := connect(t, m, "v8")
	var e *vb365.Error
	_, err := c.Call(context.Background(), vb365.OpJob_GetById, vb365.Params{"jobId": "revoked"}, nil)
	if !errors.As(err, &e) || e.Kind != "session" || e.Status != 401 {
		t.Fatalf("got %v", err)
	}
}
